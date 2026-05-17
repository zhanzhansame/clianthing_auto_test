from __future__ import annotations

from dataclasses import dataclass

from drivers.pywinauto_driver import PywinautoDriver


@dataclass
class Assertor:
    driver: PywinautoDriver

    def window_title_equals(self, expected: str) -> None:
        actual = self.driver.title()
        if actual != expected:
            raise AssertionError(f"Expected title {expected!r}, got {actual!r}")

    def visible_text_contains(self, expected: list[str]) -> None:
        visible_text = "\n".join(self.driver.visible_texts())
        missing = [text for text in expected if text not in visible_text]
        if missing:
            raise AssertionError(f"Visible text missing: {missing}")

    def letter_text_contains(self, expected: list[str], forbidden: list[str] | None = None) -> None:
        letter_text = self.driver.letter_text()
        missing = [text for text in expected if text not in letter_text]
        unexpected = [text for text in forbidden or [] if text in letter_text]
        if missing:
            raise AssertionError(f"Letter text missing: {missing}")
        if unexpected:
            raise AssertionError(f"Letter text should not contain: {unexpected}")
