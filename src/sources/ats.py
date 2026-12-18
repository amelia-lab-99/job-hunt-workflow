"""Public ATS job-board APIs: Greenhouse, Lever, Ashby.

These are official JSON endpoints meant for embedding boards, so they are
stable and don't violate scraping terms. Add company "tokens" in config.yaml.
Invalid tokens are skipped with a warning.
"""
from __future__ import annotations

from .common import client, strip_html, epoch_ms_to_iso, pretty_company


def fetch_greenhouse(token: str) -> list[dict]:
    url = f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true"
    out: list[dict] = []
    try:
        with client() as c:
            r = c.get(url)
            r.raise_for_status()
            data = r.json()
        for j in data.get("jobs", []):
            out.append(
                dict(
                    title=j.get("title", ""),
                    company=pretty_company(token),
                    location=(j.get("location") or {}).get("name", ""),
                    url=j.get("absolute_url", ""),
                    description=strip_html(j.get("content", "")),
                    date_posted=j.get("updated_at", "") or j.get("first_published", ""),
                    source=f"greenhouse:{token}",
                )
            )
    except Exception as e:
        print(f"  [greenhouse:{token}] skipped ({type(e).__name__})")
    return out


def fetch_lever(token: str) -> list[dict]:
    url = f"https://api.lever.co/v0/postings/{token}?mode=json"
    out: list[dict] = []
    try:
        with client() as c:
            r = c.get(url)
            r.raise_for_status()
            data = r.json()
        for j in data:
            cats = j.get("categories") or {}
            out.append(
                dict(
                    title=j.get("text", ""),
                    company=pretty_company(token),
                    location=cats.get("location", ""),
                    url=j.get("hostedUrl", ""),
                    description=strip_html(j.get("descriptionPlain") or j.get("description", "")),
                    date_posted=epoch_ms_to_iso(j.get("createdAt")),
                    source=f"lever:{token}",
                )
            )
    except Exception as e:
        print(f"  [lever:{token}] skipped ({type(e).__name__})")
    return out


def fetch_ashby(token: str) -> list[dict]:
    url = f"https://api.ashbyhq.com/posting-api/job-board/{token}?includeCompensation=true"
    out: list[dict] = []
    try:
        with client() as c:
            r = c.get(url)
            r.raise_for_status()
            data = r.json()
        for j in data.get("jobs", []):
            out.append(
                dict(
                    title=j.get("title", ""),
                    company=pretty_company(token),
                    location=j.get("location", ""),
                    url=j.get("jobUrl", ""),
                    description=strip_html(j.get("descriptionHtml") or j.get("descriptionPlain", "")),
                    date_posted=j.get("publishedAt", ""),
                    source=f"ashby:{token}",
                    is_remote=bool(j.get("isRemote", False)),
                )
            )
    except Exception as e:
        print(f"  [ashby:{token}] skipped ({type(e).__name__})")
    return out


def fetch_all(ats_cfg: dict) -> list[dict]:
    rows: list[dict] = []
    for token in ats_cfg.get("greenhouse", []) or []:
        rows += fetch_greenhouse(token)
    for token in ats_cfg.get("lever", []) or []:
        rows += fetch_lever(token)
    for token in ats_cfg.get("ashby", []) or []:
        rows += fetch_ashby(token)
    print(f"  [ats] {len(rows)} postings from "
          f"{len(ats_cfg.get('greenhouse') or [])} GH + "
          f"{len(ats_cfg.get('lever') or [])} Lever + "
          f"{len(ats_cfg.get('ashby') or [])} Ashby boards")
    return rows
