from __future__ import annotations

from pathlib import Path

import pytest

from mvpctl.case_runner import YamlCaseRunner, discover_cases


pytestmark = pytest.mark.ui


@pytest.mark.parametrize("case_path", discover_cases(Path("cases/smoke")))
def test_yaml_case(case_path):
    report = YamlCaseRunner(case_path).run()

    assert report.steps
