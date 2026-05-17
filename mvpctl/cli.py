from __future__ import annotations

import argparse
import json
from pathlib import Path

from mvpctl.app import AppSession
from mvpctl.case_runner import YamlCaseRunner, discover_cases
from mvpctl.config import ROOT


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mvpctl", description="MVP UI automation command line")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run YAML cases")
    run_parser.add_argument("path", nargs="?", default="cases/smoke", help="YAML case file or directory")

    launch_parser = subparsers.add_parser("launch", help="Launch an application and leave it running")
    launch_parser.add_argument("app", help="Application name from configs/app.yaml")

    observe_parser = subparsers.add_parser("observe", help="Observe a running application as JSON")
    observe_parser.add_argument("app", help="Application name from configs/app.yaml")
    observe_parser.add_argument("--no-screenshot", action="store_true", help="Skip screenshot capture")

    act_parser = subparsers.add_parser("act", help="Execute one UI action against a running application")
    act_parser.add_argument("app", help="Application name from configs/app.yaml")
    act_parser.add_argument("action", choices=["click-text", "click-button", "hotkey", "type-text"])
    act_parser.add_argument("value", help="Action value, such as visible text, button title, keys, or text")

    read_parser = subparsers.add_parser("read", help="Read a value from a running application")
    read_parser.add_argument("app", help="Application name from configs/app.yaml")
    read_parser.add_argument("target", choices=["title", "visible-texts", "letter-text"])

    close_parser = subparsers.add_parser("close", help="Close a running application")
    close_parser.add_argument("app", help="Application name from configs/app.yaml")

    return parser


def _print_json(payload: dict) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "run":
        case_root = Path(args.path)
        if not case_root.is_absolute():
            case_root = ROOT / case_root
        reports = [YamlCaseRunner(path).run() for path in discover_cases(case_root)]
        for report in reports:
            print(f"{report.case_id}: {len(report.steps)} steps passed")
        return 0

    if args.command == "launch":
        session = AppSession.from_name(args.app)
        session.launch()
        _print_json({"status": "ok", "app": session.name, "title": session.driver.title()})
        return 0

    if args.command == "observe":
        session = AppSession.from_name(args.app)
        session.connect_or_launch()
        screenshot_path = None
        if not args.no_screenshot:
            screenshot_path = ROOT / "artifacts" / "screenshots" / f"observe_{session.name}.png"
        payload = session.driver.observe(screenshot_path=screenshot_path)
        payload["status"] = "ok"
        payload["app"] = session.name
        _print_json(payload)
        return 0

    if args.command == "act":
        session = AppSession.from_name(args.app)
        session.connect_or_launch()
        if args.action == "click-text":
            session.driver.click_text(args.value)
        elif args.action == "click-button":
            session.driver.click_button(args.value)
        elif args.action == "hotkey":
            session.driver.hotkey(args.value)
        elif args.action == "type-text":
            session.driver.type_text(args.value)
        _print_json({"status": "ok", "app": session.name, "action": args.action, "value": args.value})
        return 0

    if args.command == "read":
        session = AppSession.from_name(args.app)
        session.connect_or_launch()
        if args.target == "title":
            value = session.driver.title()
        elif args.target == "visible-texts":
            value = session.driver.visible_texts()
        elif args.target == "letter-text":
            value = session.driver.letter_text()
        else:
            raise ValueError(args.target)
        _print_json({"status": "ok", "app": session.name, "target": args.target, "value": value})
        return 0

    if args.command == "close":
        session = AppSession.from_name(args.app)
        try:
            session.driver.connect()
        except Exception:
            _print_json({"status": "ok", "app": session.name, "closed": False, "message": "not running"})
            return 0
        session.close()
        _print_json({"status": "ok", "app": session.name, "closed": True})
        return 0

    raise ValueError(args.command)


if __name__ == "__main__":
    raise SystemExit(main())
