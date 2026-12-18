"""Eightfold Talent Intelligence public jobs API (Amgen, Bayer, and others).

Amgen's careers.amgen.com URL like /en/job/-/-/<companyId>/<jobId> is powered by
Eightfold. Its public search endpoint is /api/apply/v2/jobs.
"""
from __future__ import annotations

from .common import client, strip_html


def _fetch_page(host: str, domain: str, keyword: str, start: int, num: int) -> dict:
    url = f"https://{host}/api/apply/v2/jobs"
    params = {
        "domain": domain,
        "start": start,
        "num": num,
        "query": keyword or "",
        "sort_by": "relevance",
    }
    with client() as c:
        r = c.get(url, params=params)
        r.raise_for_status()
        return r.json() or {}


def fetch_eightfold(spec: dict) -> list[dict]:
    """spec keys: name, host, domain, keyword(s) (str or list), num (per keyword)."""
    name = spec.get("name") or "Eightfold"
    host = (spec.get("host") or "").strip().rstrip("/")
    domain = (spec.get("domain") or "").strip()
    kw = spec.get("keyword", "scientist")
    keywords = kw if isinstance(kw, list) else [kw]
    num = int(spec.get("num", 50))
    if not host or not domain:
        return []

    seen_ids: set[str] = set()
    out: list[dict] = []
    for keyword in keywords:
        # Paginate through results (Eightfold caps each page at ~50).
        positions: list[dict] = []
        page = min(50, num)
        for start in range(0, num, page):
            try:
                data = _fetch_page(host, domain, keyword, start, page)
            except Exception as e:
                print(f"  [eightfold:{name}:{keyword}@{start}] skipped ({type(e).__name__})")
                break
            batch = data.get("positions") or data.get("jobs") or []
            if not batch:
                break
            positions.extend(batch)
            if len(batch) < page:
                break
        added = 0
        for p in positions:
            pid = str(p.get("id") or p.get("position_id") or "")
            if not pid or pid in seen_ids:
                continue
            seen_ids.add(pid)
            loc = p.get("location") or ""
            if isinstance(loc, dict):
                loc = loc.get("name", "")
            if not loc and isinstance(p.get("locations"), list):
                loc = ", ".join(str(x) for x in p["locations"])
            company_id = p.get("company_id") or p.get("business_unit_id") or ""
            url = f"https://{host}/en/job/-/-/{company_id}/{pid}" if company_id \
                  else f"https://{host}/en/job/-/-/{pid}"
            out.append(dict(
                title=p.get("name") or p.get("title") or "",
                company=name,
                location=str(loc),
                url=url,
                description=strip_html(
                    p.get("job_description") or p.get("description") or ""
                ),
                date_posted=str(p.get("t_create") or p.get("t_update") or ""),
                source=f"eightfold:{name}",
            ))
            added += 1
        print(f"  [eightfold:{name}:{keyword}] {len(positions)} raw, +{added} unique")
    return out


def fetch_all(boards) -> list[dict]:
    rows: list[dict] = []
    for spec in boards or []:
        rows += fetch_eightfold(spec)
    print(f"  [eightfold] {len(rows)} postings from {len(boards or [])} boards")
    return rows
