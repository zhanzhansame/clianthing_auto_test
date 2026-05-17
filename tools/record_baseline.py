from __future__ import annotations

from pathlib import Path


def main() -> int:
    Path("artifacts/controls").mkdir(parents=True, exist_ok=True)
    print("Baseline recorder placeholder. Use tools/inspect_uia.py for the current PoC.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
