from __future__ import annotations

import os
from pathlib import Path

import pytest
from pywinauto import clipboard
from pywinauto.keyboard import send_keys

from mvpctl.app import QtApplication, Settings
from mvpctl.evidence import EvidenceStore
from mvpctl.ui import UiController, UiObserver


pytestmark = pytest.mark.ui

DOCKWIDGETS_EXE = Path("build_qt_dockwidgets/release/dockwidgets.exe")
CUSTOMER = "John Doe, Harmony Enterprises, 12 Lakeside, Ambleton"
PARAGRAPH = "Thank you for your payment which we have received today."
INSERTABLE_PARAGRAPH = "Your order has been dispatched and should be with you within 28 days."


@pytest.fixture
def dockwidgets_app():
    exe = DOCKWIDGETS_EXE.resolve()
    if not exe.exists():
        pytest.skip("Build the Qt dockwidgets example before running this test.")

    qt_bin = Path(r"E:\QT5.6\5.6\mingw49_32\bin")
    mingw_bin = Path(r"E:\QT5.6\Tools\mingw492_32\bin")
    if qt_bin.exists() and mingw_bin.exists():
        os.environ["PATH"] = f"{qt_bin};{mingw_bin};{os.environ['PATH']}"

    settings = Settings(
        aut_exe=exe,
        aut_workdir=exe.parent,
        window_title_re=r".*Dock Widgets.*",
        backend="uia",
        timeout_seconds=10,
        evidence_dir=Path("artifacts/evidence/dockwidgets"),
        tesseract_cmd=None,
        api_base_url=None,
    )

    app = QtApplication(settings)
    app.close_if_running()
    app.start()
    yield app, settings
    app.close_if_running()


@pytest.fixture
def dock_window(dockwidgets_app):
    app, _settings = dockwidgets_app
    window = app.window()
    window.wait("visible", timeout=10)
    return window


@pytest.fixture
def dock_controller(dock_window):
    return UiController(dock_window, backend="uia")


@pytest.fixture
def dock_observer(dock_window, dockwidgets_app):
    _app, settings = dockwidgets_app
    return UiObserver(dock_window, EvidenceStore(settings.evidence_dir))


def _visible_text(dock_observer) -> str:
    return "\n".join(dock_observer.snapshot("dockwidgets_state").control_texts)


def _letter_text(dock_controller) -> str:
    editor = dock_controller.window.child_window(control_type="Edit")
    editor.set_focus()
    editor.click_input(coords=(20, 20))
    send_keys("^a^c")
    return clipboard.GetData()


def test_dockwidgets_window_and_docks_are_observable(dock_window, dock_observer):
    observation = dock_observer.snapshot("dockwidgets_startup")
    visible_text = "\n".join(observation.control_texts)

    assert dock_window.exists()
    assert observation.title == "Dock Widgets"
    assert observation.screenshot_path is not None
    assert observation.screenshot_path.exists()
    assert "Customers" in visible_text
    assert "Paragraphs" in visible_text
    assert CUSTOMER in visible_text
    assert PARAGRAPH in visible_text


def test_customer_and_paragraph_can_be_inserted_from_docks(dock_controller, dock_observer):
    dock_controller.click_text(CUSTOMER)
    dock_controller.click_text(INSERTABLE_PARAGRAPH)

    selected_text = _letter_text(dock_controller)

    assert "John Doe" in selected_text
    assert "Harmony Enterprises" in selected_text
    assert "12 Lakeside" in selected_text
    assert INSERTABLE_PARAGRAPH in selected_text


def test_new_letter_toolbar_resets_letter_template(dock_controller):
    dock_controller.click_text(CUSTOMER)
    dock_controller.click_button("New Letter")

    selected_text = _letter_text(dock_controller)

    assert "Dear NAME," in selected_text
    assert "ADDRESS" in selected_text
    assert "John Doe" not in selected_text
