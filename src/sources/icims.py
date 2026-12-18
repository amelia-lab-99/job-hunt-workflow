"""iCIMS public RSS/Atom job feed adapter.

Config specs: {name, portal} where portal is the subdomain like
'careers-rocketpharma'. Feed URL:
    https://<portal>.icims.com/jobs/feed
"""
from __future__ import annotations

import xml.etree.ElementTree as ET

from .common import client, strip_html


def _findtext(elem, tag: str) -> str:
    # Match either bare tag or a namespaced one.
    for child in elem.iter():
        t = child.tag
        local = t.rsplit("}", 1)[-1] if "}" in t else t
        if local == tag:
            return (child.text or "").strip()
    return ""


def fetch_portal(spec: dict) -> list[dict]:
    name = spec.get("name") or spec.get("portal") or "iCIMS"
    portal = (spec.get("portal") or "").strip()
    if not portal:
        return []
    url = f"https://{portal}.icims.com/jobs/feed"
    out: list[dict] = []
    try:
        with client() as c:
            r = c.get(url)
            r.raise_for_status()
            raw = r.content
        # iCIMS feeds sometimes come with a BOM or a few junk bytes before the
        # XML prolog, which makes ET.fromstring raise ParseError. Trim to the
        # first real XML tag before parsing.
        txt = raw.decode("utf-8", "replace").lstrip("\ufeff \t\r\n")
        for marker in ("<?xml", "<rss", "<feed"):
            i = txt.find(marker)
            if i != -1:
                txt = txt[i:]
                break
        try:
            root = ET.fromstring(txt)
        except ET.ParseError:
            # Not valid XML (likely an HTML page). iCIMS has no clean public
            # JSON without a partner key, so skip rather than scrape HTML.
            print(f"  [icims:{portal}] skipped (feed not XML — needs HTML scrape)")
            return []
        # RSS items live at .//item; Atom uses .//entry.
        items = [e for e in root.iter() if e.tag.rsplit("}", 1)[-1] in ("item", "entry")]
        for it in items:
            title = _findtext(it, "title")
            link = _findtext(it, "link")
            if not link:
                # Atom links are attributes, not text.
                for child in it.iter():
                    if child.tag.rsplit("}", 1)[-1] == "link" and child.attrib.get("href"):
                        link = child.attrib["href"]
                        break
            desc_raw = _findtext(it, "description") or _findtext(it, "summary")
            desc = strip_html(desc_raw)
            pub = _findtext(it, "pubDate") or _findtext(it, "updated") or _findtext(it, "published")
            # iCIMS often prefixes the description with a location line; grab it.
            loc = ""
            for line in desc.splitlines():
                line = line.strip()
                if line.lower().startswith("location") or "," in line and len(line) < 120:
                    loc = line.split(":", 1)[-1].strip() if line.lower().startswith("location") else line
                    break
            out.append(dict(
                title=title,
                company=name,
                location=loc,
                url=link,
                description=desc,
                date_posted=pub,
                source=f"icims:{portal}",
            ))
    except Exception as e:
        print(f"  [icims:{portal}] skipped ({type(e).__name__})")
    return out


def fetch_all(portals) -> list[dict]:
    rows: list[dict] = []
    for spec in portals or []:
        rows += fetch_portal(spec)
    print(f"  [icims] {len(rows)} postings from {len(portals or [])} portals")
    return rows
