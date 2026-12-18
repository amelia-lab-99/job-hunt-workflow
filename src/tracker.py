"""Generate all Obsidian boards FROM the job notes (single source of truth).

Reads JobHunt-Vault/Jobs/**/*.md frontmatter + description, then writes:
  - Dashboards/Week-*.md  — per-week discovery board, now with a Status column
  - Dashboards/Home.md    — home index linking the weeks
  - Tracker.md            — master pipeline: only the jobs you've applied to

Because everything is generated from the notes, `python -m src.tracker` (or
refresh-tracker.bat) refreshes all boards after you change a note's status —
no re-fetching. The weekly search (src/main.py) calls this at the end too.
"""
from __future__ import annotations

import datetime as dt
import pathlib
import re
from collections import Counter

import yaml

from . import obsidian
from .config import load_config

STATUS_LABEL = {
    "new": "🆕 New", "interested": "⭐ Interested", "applied": "✅ Applied",
    "interview": "📞 Interview", "offer": "🎉 Offer", "rejected": "❌ Rejected",
    "skip": "🚫 Skip",
}
ALL_STATUSES = ["offer", "interview", "applied", "interested", "new", "rejected", "skip"]
# The "master tracker" = jobs you've actually engaged with (applied onward).
PIPELINE = ["offer", "interview", "applied", "rejected"]
# 3-tier fit rating from the /rank verdict, shown as stars everywhere.
VERDICT_RANK = {"apply": 0, "maybe": 1, "skip": 2}
VERDICT_STARS = {"apply": "★★★", "maybe": "★★☆", "skip": "★☆☆"}


# --- note parsing ------------------------------------------------------------
def _frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    try:
        return yaml.safe_load(text[3:end]) or {}
    except Exception:
        return {}


def _jid_from_stem(stem: str) -> str:
    m = re.match(r"^((?:BIO|AG)-\d+)\b", stem)
    return m.group(1) if m else ""


def _jid_key(jid: str):
    m = re.match(r"([A-Za-z]+)-(\d+)", jid or "")
    return (m.group(1), int(m.group(2))) if m else ("ZZ", 9999)


def _parse_note(p: pathlib.Path) -> dict:
    text = p.read_text(encoding="utf-8")
    fm = _frontmatter(text)
    desc = ""
    idx = text.find("## Job description")
    if idx != -1:
        desc = text[idx + len("## Job description"):].strip()
    status = str(fm.get("status", "new")).strip().lower()
    try:
        ms = int(fm.get("match_score", fm.get("score", 0)) or 0)
    except (TypeError, ValueError):
        ms = 0
    return {
        "week": p.parent.name if p.parent.name.startswith("Week-") else "Week-misc",
        "jid": str(fm.get("jid") or _jid_from_stem(p.stem)),
        "status": status if status in STATUS_LABEL else "new",
        "title": str(fm.get("title", "")),
        "company": str(fm.get("company", "")),
        "url": str(fm.get("url", "")),
        "profile": str(fm.get("profile", "")),
        "verdict": str(fm.get("verdict", "") or ""),
        "match_score": ms,
        "desc": desc,
        "stem": p.stem,
    }


def _read_rows(vault: pathlib.Path) -> list[dict]:
    # Move an old `Week-*` folder into `Jobs/_archive/` to drop it from all
    # boards without deleting the notes.
    return [_parse_note(p) for p in sorted((vault / "Jobs").glob("**/*.md"))
            if "_archive" not in p.parts]


# --- board writers -----------------------------------------------------------
def _write_weekly(vault: pathlib.Path, rows: list[dict]) -> None:
    # Companies you've already engaged (applied onward) — used to flag a repost
    # on the discovery board so you don't re-apply blindly.
    engaged_companies = {r["company"].strip().lower()
                         for r in rows
                         if r["status"] in PIPELINE and r["company"].strip()}
    weeks: dict[str, list[dict]] = {}
    for r in rows:
        weeks.setdefault(r["week"], []).append(r)
    for week, wrows in weeks.items():
        date = week.replace("Week-", "")
        shown = [r for r in wrows if r["status"] != "skip"]  # hide off-target/skip
        skipped = len(wrows) - len(shown)
        cnt = Counter(r["status"] for r in shown)
        chips = " · ".join(f"{STATUS_LABEL[s]}: {cnt[s]}" for s in ALL_STATUSES if cnt[s])
        tail = f" · 🚫 {skipped} off-target hidden" if skipped else ""
        lines = [f"# 🎯 Job Hunt — week of {date}",
                 f"_{len(shown)} matches · {chips}{tail}_  ← [[Home|home]] · [[Tracker]]",
                 ""]
        # Sections come from the profiles actually present in that week's
        # notes, so any profile names from config.yaml work.
        profiles = sorted({r["profile"] for r in wrows if r.get("profile")})
        for profile in profiles:
            prows = sorted([r for r in shown if r["profile"] == profile],
                           key=_fit_key)  # ranked: ★★★ Apply → ★☆☆ Skip
            label = str(profile).replace("_", " ").replace("-", " ").title()
            lines.append(f"## {label} — {len(prows)} matches")
            if not prows:
                lines.append("_None._\n")
                continue
            lines.append("| # | Fit | Status | Title | Company | Apply |")
            lines.append("|---|:--:|:--:|---|---|---|")
            for r in prows:
                link = f"[apply]({r['url']})" if r["url"] else ""
                comp = obsidian._safe(r["company"], 24)
                # ↩︎ = you already applied to this company (see the Tracker).
                if r["status"] == "new" and r["company"].strip().lower() in engaged_companies:
                    comp += " ↩︎"
                lines.append(
                    f"| {r['jid'] or '—'} | {_fit(r)} | {STATUS_LABEL[r['status']]} | "
                    f"[[{r['stem']}\\|{obsidian._safe(r['title'], 48)}]] | "
                    f"{comp} | {link} |"
                )
            lines.append("")
        if engaged_companies:
            lines.append("_↩︎ = you've already applied to this company (see [[Tracker]])._")
        (vault / "Dashboards" / f"{week}.md").write_text("\n".join(lines), encoding="utf-8")


def _write_index(vault: pathlib.Path) -> None:
    boards = sorted((vault / "Dashboards").glob("Week-*.md"), reverse=True)
    lines = ["# 🏠 Job Hunt — Home", "",
             "Weekly discovery boards (newest first) · master pipeline → [[Tracker]]", ""]
    if boards:
        for i, p in enumerate(boards):
            try:
                summary = p.read_text(encoding="utf-8").splitlines()[1].strip().strip("_")
            except Exception:
                summary = ""
            lines.append(f"- [[{p.stem}]] — {summary}{'  ← latest' if i == 0 else ''}")
    else:
        lines.append("_No runs yet._")
    (vault / "Dashboards" / "Home.md").write_text("\n".join(lines), encoding="utf-8")


def _fit(r: dict) -> str:
    """Star rating: from the /rank verdict, or match-score stars before ranking."""
    return VERDICT_STARS.get(r["verdict"].strip().lower(), obsidian.stars(r["match_score"]))


def _fit_key(r: dict):
    return (VERDICT_RANK.get(r["verdict"].strip().lower(), 3), -r["match_score"])


def _write_master(vault: pathlib.Path, rows: list[dict]) -> None:
    today = dt.date.today().isoformat()
    counts = Counter(r["status"] for r in rows)
    chips = " · ".join(f"{STATUS_LABEL[s]}: {counts.get(s, 0)}" for s in ALL_STATUSES)
    engaged = sum(counts.get(s, 0) for s in PIPELINE)
    lines = ["# 📋 Master Tracker — my applications",
             f"_Updated {today} · {engaged} in pipeline · {len(rows)} total tracked_", "",
             chips, "",
             "> Only jobs you've **applied** to (and their outcomes) appear here. "
             "Set a note's `status` to `applied`/`interview`/`offer`/`rejected`, then "
             "rerun `python -m src.tracker` (or refresh-tracker.bat). "
             "Browse all matches in the weekly boards → [[Home]].", ""]
    any_rows = False
    for s in PIPELINE:
        group = [r for r in rows if r["status"] == s]
        if not group:
            continue
        any_rows = True
        group.sort(key=_fit_key)
        lines.append(f"## {STATUS_LABEL[s]} ({len(group)})")
        lines.append("| Fit | Title | Company | Area | Link |")
        lines.append("|:--:|---|---|:--:|---|")
        for r in group:
            link = f"[apply]({r['url']})" if r["url"] else ""
            lines.append(
                f"| {_fit(r)} | [[{r['stem']}\\|{obsidian._safe(r['title'], 48)}]] "
                f"| {obsidian._safe(r['company'], 24)} | {r['profile']} | {link} |"
            )
        lines.append("")
    if not any_rows:
        lines.append("_No applications yet — set a job note's `status` to `applied`._")
    (vault / "Tracker.md").write_text("\n".join(lines), encoding="utf-8")


def regenerate_boards(vault: pathlib.Path) -> int:
    """Rebuild weekly boards + home index + master tracker from the notes."""
    rows = _read_rows(vault)
    _write_weekly(vault, rows)
    _write_index(vault)
    _write_master(vault, rows)
    return len(rows)


def main() -> int:
    cfg = load_config()
    vault = pathlib.Path(cfg["output"]["vault_path"])
    n = regenerate_boards(vault)
    print(f"✅ Boards refreshed from {n} job notes → {vault}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
