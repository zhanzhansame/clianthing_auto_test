from __future__ import annotations

import argparse

from pywinauto import Application


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect a running UIA application window.")
    parser.add_argument("--exe", required=True, help="Executable path to connect to")
    parser.add_argument("--title", default=".*", help="Window title regex")
    args = parser.parse_args()

    app = Application(backend="uia").connect(path=args.exe)
    window = app.window(title_re=args.title)
    window.print_control_identifiers()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
