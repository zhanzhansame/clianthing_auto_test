from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pywinauto import Desktop, clipboard

from mvpctl.evidence import EvidenceStore
from drivers.pywinauto_driver import PywinautoDriver


@dataclass
class UiActions:
    driver: PywinautoDriver

    def click_text(self, text: str) -> None:
        self.driver.click_text(text)

    def click_button(self, title: str) -> None:
        self.driver.click_button(title)

    def hotkey(self, keys: str) -> None:
        self.driver.hotkey(keys)

    def type_text(self, text: str) -> None:
        self.driver.type_text(text)


@dataclass
class UiObservation:
    title: str
    control_texts: list[str]
    screenshot_path: Path | None = None
    ocr_text: str | None = None
    raw_control_dump: str | None = None


@dataclass
class UiObserver:
    window: Any
    evidence: EvidenceStore
    ocr_reader: Any | None = None

    def snapshot(self, name: str = "snapshot", include_ocr: bool = False) -> UiObservation:
        screenshot_path = self.evidence.path_for(name, ".png")
        image = self.window.capture_as_image()
        image.save(screenshot_path)

        control_texts = self._collect_control_texts()
        ocr_text = self.ocr_reader.read_image(screenshot_path) if include_ocr and self.ocr_reader else None

        return UiObservation(
            title=self.window.window_text(),
            control_texts=control_texts,
            screenshot_path=screenshot_path,
            ocr_text=ocr_text,
        )

    def dump_controls(self) -> str:
        return self.window.print_control_identifiers()

    def _collect_control_texts(self) -> list[str]:
        texts: list[str] = []
        for control in self.window.descendants():
            try:
                text = control.window_text()
            except Exception:
                continue
            if text:
                texts.append(text)
        return texts


@dataclass
class UiController:
    window: Any
    backend: str = "uia"

    def focus(self) -> None:
        self.window.set_focus()

    def type_text(self, text: str, with_spaces: bool = True) -> None:
        self.focus()
        self.window.type_keys(text, with_spaces=with_spaces, pause=0.01)

    def hotkey(self, keys: str) -> None:
        self.focus()
        self.window.type_keys(keys)

    def menu_select(self, path: str) -> None:
        self.focus()
        self.window.menu_select(path)

    def click_button(self, title: str) -> None:
        self.focus()
        self.window.child_window(title=title).click_input()

    def click_text(self, text: str) -> None:
        self.focus()
        for control in self.window.descendants():
            try:
                if control.window_text() == text:
                    control.click_input(coords=(10, 10))
                    return
            except Exception:
                continue
        raise LookupError(f"Visible text not found: {text}")

    def selected_text_via_clipboard(self) -> str:
        self.hotkey("^c")
        return clipboard.GetData()

    def click_dialog_button_if_present(self, button_titles: list[str], timeout: float = 1) -> bool:
        desktop = Desktop(backend=self.backend)

        for dialog in desktop.windows():
            if dialog.handle == self.window.handle:
                continue

            for button in dialog.descendants(control_type="Button"):
                try:
                    if button.window_text() in button_titles:
                        button.click_input()
                        return True
                except Exception:
                    continue
        return False
