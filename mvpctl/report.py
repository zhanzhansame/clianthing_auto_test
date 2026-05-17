from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class CaseReport:
    case_id: str
    started_at: datetime = field(default_factory=datetime.now)
    steps: list[dict[str, Any]] = field(default_factory=list)
    screenshots: list[Path] = field(default_factory=list)

    def record_step(self, action: str, status: str = "passed") -> None:
        self.steps.append({"action": action, "status": status})

    def record_screenshot(self, path: Path) -> None:
        self.screenshots.append(path)
