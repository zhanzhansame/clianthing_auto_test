from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


ActionKind = Literal["type_text", "hotkey", "menu_select", "click_button", "assert_text"]


@dataclass(frozen=True)
class Action:
    kind: ActionKind
    value: str
