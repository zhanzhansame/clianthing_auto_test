from __future__ import annotations

import pytest

from mvpctl.actions import Action
from mvpctl.runner import AgentRunner


pytestmark = pytest.mark.ui


def test_application_window_can_start_and_be_observed(main_window, ui_observer):
    observation = ui_observer.snapshot("startup")

    assert main_window.exists()
    assert observation.title
    assert observation.screenshot_path is not None
    assert observation.screenshot_path.exists()


def test_text_can_be_entered_with_keyboard(ui_controller, ui_observer):
    expected = "MVP Qt automation smoke test"

    ui_controller.hotkey("^a")
    ui_controller.type_text(expected)
    ui_observer.snapshot("typed_text", include_ocr=True)
    ui_controller.hotkey("^a")

    assert expected in ui_controller.selected_text_via_clipboard()


def test_new_file_action_clears_editor_via_agent(ui_controller, ui_observer):
    runner = AgentRunner(ui_controller, ui_observer)

    runner.run(
        [
            Action("hotkey", "^a"),
            Action("type_text", "temporary text"),
            Action("hotkey", "^n"),
        ]
    )
    ui_controller.click_dialog_button_if_present(["Discard", "Don't Save", "No", "否(&N)", "不保存"])

    ui_controller.hotkey("^a")
    assert "temporary text" not in ui_controller.selected_text_via_clipboard()
