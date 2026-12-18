"""Workday-CXS public job-board adapter.

Big pharma often posts on tenant.wdN.myworkdayjobs.com (Workday). The public
CXS search endpoint returns job lists + details. Configure per company by the
CXS jobs URL, which you can derive from the careers URL:

    Careers URL:  https://roche.wd3.myworkdayjobs.com/en-US/gene
    CXS URL:      https://roche.wd3.myworkdayjobs.com/wday/cxs/roche/gene/jobs

The CXS URL is just "wday/cxs/<tenant>/<site>/jobs" instead of "en-US/<site>".
One search per configured keyword; postings are deduped in main via `uid`.
"""
from __future__ import annotations

import re
from .common import client, strip_html


def _search(cxs_url: str, keyword: str, limit: int) -> list[dict]:
    postings: list[dict] = []
    offset = 0
    page = min(20, limit)
    with client() as c:
        while offset < limit:
            payload = {
                "appliedFacets": {},
                "limit": page,
                "offset": offset,
                "searchText": keyword or "",
            }
            r = c.post(cxs_url, json=payload)
            r.raise_for_status()
            data = r.json()
            batch = data.get("jobPostings", []) or []
            postings.extend(batch)
            if len(batch) < page:
                break
            offset += page
    return postings[:limit]


def _detail(cxs_url: str, external_path: str) -> dict:
    """external_path looks like '/job/Foster-City/Research-Scientist_R00123'."""
    base = cxs_url.rsplit("/jobs", 1)[0]  # .../wday/cxs/<tenant>/<site>
    tail = external_path if external_path.startswith("/") else f"/{external_path}"
    url = f"{base}{tail}"
    with client() as c:
        r = c.get(url)
        r.raise_for_status()
        return (r.json().get("jobPostingInfo") or {})


def _public_url(cxs_url: str, external_path: str) -> str:
    """Convert wday/cxs/<tenant>/<site>/jobs → en-US/<site><external_path>."""
    m = re.match(r"(https?://[^/]+)/wday/cxs/[^/]+/([^/]+)/jobs", cxs_url)
    if not m:
        return cxs_url + external_path
    host, site = m.group(1), m.group(2)
    return f"{host}/en-US/{site}{external_path}"


def fetch_workday(spec: dict) -> list[dict]:
    """spec keys: name, cxs_url, keyword(s) (str or list), limit (per keyword)."""
    name = spec.get("name") or "Workday"
    cxs_url = (spec.get("cxs_url") or "").strip().rstrip("/")
    if not cxs_url.endswith("/jobs"):
        cxs_url = cxs_url + "/jobs"
    kw = spec.get("keyword", "scientist")
    keywords = kw if isinstance(kw, list) else [kw]
    limit = int(spec.get("limit", 25))
    if not cxs_url:
        return []

    seen_paths: set[str] = set()
    out: list[dict] = []
    for keyword in keywords:
        try:
            postings = _search(cxs_url, keyword, limit)
        except Exception as e:
            print(f"  [workday:{name}:{keyword}] search skipped ({type(e).__name__})")
            continue
        for p in postings:
            ext_path = p.get("externalPath", "")
            if not ext_path or ext_path in seen_paths:
                continue
            seen_paths.add(ext_path)
            title = p.get("title", "")
            loc = p.get("locationsText") or ""
            posted = p.get("postedOn") or ""
            desc = ""
            try:
                d = _detail(cxs_url, ext_path)
                desc = strip_html(d.get("jobDescription", ""))
                loc = d.get("location", loc) or loc
                posted = d.get("startDate", posted) or posted
            except Exception:
                pass
            out.append(dict(
                title=title,
                company=name,
                location=loc,
                url=_public_url(cxs_url, ext_path),
                description=desc,
                date_posted=posted,
                source=f"workday:{name}",
            ))
    return out


def fetch_all(boards) -> list[dict]:
    rows: list[dict] = []
    for spec in boards or []:
        rows += fetch_workday(spec)
    print(f"  [workday] {len(rows)} postings from {len(boards or [])} boards")
    return rows
