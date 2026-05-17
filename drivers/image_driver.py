from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2


@dataclass(frozen=True)
class MatchResult:
    score: float
    x: int
    y: int
    width: int
    height: int


class ImageDriver:
    """Image matching adapter for custom-rendered Qt controls."""

    def find_template(self, screenshot: Path, template: Path, threshold: float = 0.85) -> MatchResult | None:
        source = cv2.imread(str(screenshot), cv2.IMREAD_COLOR)
        needle = cv2.imread(str(template), cv2.IMREAD_COLOR)
        if source is None:
            raise FileNotFoundError(screenshot)
        if needle is None:
            raise FileNotFoundError(template)

        result = cv2.matchTemplate(source, needle, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        if max_val < threshold:
            return None

        height, width = needle.shape[:2]
        return MatchResult(score=float(max_val), x=max_loc[0], y=max_loc[1], width=width, height=height)
