from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pywinauto import Application, Desktop, clipboard
from pywinauto.keyboard import send_keys


SAVE_PROMPT_BUTTONS = [
    "Don't Save",
    "Do&n't Save",
    "Discard",
    "No",
    "&No",
    "否(&N)",
    "不保存",
]


@dataclass
class PywinautoDriver:
    exe: Path
    title_re: str
    backend: str = "uia"
    timeout_seconds: float = 10
    workdir: Path | None = None
    path_entries: list[Path] = field(default_factory=list)
    app: Application | None = field(default=None, init=False)

    def _prepare_environment(self) -> None:
        for path in reversed(self.path_entries):
            if path.exists():
                os.environ["PATH"] = f"{path};{os.environ['PATH']}"

    def launch(self) -> None:
        self._prepare_environment()
        if not self.exe.exists():
            raise FileNotFoundError(self.exe)

        self.app = Application(backend=self.backend).start(
            str(self.exe),
            work_dir=str(self.workdir or self.exe.parent),
            timeout=self.timeout_seconds,
        )
        self.window().wait("visible", timeout=self.timeout_seconds)

    def connect(self) -> None:
        self._prepare_environment()
        self.app = Application(backend=self.backend).connect(
            path=str(self.exe),
            timeout=self.timeout_seconds,
        )
        self.window().wait("visible", timeout=self.timeout_seconds)

    def ensure_connected_or_launch(self) -> None:
        try:
            self.connect()
        except Exception:
            self.launch()

    def close(self) -> None:
        desktop = Desktop(backend=self.backend)
        try:
            if self.app is not None:
                windows = [self.window()]
            else:
                windows = desktop.windows(title_re=self.title_re)

            for window in windows:
                if window.exists(timeout=1):
                    window.close()
                    self._click_first_dialog_button(SAVE_PROMPT_BUTTONS)
                    window.wait_not("visible", timeout=2)
        except Exception:
            pass
        finally:
            if self.app is not None:
                try:
                    self.app.kill(soft=False)
                except Exception:
                    pass
                self.app = None

    def window(self) -> Any:
        if self.app is not None:
            return self.app.window(title_re=self.title_re)
        return Desktop(backend=self.backend).window(title_re=self.title_re)

    def title(self) -> str:
        return self.window().window_text()

    def screenshot(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.window().capture_as_image().save(path)
        return path

    def visible_texts(self) -> list[str]:
        texts: list[str] = []
        for control in self.window().descendants():
            try:
                text = control.window_text()
            except Exception:
                continue
            if text:
                texts.append(text)
        return texts

    def observe(self, screenshot_path: Path | None = None) -> dict[str, Any]:
        window = self.window()
        controls: list[dict[str, Any]] = []
        visible_texts: list[str] = []
        buttons: list[str] = []
        menu_items: list[str] = []
        list_items: list[str] = []
        windows: list[str] = []

        for control in window.descendants():
            try:
                text = control.window_text()
                control_type = control.element_info.control_type
                rectangle = control.rectangle()
            except Exception:
                continue

            if text:
                visible_texts.append(text)
                if control_type == "Button":
                    buttons.append(text)
                elif control_type == "MenuItem":
                    menu_items.append(text)
                elif control_type == "ListItem":
                    list_items.append(text)
                elif control_type == "Window":
                    windows.append(text)

            controls.append(
                {
                    "type": control_type,
                    "text": text,
                    "rectangle": {
                        "left": rectangle.left,
                        "top": rectangle.top,
                        "right": rectangle.right,
                        "bottom": rectangle.bottom,
                    },
                }
            )

        screenshot = str(self.screenshot(screenshot_path)) if screenshot_path else None
        return {
            "title": window.window_text(),
            "visible_texts": visible_texts,
            "buttons": buttons,
            "menu_items": menu_items,
            "list_items": list_items,
            "windows": windows,
            "controls": controls,
            "screenshot": screenshot,
            "allowed_actions": ["click-text", "click-button", "hotkey", "type-text"],
        }

    def click_text(self, text: str) -> None:
        self.window().set_focus()
        for control in self.window().descendants():
            try:
                if control.window_text() == text:
                    control.click_input(coords=(10, 10))
                    return
            except Exception:
                continue
        raise LookupError(f"Visible text not found: {text}")

    def click_button(self, title: str) -> None:
        self.window().set_focus()
        self.window().child_window(title=title, control_type="Button").click_input()

    def hotkey(self, keys: str) -> None:
        self.window().set_focus()
        self.window().type_keys(keys)

    def type_text(self, text: str) -> None:
        self.window().set_focus()
        self.window().type_keys(text, with_spaces=True, pause=0.01)

    def letter_text(self) -> str:
        editor = self.window().child_window(control_type="Edit")
        editor.set_focus()
        editor.click_input(coords=(20, 20))
        send_keys("^a^c")
        return clipboard.GetData()

    def dump_controls(self) -> str:
        return self.window().print_control_identifiers()

    def _click_first_dialog_button(self, titles: list[str]) -> bool:
        desktop = Desktop(backend=self.backend)
        for dialog in desktop.windows():
            for button in dialog.descendants(control_type="Button"):
                try:
                    if button.window_text() in titles:
                        button.click_input()
                        return True
                except Exception:
                    continue
        return False
