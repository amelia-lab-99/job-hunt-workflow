"""Normalized job record shared across all sources."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class Job:
    title: str = ""
    company: str = ""
    location: str = ""
    url: str = ""
    description: str = ""
    date_posted: str = ""
    salary: str = ""
    source: str = ""
    profile: str = ""
    is_remote: bool = False
    score: int = 0           # total score, used for ranking
    match_score: int = 0     # JD-relevance only (drives the star rating)
    jid: str = ""            # per-week id, e.g. ABC-01 (prefix from config)
    score_reasons: list = field(default_factory=list)

    @property
    def uid(self) -> str:
        """Stable id used for de-duplication across runs and sources."""
        base = f"{self.company}|{self.title}|{self.location}".lower()
        base = re.sub(r"\s+", " ", base).strip()
        return hashlib.md5(base.encode("utf-8")).hexdigest()[:12]

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["uid"] = self.uid
        return d


def from_raw(raw: dict, profile: str) -> Job:
    """Build a Job from a source's raw dict, tolerating missing keys."""
    return Job(
        title=(raw.get("title") or "").strip(),
        company=(raw.get("company") or "").strip(),
        location=(raw.get("location") or "").strip(),
        url=(raw.get("url") or "").strip(),
        description=(raw.get("description") or "").strip(),
        date_posted=(raw.get("date_posted") or "").strip(),
        salary=(raw.get("salary") or "").strip(),
        source=(raw.get("source") or "").strip(),
        profile=profile,
        is_remote=bool(raw.get("is_remote", False)),
    )
