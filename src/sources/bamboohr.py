"""BambooHR careers listings.

List:
    GET https://<sub>.bamboohr.com/careers/list
Detail (HTML; used only for description):
    GET https://<sub>.bamboohr.com/careers/<id>/detail
Apply URL:
    https://<sub>.bamboohr.com/careers/<id>
"""
from __future__ import annotations

import re

from .common import client, strip_html, pretty_company


def _location(loc) -> str:
    if not isinstance(loc, dict):
        return ""
    parts = [loc.get("city"), loc.get("state"),
             loc.get("country") or loc.get("addressCountry")]
    return ", ".join(p for p in parts if p)


def _description(c, sub: str, jid: str) -> str:
    url = f"https://{sub}.bamboohr.com/careers/{jid}/detail"
    try:
        r = c.get(url)
        r.raise_for_status()
        html_text = r.text or ""
        m = re.search(
            r'<div[^>]*id=["\']jobDescriptionText["\'][^>]*>(.*?)</div>',
            html_text, re.DOTALL | re.IGNORECASE,
        )
        if m:
            return strip_html(m.group(1))
        # Fall back: any element with a jobDescription-like class.
        m = re.search(
            r'<div[^>]*class=["\'][^"\']*[Jj]ob[Dd]escription[^"\']*["\'][^>]*>(.*?)</div>',
            html_text, re.DOTALL,
        )
        return strip_html(m.group(1)) if m else ""
    except Exception:
        return ""


def fetch_subdomain(sub: str) -> list[dict]:
    out: list[dict] = []
    try:
        with client() as c:
            r = c.get(f"https://{sub}.bamboohr.com/careers/list")
            r.raise_for_status()
            data = r.json() or {}
            for j in data.get("result", []) or []:
                if str(j.get("jobOpeningStatus", "")).lower() not in ("open", ""):
                    continue
                jid = str(j.get("id") or "")
                if not jid:
                    continue
                out.append(dict(
                    title=j.get("jobOpeningName", ""),
                    company=pretty_company(sub),
                    location=_location(j.get("location")),
                    url=f"https://{sub}.bamboohr.com/careers/{jid}",
                    description=_description(c, sub, jid),
                    date_posted=str(j.get("datePosted") or j.get("openedDate") or ""),
                    source=f"bamboohr:{sub}",
                ))
    except Exception as e:
        print(f"  [bamboohr:{sub}] skipped ({type(e).__name__})")
    return out


def fetch_all(subdomains) -> list[dict]:
    rows: list[dict] = []
    for sub in subdomains or []:
        rows += fetch_subdomain(sub)
    print(f"  [bamboohr] {len(rows)} postings from {len(subdomains or [])} subdomains")
    return rows
