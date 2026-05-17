from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CoverageRecorder:
    pages: set[str] = field(default_factory=set)
    actions: set[str] = field(default_factory=set)

    def touch_page(self, name: str) -> None:
        self.pages.add(name)

    def touch_action(self, name: str) -> None:
        self.actions.add(name)
