from __future__ import annotations

from dataclasses import dataclass

from mvpctl.ui import UiActions


@dataclass
class ProjectActions:
    ui: UiActions

    def new_letter(self) -> None:
        self.ui.click_button("New Letter")
