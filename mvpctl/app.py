from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pywinauto import Application, Desktop

from drivers.pywinauto_driver import PywinautoDriver, SAVE_PROMPT_BUTTONS
from mvpctl.config import load_project_config, resolve_path


@dataclass(frozen=True)
class Settings:
    aut_exe: Path | None
    aut_workdir: Path | None
    window_title_re: str
    backend: str
    timeout_seconds: float
    evidence_dir: Path
    tesseract_cmd: Path | None
    api_base_url: str | None


def _optional_path(name: str) -> Path | None:
    value = os.getenv(name)
    return Path(value).expanduser() if value else None


def load_settings() -> Settings:
    aut_exe = _optional_path("MVP_AUT_EXE")
    aut_workdir = _optional_path("MVP_AUT_WORKDIR")
    evidence_dir = Path(os.getenv("MVP_EVIDENCE_DIR", "artifacts/evidence"))

    return Settings(
        aut_exe=aut_exe,
        aut_workdir=aut_workdir,
        window_title_re=os.getenv("MVP_WINDOW_TITLE_RE", r".*(Application|Text Edit|Qt|untitled\.txt|Dock Widgets).*"),
        backend=os.getenv("MVP_UI_BACKEND", "uia"),
        timeout_seconds=float(os.getenv("MVP_UI_TIMEOUT", "10")),
        evidence_dir=evidence_dir,
        tesseract_cmd=_optional_path("TESSERACT_CMD"),
        api_base_url=os.getenv("MVP_API_BASE_URL"),
    )


@dataclass
class QtApplication:
    settings: Settings
    _app: Application | None = field(default=None, init=False, repr=False)

    def start(self) -> Application:
        if self.settings.aut_exe is None:
            raise RuntimeError("MVP_AUT_EXE is not configured.")
        if not self.settings.aut_exe.exists():
            raise FileNotFoundError(self.settings.aut_exe)

        workdir = self.settings.aut_workdir or self.settings.aut_exe.parent
        app = Application(backend=self.settings.backend).start(
            str(self.settings.aut_exe),
            work_dir=str(workdir),
            timeout=self.settings.timeout_seconds,
        )
        self._app = app
        self.window().wait("visible", timeout=self.settings.timeout_seconds)
        return app

    def connect(self) -> Application:
        self._app = Application(backend=self.settings.backend).connect(
            title_re=self.settings.window_title_re,
            timeout=self.settings.timeout_seconds,
        )
        return self._app

    def window(self):
        if self._app is not None:
            return self._app.window(title_re=self.settings.window_title_re)

        return Desktop(backend=self.settings.backend).window(
            title_re=self.settings.window_title_re
        )

    def close_if_running(self) -> None:
        desktop = Desktop(backend=self.settings.backend)

        try:
            windows = (
                [self.window()]
                if self._app is not None
                else desktop.windows(title_re=self.settings.window_title_re)
            )

            for window in windows:
                if not window.exists(timeout=1):
                    continue
                window.close()
                self._dismiss_save_prompt(desktop)
                window.wait_not("visible", timeout=2)
        except Exception:
            pass
        finally:
            if self._app is not None:
                try:
                    self._app.kill(soft=False)
                except Exception:
                    pass
                self._app = None

    def _dismiss_save_prompt(self, desktop: Desktop) -> None:
        for dialog in desktop.windows():
            for button in dialog.descendants(control_type="Button"):
                try:
                    if button.window_text() in SAVE_PROMPT_BUTTONS:
                        button.click_input()
                        return
                except Exception:
                    continue


@dataclass
class AppSession:
    name: str
    driver: PywinautoDriver

    @classmethod
    def from_name(cls, name: str | None = None) -> "AppSession":
        config = load_project_config()
        app_config = config["app"]
        env_config = config["env"]
        app_name = name or app_config.get("default_app")
        if not app_name:
            raise ValueError("No app name was provided and default_app is empty.")

        apps: dict[str, Any] = app_config.get("apps", {})
        if app_name not in apps:
            raise KeyError(f"Unknown app: {app_name}")

        settings = apps[app_name]
        runtime = env_config.get("runtime", {})
        qt = env_config.get("qt", {})
        path_entries = [
            Path(value)
            for value in [qt.get("bin"), qt.get("mingw_bin")]
            if value
        ]

        driver = PywinautoDriver(
            exe=resolve_path(settings["exe"]),
            workdir=resolve_path(settings.get("workdir", Path(settings["exe"]).parent)),
            title_re=settings["title_re"],
            backend=runtime.get("backend", "uia"),
            timeout_seconds=float(runtime.get("timeout_seconds", 10)),
            path_entries=path_entries,
        )
        return cls(app_name, driver)

    def launch(self) -> None:
        self.driver.launch()

    def connect_or_launch(self) -> None:
        self.driver.ensure_connected_or_launch()

    def close(self) -> None:
        self.driver.close()
