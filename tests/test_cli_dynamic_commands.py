from __future__ import annotations

import json
import subprocess
import sys

import pytest


pytestmark = pytest.mark.ui


def _run_cli(*args: str) -> dict:
    result = subprocess.run(
        [sys.executable, "-m", "mvpctl.cli", *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def test_cli_observe_act_read_loop():
    _run_cli("close", "qt_dockwidgets")
    try:
        launch = _run_cli("launch", "qt_dockwidgets")
        assert launch["title"] == "Dock Widgets"

        observation = _run_cli("observe", "qt_dockwidgets", "--no-screenshot")
        assert "John Doe, Harmony Enterprises, 12 Lakeside, Ambleton" in observation["list_items"]
        assert "click-text" in observation["allowed_actions"]

        action = _run_cli(
            "act",
            "qt_dockwidgets",
            "click-text",
            "John Doe, Harmony Enterprises, 12 Lakeside, Ambleton",
        )
        assert action["status"] == "ok"

        letter = _run_cli("read", "qt_dockwidgets", "letter-text")
        assert "Dear John Doe" in letter["value"]
        assert "Harmony Enterprises" in letter["value"]
    finally:
        _run_cli("close", "qt_dockwidgets")
