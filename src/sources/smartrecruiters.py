"""SmartRecruiters public postings API.

List endpoint:
    GET https://api.smartrecruiters.com/v1/companies/<id>/postings?limit=100&offset=0
Detail endpoint (for description):
    GET https://api.smartrecruiters.com/v1/companies/<id>/postings/<posting_id>
"""
from __future__ import annotations

from .common import client, strip_html


def _list(c, company_id: str) -> list[dict]:
    postings: list[dict] = []
    offset = 0
    limit = 100
    while True:
        url = (f"https://api.smartrecruiters.com/v1/companies/{company_id}"
               f"/postings?limit={limit}&offset={offset}")
        r = c.get(url)
        r.raise_for_status()
        data = r.json() or {}
        batch = data.get("content", []) or []
        postings.extend(batch)
        total = int(data.get("totalFound") or 0)
        offset += limit
        if not batch or offset >= total:
            break
    return postings


def _detail_description(c, company_id: str, posting_id: str) -> str:
    url = f"https://api.smartrecruiters.com/v1/companies/{company_id}/postings/{posting_id}"
    r = c.get(url)
    r.raise_for_status()
    d = r.json() or {}
    ad = ((d.get("jobAd") or {}).get("sections") or {})
    text = ((ad.get("jobDescription") or {}).get("text") or "")
    if not text:
        # Fall back to concatenation of any available section text.
        parts = []
        for sec in ad.values():
            if isinstance(sec, dict) and sec.get("text"):
                parts.append(sec["text"])
        text = "\n\n".join(parts)
    return strip_html(text)


def _location(loc: dict) -> str:
    if not isinstance(loc, dict):
        return ""
    parts = [loc.get("city"), loc.get("region"), loc.get("country")]
    s = ", ".join(p for p in parts if p)
    if loc.get("remote"):
        s = (s + " (Remote)").strip() if s else "Remote"
    return s


def fetch_company(company_id: str) -> list[dict]:
    out: list[dict] = []
    try:
        with client() as c:
            postings = _list(c, company_id)
            for p in postings:
                pid = str(p.get("id") or "")
                if not pid:
                    continue
                try:
                    desc = _detail_description(c, company_id, pid)
                except Exception:
                    desc = ""
                ref = p.get("ref") or ""
                apply_url = ref or f"https://jobs.smartrecruiters.com/{company_id}/{pid}"
                company_name = ((p.get("company") or {}).get("name")) or company_id
                out.append(dict(
                    title=p.get("name", ""),
                    company=company_name,
                    location=_location(p.get("location") or {}),
                    url=apply_url,
                    description=desc,
                    date_posted=p.get("releasedDate", "") or "",
                    source=f"smartrecruiters:{company_id}",
                ))
    except Exception as e:
        print(f"  [smartrecruiters:{company_id}] skipped ({type(e).__name__})")
    return out


def fetch_all(companies) -> list[dict]:
    rows: list[dict] = []
    for company_id in companies or []:
        rows += fetch_company(company_id)
    print(f"  [smartrecruiters] {len(rows)} postings from {len(companies or [])} companies")
    return rows
