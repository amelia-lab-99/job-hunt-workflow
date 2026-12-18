"""Orchestrator: fetch -> normalize -> dedupe -> score -> write to Obsidian.

Each posting is scored against EVERY profile and assigned to the best-fitting
one (so a posting pulled by one profile's query won't be mislabeled).

Usage:
    python -m src.main                # all profiles, all enabled sources
    python -m src.main --profile <name from config.yaml>
    python -m src.main --no-jobspy    # skip the LinkedIn/Indeed scraper
    python -m src.main --fresh        # ignore the seen-cache (re-show everything)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys

from .config import ROOT, load_config
from .models import Job, from_raw
from .scoring import evaluate
from . import obsidian, tracker
from .sources import (ats, jobspy_src, rss, workday, eightfold,
                      smartrecruiters, bamboohr, icims, pinpoint, rippling)

SEEN_PATH = ROOT / "data" / "seen.json"
SEEN_TTL_DAYS = 60          # forget a posting after this many days, so a job that
                            # is REPOSTED later resurfaces instead of being hidden
                            # forever (a repost usually means they're still hiring).


def load_seen() -> dict:
    """Load the de-dupe cache, dropping entries older than SEEN_TTL_DAYS.

    Legacy entries with no `first_seen` are stamped today (so they age out from
    now on rather than living forever). Pruned entries are removed permanently
    when main() calls save_seen() at the end of the run.
    """
    if not SEEN_PATH.exists():
        return {}
    try:
        seen = json.loads(SEEN_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}
    today = dt.date.today().isoformat()
    cutoff = (dt.date.today() - dt.timedelta(days=SEEN_TTL_DAYS)).isoformat()
    kept: dict = {}
    for uid, v in seen.items():
        if not isinstance(v, dict):
            continue
        v.setdefault("first_seen", today)   # migrate old entries
        if v["first_seen"] >= cutoff:        # ISO dates compare lexicographically
            kept[uid] = v
    return kept


def save_seen(seen: dict) -> None:
    SEEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    SEEN_PATH.write_text(json.dumps(seen, indent=2), encoding="utf-8")


def write_excluded_log(vault: pathlib.Path, excluded: list[Job]) -> None:
    """Log domain-relevant postings the prefilter dropped, so false-negatives
    are auditable. Lives at the vault root (outside Jobs/) so it isn't parsed
    as a job note. Only 'near-miss' jobs (a core-skill hit but dropped by a
    title/seniority/PhD gate) are listed — not the whole off-target firehose."""
    path = vault / "_excluded-log.md"
    today = dt.date.today().isoformat()
    lines = [
        "# 🗑️ Excluded (prefilter dropped these)",
        f"_Run {today} · {len(excluded)} domain-relevant postings filtered out._",
        "",
        "> These had a core skill match but were dropped (wrong title/too senior/"
        "no PhD signal/below min-score). Scan for anything the keyword rules got "
        "wrong; regenerated every run.",
        "",
    ]
    if excluded:
        lines += ["| Title | Company | Why dropped |", "|---|---|---|"]
        for j in sorted(excluded, key=lambda x: x.company.lower()):
            why = "; ".join(j.score_reasons) or "no match"
            title = obsidian._safe(j.title, 60)
            comp = obsidian._safe(j.company, 28)
            lines.append(f"| {title} | {comp} | {why} |")
    else:
        lines.append("_None this run._")
    path.write_text("\n".join(lines), encoding="utf-8")


def gather(cfg: dict, profiles: list[str], use_jobspy: bool) -> list[dict]:
    """Fetch raw postings from all enabled sources (profile-agnostic)."""
    rows: list[dict] = []
    sources = cfg["sources"]

    if sources.get("ats", {}).get("enabled"):
        print("Fetching ATS boards…")
        rows += ats.fetch_all(sources["ats"])

    if sources.get("workday", {}).get("enabled"):
        print("Fetching Workday boards…")
        rows += workday.fetch_all(sources["workday"].get("boards", []))

    if sources.get("eightfold", {}).get("enabled"):
        print("Fetching Eightfold boards…")
        rows += eightfold.fetch_all(sources["eightfold"].get("boards", []))

    if sources.get("smartrecruiters", {}).get("enabled"):
        print("Fetching SmartRecruiters boards…")
        rows += smartrecruiters.fetch_all(sources["smartrecruiters"].get("companies", []))

    if sources.get("bamboohr", {}).get("enabled"):
        print("Fetching BambooHR boards…")
        rows += bamboohr.fetch_all(sources["bamboohr"].get("subdomains", []))

    if sources.get("icims", {}).get("enabled"):
        print("Fetching iCIMS feeds…")
        rows += icims.fetch_all(sources["icims"].get("portals", []))

    if sources.get("pinpoint", {}).get("enabled"):
        print("Fetching Pinpoint boards…")
        rows += pinpoint.fetch_all(sources["pinpoint"].get("subdomains", []))

    if sources.get("rippling", {}).get("enabled"):
        print("Fetching Rippling boards…")
        rows += rippling.fetch_all(sources["rippling"].get("boards", []))

    if sources.get("rss", {}).get("enabled"):
        print("Fetching RSS feeds…")
        rows += rss.fetch(sources["rss"].get("feeds", []))

    if use_jobspy and sources.get("jobspy", {}).get("enabled"):
        # Union of every selected profile's queries, fetched once each.
        queries = []
        for p in profiles:
            for q in cfg["profiles"][p]["queries"]:
                if q not in queries:
                    queries.append(q)
        print(f"Fetching JobSpy ({', '.join(sources['jobspy'].get('sites', []))})…")
        rows += jobspy_src.fetch(queries, sources["jobspy"])

    return rows


def best_match(raw: dict, cfg: dict, profiles: list[str]) -> Job | None:
    """Score a posting against each profile; return the best passing Job.

    A `company_profile` override in config forces a named employer into one
    profile, instead of the score-based guess."""
    eff = profiles
    company = (raw.get("company") or "").lower()
    for name, prof in (cfg.get("company_profile") or {}).items():
        if str(name).lower() in company and prof in profiles:
            eff = [prof]
            break
    winner: Job | None = None
    for p in eff:
        job = from_raw(raw, p)
        if evaluate(job, cfg) and (winner is None or job.score > winner.score):
            winner = job
    return winner


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Job Hunt Wizard")
    ap.add_argument("--profile", help="only this profile (a name from config.yaml)")
    ap.add_argument("--no-jobspy", action="store_true", help="skip LinkedIn/Indeed scraper")
    ap.add_argument("--fresh", action="store_true", help="ignore the seen-cache")
    ap.add_argument("--config", help="path to config.yaml")
    args = ap.parse_args(argv)

    cfg = load_config(args.config)
    known = list(cfg["profiles"].keys())
    if args.profile and args.profile not in known:
        print(f"Unknown --profile {args.profile!r}. config.yaml has: {', '.join(known)}")
        return 2
    profiles = [args.profile] if args.profile else known
    vault = pathlib.Path(cfg["output"]["vault_path"])
    obsidian.ensure_vault(vault)

    raw_jobs = gather(cfg, profiles, use_jobspy=not args.no_jobspy)
    print(f"\nFetched {len(raw_jobs)} raw postings. Scoring against {profiles}…")

    # Best-profile assignment + de-dupe (highest score per posting wins).
    best: dict[str, Job] = {}
    excluded: list[Job] = []      # domain-relevant postings that got filtered out
    for raw in raw_jobs:
        if not raw.get("title") or not raw.get("company"):
            continue
        job = best_match(raw, cfg, profiles)
        if job is None:
            # Audit trail: re-evaluate once to capture WHY it was dropped, and
            # keep only the near-misses (had a domain-skill hit) so the log is a
            # useful false-negative check, not the whole ATS firehose.
            probe = from_raw(raw, profiles[0])
            evaluate(probe, cfg)
            if any(r.startswith("core:") for r in probe.score_reasons):
                excluded.append(probe)
            continue
        if job.uid not in best or job.score > best[job.uid].score:
            best[job.uid] = job

    seen = {} if args.fresh else load_seen()
    fresh_matches = [j for uid, j in best.items() if (args.fresh or uid not in seen)]
    fresh_matches.sort(key=lambda j: j.score, reverse=True)

    cap = cfg["output"].get("max_jobs_per_run", 80)
    fresh_matches = fresh_matches[:cap]

    print(f"Kept {len(best)} matches total, {len(fresh_matches)} new this run.")

    # Assign per-week ids per profile (e.g. ABC-01.., XYZ-01..), same order as
    # the dashboard (score desc within profile), so filenames and dashboard
    # agree. Prefixes come from config.yaml, so any profile names work.
    prefixes = obsidian.profile_prefixes(cfg.get("profiles"))
    for profile, prefix in prefixes.items():
        rows = sorted([j for j in fresh_matches if j.profile == profile],
                      key=lambda j: j.score, reverse=True)
        for i, j in enumerate(rows, 1):
            j.jid = f"{prefix}-{i:02d}"

    week = f"Week-{dt.date.today().isoformat()}"
    today = dt.date.today().isoformat()
    # Never write a second note for a job that already has one: its note may
    # carry a status the user set (applied/interview/...), and a duplicate
    # would show up on the boards as a fresh `new` row.
    already = obsidian.existing_uids(vault)
    written = skipped_existing = 0
    for job in fresh_matches:
        if job.uid in already:
            seen[job.uid] = {"title": job.title, "company": job.company,
                             "profile": job.profile, "score": job.score,
                             "first_seen": today}
            skipped_existing += 1
            continue
        obsidian.write_job_note(vault, job, subfolder=week)
        seen[job.uid] = {"title": job.title, "company": job.company,
                         "profile": job.profile, "score": job.score,
                         "first_seen": today}
        written += 1

    # Audit log of domain-relevant postings the prefilter dropped (favour recall:
    # this is where you'd spot a good job the keyword rules wrongly excluded).
    write_excluded_log(vault, excluded)

    # All boards (weekly + home index + master tracker) are generated from the
    # notes we just wrote, so they stay consistent and refresh together.
    tracker.regenerate_boards(vault)
    if not args.fresh:
        save_seen(seen)

    print(f"\n✅ Wrote {written} job notes + weekly dashboard to:\n   {vault}")
    if skipped_existing:
        print(f"   ({skipped_existing} already had a note — left alone, so their status is kept.)")
    if fresh_matches:
        print("\nTop matches:")
        for j in fresh_matches[:10]:
            print(f"  [{j.score:>3}] {j.profile:<7} {j.title[:45]:<45} @ {j.company[:25]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
