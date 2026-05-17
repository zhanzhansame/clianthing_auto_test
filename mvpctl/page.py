from __future__ import annotations

from dataclasses import dataclass

from drivers.pywinauto_driver import PywinautoDriver


@dataclass
class Page:
    name: str
    driver: PywinautoDriver

    def visible_text(self) -> str:
        return "\n".join(self.driver.visible_texts())
