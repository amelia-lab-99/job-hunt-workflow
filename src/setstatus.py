"""Set a job's status from the terminal, then refresh all boards.

    python -m src.setstatus ABC-08 applied
    python -m src.setstatus ABC-01 interview

Valid: new | interested | applied | interview | offer | rejected | skip
"""
from __future__ import annotations

import pathlib
import re
import sys

from .config import load_config
from . import tracker

VALID = {"new", "interested", "applied", "interview", "offer", "rejected", "skip"}


def set_status(vault: pathlib.Path, jid: str, status: str) -> str | None:
    jid = jid.strip().upper()
    for p in (vault / "Jobs").glob("**/*.md"):
        if re.match(rf"^{re.escape(jid)}\b", p.stem, re.IGNORECASE):
            text = p.read_text(encoding="utf-8")
            if re.search(r"(?m)^status:", text):
                text = re.sub(r"(?m)^status:.*$", f"status: {status}", text, count=1)
            else:  # no status line — add one right after the opening ---
                text = text.replace("---\n", f"---\nstatus: {status}\n", 1)
            p.write_text(text, encoding="utf-8")
            return p.stem
    return None


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    if len(argv) < 2:
        print(__doc__)
        return 1
    jid, status = argv[0], argv[1].strip().lower()
    if status not in VALID:
        print(f"Invalid status '{status}'. Valid: {', '.join(sorted(VALID))}")
        return 1
    cfg = load_config()
    vault = pathlib.Path(cfg["output"]["vault_path"])
    stem = set_status(vault, jid, status)
    if not stem:
        print(f"No job note found for id '{jid}'.")
        return 1
    tracker.regenerate_boards(vault)
    print(f"✅ {jid} → {status}  ({stem})\n   Boards refreshed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
