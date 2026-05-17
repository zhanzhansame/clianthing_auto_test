from __future__ import annotations

from dataclasses import dataclass

from mvpctl.actions import Action
from mvpctl.ui import UiController, UiObservation, UiObserver


@dataclass
class AgentRunner:
    controller: UiController
    observer: UiObserver

    def run(self, actions: list[Action]) -> UiObservation:
        observation = self.observer.snapshot("before")
        for index, action in enumerate(actions, start=1):
            if action.kind == "type_text":
                self.controller.type_text(action.value)
            elif action.kind == "hotkey":
                self.controller.hotkey(action.value)
            elif action.kind == "menu_select":
                self.controller.menu_select(action.value)
            elif action.kind == "click_button":
                self.controller.click_button(action.value)
            elif action.kind == "assert_text":
                observation = self.observer.snapshot(f"assert_{index}", include_ocr=True)
                visible_text = "\n".join(observation.control_texts)
                ocr_text = observation.ocr_text or ""
                if action.value not in visible_text and action.value not in ocr_text:
                    raise AssertionError(f"Text not observed: {action.value}")
            else:
                raise ValueError(f"Unsupported action: {action.kind}")
        return self.observer.snapshot("after")
