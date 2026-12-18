"""Rippling ATS public job-board adapter.

Try in order:
    GET https://api.rippling.com/platform/api/ats_candidate/v1/job-board/<slug>/jobs
    GET https://ats.rippling.com/api/v1/job-boards/<slug>/jobs
Detail (best-effort, at /jobs/<id>):
    <base>/<slug>/jobs/<id>
"""
from __future__ import annotations

from .common import client, strip_html


# Endpoints tried in order. API_A is the current public path (verified 2026-11-04);
# the other two are legacy fallbacks kept in case a board is still on them.
API_A = "https://api.rippling.com/platform/api/ats/v1/board/{slug}/jobs"
API_B = "https://api.rippling.com/platform/api/ats_candidate/v1/job-board/{slug}/jobs"
API_C = "https://ats.rippling.com/api/v1/job-boards/{slug}/jobs"
DETAIL_A = "https://api.rippling.com/platform/api/ats/v1/board/{slug}/jobs/{jid}"
DETAIL_B = "https://api.rippling.com/platform/api/ats_candidate/v1/job-board/{slug}/jobs/{jid}"
DETAIL_C = "https://ats.rippling.com/api/v1/job-boards/{slug}/jobs/{jid}"


def _location(loc) -> str:
    if isinstance(loc, str):
        return loc
    if isinstance(loc, dict):
        parts = [loc.get("city"), loc.get("state") or loc.get("region"),
                 loc.get("country")]
        s = ", ".join(p for p in parts if p)
        return s or (loc.get("name") or "")
    if isinstance(loc, list):
        return ", ".join(_location(x) for x in loc if x)
    return ""


def _list(c, slug: str) -> tuple[list[dict], str]:
    """Return (jobs, which_api) — which_api is 'A', 'B', or 'C'."""
    last = None
    for tmpl, which in ((API_A, "A"), (API_B, "B"), (API_C, "C")):
        try:
            r = c.get(tmpl.format(slug=slug))
            r.raise_for_status()
            return _unwrap(r.json()), which
        except Exception as e:
            last = e
    raise last


def _unwrap(data) -> list[dict]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for k in ("items", "results", "jobs", "data"):
            v = data.get(k)
            if isinstance(v, list):
                return v
    return []


def _detail(c, slug: str, jid: str, which: str) -> dict:
    tmpl = {"A": DETAIL_A, "B": DETAIL_B, "C": DETAIL_C}.get(which, DETAIL_A)
    try:
        r = c.get(tmpl.format(slug=slug, jid=jid))
        r.raise_for_status()
        return r.json() or {}
    except Exception:
        return {}


def fetch_board(spec: dict) -> list[dict]:
    name = spec.get("name") or spec.get("slug") or "Rippling"
    slug = (spec.get("slug") or "").strip()
    if not slug:
        return []
    out: list[dict] = []
    try:
        with client() as c:
            jobs, which = _list(c, slug)
            for j in jobs:
                jid = str(j.get("id") or j.get("uuid") or "")
                title = j.get("name") or j.get("title") or ""
                desc = strip_html(
                    j.get("description_html") or j.get("description") or ""
                )
                if not desc and jid:
                    d = _detail(c, slug, jid, which)
                    desc = strip_html(
                        d.get("description_html") or d.get("description") or ""
                    )
                apply_url = (j.get("apply_url") or j.get("url")
                             or f"https://ats.rippling.com/{slug}/jobs/{jid}")
                out.append(dict(
                    title=title,
                    company=name,
                    location=_location(j.get("location")
                                       or j.get("locations")
                                       or j.get("work_location")),
                    url=apply_url,
                    description=desc,
                    date_posted=str(j.get("published_at")
                                    or j.get("created_at") or ""),
                    source=f"rippling:{slug}",
                ))
    except Exception as e:
        print(f"  [rippling:{slug}] skipped ({type(e).__name__})")
    return out


def fetch_all(boards) -> list[dict]:
    rows: list[dict] = []
    for spec in boards or []:
        rows += fetch_board(spec)
    print(f"  [rippling] {len(rows)} postings from {len(boards or [])} boards")
    return rows
