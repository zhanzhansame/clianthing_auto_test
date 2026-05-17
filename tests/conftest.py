from __future__ import annotations

import pytest

from drivers.ocr_driver import OcrDriver
from mvpctl.app import QtApplication, load_settings
from mvpctl.evidence import EvidenceStore
from mvpctl.ui import UiController, UiObserver


@pytest.fixture(scope="session")
def settings():
    return load_settings()


@pytest.fixture
def qt_app(settings):
    if settings.aut_exe is None:
        pytest.skip("Set MVP_AUT_EXE to the built Qt Application example executable.")

    app = QtApplication(settings)
    app.close_if_running()
    app.start()
    yield app
    app.close_if_running()


@pytest.fixture
def main_window(qt_app):
    window = qt_app.window()
    window.wait("visible", timeout=10)
    return window


@pytest.fixture
def evidence(settings):
    return EvidenceStore(settings.evidence_dir)


@pytest.fixture
def ocr_reader(settings):
    if settings.tesseract_cmd is None:
        return None
    return OcrDriver(settings.tesseract_cmd)


@pytest.fixture
def ui_controller(main_window, settings):
    return UiController(main_window, backend=settings.backend)


@pytest.fixture
def ui_observer(main_window, evidence, ocr_reader):
    return UiObserver(main_window, evidence, ocr_reader)
