from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from mvpctl.app import AppSession
from mvpctl.assertor import Assertor
from mvpctl.config import ROOT, load_project_config, load_yaml
from mvpctl.report import CaseReport
from mvpctl.ui import UiActions


@dataclass
class YamlCaseRunner:
    case_path: Path

    def run(self) -> CaseReport:
        case = load_yaml(self.case_path)
        case_id = str(case.get("id") or self.case_path.stem)
        report = CaseReport(case_id=case_id)
        session = AppSession.from_name(case.get("app"))
        ui = UiActions(session.driver)
        assertor = Assertor(session.driver)

        try:
            for step in case.get("steps", []):
                self._run_step(step, session, ui, assertor, report)
        finally:
            session.close()

        return report

    def _run_step(
        self,
        step: dict[str, Any],
        session: AppSession,
        ui: UiActions,
        assertor: Assertor,
        report: CaseReport,
    ) -> None:
        action = step["action"]
        if action == "app.launch":
            session.launch()
        elif action == "ui.click_text":
            ui.click_text(step["text"])
        elif action == "ui.click_button":
            ui.click_button(step["title"])
        elif action == "ui.hotkey":
            ui.hotkey(step["keys"])
        elif action == "ui.type_text":
            ui.type_text(step["text"])
        elif action == "assert.window_title":
            assertor.window_title_equals(step["equals"])
        elif action == "assert.visible_text":
            assertor.visible_text_contains(list(step.get("contains", [])))
        elif action == "assert.letter_text":
            assertor.letter_text_contains(
                list(step.get("contains", [])),
                list(step.get("not_contains", [])),
            )
        elif action == "evidence.screenshot":
            path = self._screenshot_path(step.get("name", report.case_id))
            session.driver.screenshot(path)
            report.record_screenshot(path)
        else:
            raise ValueError(f"Unsupported action: {action}")
        report.record_step(action)

    def _screenshot_path(self, name: str) -> Path:
        config = load_project_config()
        screenshot_root = ROOT / config["env"]["artifacts"]["screenshots"]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        return screenshot_root / f"{timestamp}_{name}.png"


def discover_cases(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(path.rglob("*.yaml"))
