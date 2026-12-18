"""Shared helpers for source adapters."""
from __future__ import annotations

import html
import re
from datetime import datetime, timezone

import httpx

HEADERS = {"User-Agent": "Mozilla/5.0 (JobHuntWizard; +personal use)"}


def client() -> httpx.Client:
    return httpx.Client(timeout=25, headers=HEADERS, follow_redirects=True)


def strip_html(s: str) -> str:
    if not s:
        return ""
    s = re.sub(r"(?i)<br\s*/?>", "\n", s)
    s = re.sub(r"(?i)</p>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"[ \t]+", " ", s).strip()


def epoch_ms_to_iso(ms) -> str:
    try:
        return datetime.fromtimestamp(int(ms) / 1000, tz=timezone.utc).isoformat()
    except Exception:
        return ""


# Clean display names for a few multi-word ATS tokens, as examples.
# Add your own companies' tokens here if you want prettier names on the board;
# anything not listed just gets title-cased automatically (see the return below).
_DISPLAY = {
    "ginkgobioworks": "Ginkgo Bioworks",
    "recursionpharmaceuticals": "Recursion",
    "beamtherapeutics": "Beam Therapeutics",
    "twistbioscience": "Twist Bioscience",
    "sanabiotech": "Sana Biotechnology",
}


def pretty_company(token: str) -> str:
    return _DISPLAY.get(token, token.replace("-", " ").replace("_", " ").title())
