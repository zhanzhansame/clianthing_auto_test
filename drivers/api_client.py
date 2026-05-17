from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests


@dataclass
class ApiClient:
    base_url: str
    timeout_seconds: float = 10

    def get_health(self) -> dict[str, Any]:
        response = requests.get(f"{self.base_url.rstrip('/')}/health", timeout=self.timeout_seconds)
        response.raise_for_status()
        return response.json()
