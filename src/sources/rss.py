"""Generic RSS/Atom job feeds (optional). Configure feeds in config.yaml."""
from __future__ import annotations

from .common import strip_html


def fetch(feeds: list[dict]) -> list[dict]:
    if not feeds:
        return []
    try:
        import feedparser
    except Exception as e:
        print(f"  [rss] feedparser unavailable ({type(e).__name__})")
        return []

    rows: list[dict] = []
    for feed in feeds:
        name = feed.get("name", "rss")
        url = feed.get("url", "")
        if not url:
            continue
        try:
            parsed = feedparser.parse(url)
        except Exception as e:
            print(f"  [rss:{name}] failed ({type(e).__name__})")
            continue
        for e in parsed.entries:
            rows.append(
                dict(
                    title=getattr(e, "title", ""),
                    company=feed.get("company", name),
                    location=getattr(e, "location", "") or "",
                    url=getattr(e, "link", ""),
                    description=strip_html(getattr(e, "summary", "")),
                    date_posted=getattr(e, "published", "") or getattr(e, "updated", ""),
                    source=f"rss:{name}",
                )
            )
    print(f"  [rss] {len(rows)} postings from {len(feeds)} feeds")
    return rows
