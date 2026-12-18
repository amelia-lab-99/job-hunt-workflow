"""Pinpoint (pinpointhq.com) public postings JSON.

Primary:
    GET https://<sub>.pinpointhq.com/postings.json
Fallback:
    GET https://<sub>.pinpointhq.com/api/v1/jobs.json
"""
from __future__ import annotations

from .common import client, strip_html, pretty_company


def _try_json(c, url: str):
    r = c.get(url)
    r.raise_for_status()
    return r.json()


def _location(loc) -> str:
    if isinstance(loc, str):
        return loc
    if isinstance(loc, dict):
        parts = [loc.get("city"), loc.get("region") or loc.get("state"), loc.get("country")]
        return ", ".join(p for p in parts if p)
    return ""


def fetch_subdomain(sub: str) -> list[dict]:
    out: list[dict] = []
    try:
        with client() as c:
            postings = None
            try:
                postings = _try_json(c, f"https://{sub}.pinpointhq.com/postings.json")
            except Exception:
                postings = _try_json(c, f"https://{sub}.pinpointhq.com/api/v1/jobs.json")
            # Normalize: some responses wrap the array under "data" or "jobs".
            if isinstance(postings, dict):
                postings = (postings.get("data") or postings.get("jobs")
                            or postings.get("postings") or [])
            for j in postings or []:
                jid = str(j.get("id") or "")
                title = j.get("title") or j.get("name") or ""
                url = (j.get("url") or j.get("apply_url")
                       or (f"https://{sub}.pinpointhq.com/postings/{jid}" if jid else ""))
                desc = strip_html(j.get("description_html")
                                  or j.get("description") or "")
                out.append(dict(
                    title=title,
                    company=pretty_company(sub),
                    location=_location(j.get("location")),
                    url=url,
                    description=desc,
                    date_posted=str(j.get("created_at")
                                    or j.get("published_at") or ""),
                    source=f"pinpoint:{sub}",
                ))
    except Exception as e:
        print(f"  [pinpoint:{sub}] skipped ({type(e).__name__})")
    return out


def fetch_all(subdomains) -> list[dict]:
    rows: list[dict] = []
    for sub in subdomains or []:
        rows += fetch_subdomain(sub)
    print(f"  [pinpoint] {len(rows)} postings from {len(subdomains or [])} subdomains")
    return rows
