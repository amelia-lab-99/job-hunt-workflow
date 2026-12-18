"""Rule-based relevance scoring and PhD/title filtering. No AI, no cost."""
from __future__ import annotations

import re
from datetime import datetime, timezone

from dateutil import parser as dtparser

from .models import Job

ROLE_TERMS = ["scientist", "engineer", "biologist", "researcher", "r&d"]
POSTDOC_TERMS = [
    "postdoc", "post-doc", "post doctoral", "postdoctoral", "research fellow",
]
# Non-industry employers (academia + government) — we want industry roles only.
ACADEMIC_MARKERS = [
    # academia (note: bare "institute" intentionally NOT here — research
    # institutes are kept; universities/hospitals still caught below)
    "university", "univ.", "college", "hospital",
    "medical center", "medical", "health system", "school", "cancer center",
    "clinic", "physicians", "mayo", "sinai", "kaiser", "academic",
    "agrilife", "extension", "a&m", "polytechnic",
    # government / national labs
    "national laborator", "usda", "research service", "department of",
    "national institutes", "veterans affairs", " army", " navy", " nih ",
]
US_STATE_ABBR = {
    "al","ak","az","ar","ca","co","ct","de","fl","ga","hi","id","il","in","ia",
    "ks","ky","la","me","md","ma","mi","mn","ms","mo","mt","ne","nv","nh","nj",
    "nm","ny","nc","nd","oh","ok","or","pa","ri","sc","sd","tn","tx","ut","vt",
    "va","wa","wv","wi","wy","dc","pr",
}
US_MARKERS = (
    "united states", "usa", "u.s.a", "u.s.", "u. s.",
    "remote us", "remote - us", "remote, us", "us remote", "us-remote",
    "remote (us", "remote, united states",
)

WRITTEN_NUM = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}
# Contexts where "N years" is about PhD recency, not required experience.
RECENCY_CTX = ("within", "last ", "past ", "recent", "completed", "obtained",
               "graduat", "earned")


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def _is_academic(company: str) -> bool:
    c = " " + _norm(company) + " "
    return any(m in c for m in ACADEMIC_MARKERS)


def _looks_us(loc: str) -> bool:
    """True if the location string clearly reads as United States."""
    if any(m in loc for m in US_MARKERS):
        return True
    # "City, ST" / "City, ST, ..." with a real US state code.
    for m in re.finditer(r",\s*([a-z]{2})(?=\W|$)", loc):
        if m.group(1) in US_STATE_ABBR:
            return True
    return False


def _is_non_us(location: str, cfg: dict) -> bool:
    """True only when the location clearly names a non-US country.

    Blank / ambiguous locations (bare "Remote", empty) are treated as US-OK so
    we never drop a good posting on missing data — /rank is the backstop."""
    loc = _norm(location)
    if not loc:
        return False
    if _looks_us(loc):
        return False
    markers = cfg.get("non_us_markers") or []
    return any(_norm(str(x)) in loc for x in markers)


def _max_experience_years(description: str) -> int:
    """Largest 'N years of experience' the JD requires (0 if none/ambiguous)."""
    text = _norm(description)
    if not text:
        return 0
    found: list[int] = []
    for m in re.finditer(r"experience", text):
        win = text[max(0, m.start() - 50): m.end() + 50]
        if any(c in win for c in RECENCY_CTX):
            continue  # "PhD within the last 5 years" is not an experience ask
        for nm in re.finditer(r"(\d+)\s*\+?\s*(?:-|to|–|—)?\s*(\d+)?\s*years?", win):
            a = int(nm.group(1))
            b = int(nm.group(2)) if nm.group(2) else a
            found.append(max(a, b))
        for word, val in WRITTEN_NUM.items():
            if re.search(rf"\b{word}\b\s*(?:\(\d+\)\s*)?\+?\s*years?", win):
                found.append(val)
    return max(found) if found else 0


def title_excluded(title: str, cfg: dict) -> str | None:
    # Match on WORD BOUNDARIES, not bare substrings, so short terms like "lead"
    # catch "Lead Scientist" but not "Leadership" / "leading". Lookarounds (not
    # \b) so terms with non-word edges like "co-op" / "r&d" / " vp " still work.
    t = _norm(title)
    for term in cfg.get("exclude_title_terms", []):
        term = str(term).strip().lower()
        if term and re.search(rf"(?<!\w){re.escape(term)}(?!\w)", t):
            return term
    return None


def _has_phd(blob: str, cfg: dict) -> bool:
    return any(sig in blob for sig in cfg.get("phd_signals", []))


def _days_old(date_posted: str) -> int | None:
    if not date_posted:
        return None
    try:
        d = dtparser.parse(str(date_posted))
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - d).days
    except Exception:
        return None


def evaluate(job: Job, cfg: dict) -> bool:
    """Score the job in place and return True if it should be kept."""
    pcfg = cfg["profiles"][job.profile]
    w = cfg["scoring"]["weights"]
    caps = cfg["scoring"]["caps"]

    title = _norm(job.title)
    blob = _norm(" ".join([job.title, job.description, job.location]))

    ex = title_excluded(job.title, cfg)
    if ex:
        job.score_reasons = [f"excluded: {ex}"]
        return False

    # Academic sector (universities, hospitals, institutes, national labs).
    if cfg.get("exclude_academic") and _is_academic(job.company):
        job.score_reasons = ["excluded: academic employer"]
        return False

    # Country gate: US-only when configured (blank/ambiguous locations kept).
    if cfg.get("us_only") and _is_non_us(job.location, cfg):
        job.score_reasons = ["excluded: non-US location"]
        return False

    # Postdoc: keep only INDUSTRY postdocs (company is not an academic org).
    if any(pd in title for pd in POSTDOC_TERMS):
        if not cfg.get("allow_industry_postdoc") or _is_academic(job.company):
            job.score_reasons = ["excluded: academic postdoc"]
            return False

    # Too senior: JD demands more years of experience than a fresh PhD has.
    max_years = _max_experience_years(job.description)
    if max_years > cfg.get("max_years_experience", 3):
        job.score_reasons = [f"excluded: needs {max_years}y experience"]
        return False

    score = 0
    jd = 0           # JD-relevance subtotal (excludes location/remote/recency)
    reasons: list[str] = []

    role_hit = any(rt in title for rt in ROLE_TERMS)
    if role_hit:
        score += w["title_query_hit"]
        jd += w["title_query_hit"]
        reasons.append("scientist-role")

    must = [m for m in pcfg["must_have_any"] if m in blob]
    if must:
        pts = min(len(must) * w["must_have"], caps["must_have_max"])
        score += pts
        jd += pts
        shown = ", ".join(must[:4]) + ("…" if len(must) > 4 else "")
        reasons.append(f"core: {shown}")

    nice = [n for n in pcfg["nice_to_have"] if n in blob]
    if nice:
        pts = min(len(nice) * w["nice_to_have"], caps["nice_to_have_max"])
        score += pts
        jd += pts
        reasons.append(f"+{len(nice)} supporting skills")

    loc = _norm(job.location)
    if any(_norm(l) in loc for l in cfg.get("locations", [])):
        score += w["location_match"]
        reasons.append("location match")
    if job.is_remote and cfg.get("remote_ok"):
        score += w["remote_bonus"]
        reasons.append("remote")

    phd = _has_phd(blob, cfg)
    if phd:
        score += w["phd_match"]
        jd += w["phd_match"]
        reasons.append("PhD mentioned")

    days = _days_old(job.date_posted)
    if days is not None and days <= 7:
        score += w["recency_7d"]
        reasons.append(f"{days}d old")

    # Relevance gate: require a DOMAIN-SPECIFIC skill (a must_have_any hit).
    # A generic "Scientist" title alone is not enough — this removes off-target
    # roles like lab-robotics/automation that only share a job title.
    if not must:
        job.score, job.score_reasons = score, reasons + ["no domain skill"]
        return False
    # And it must read as a scientist/PhD role, not an adjacent function.
    if not role_hit and not phd:
        job.score, job.score_reasons = score, reasons + ["not a scientist/PhD role"]
        return False

    # PhD gate: when we have a real description and no PhD signal, drop it
    # unless the title is "Senior" (which implies an advanced degree).
    if cfg.get("phd_required"):
        has_desc = len(job.description or "") > 200
        seniorish = "senior" in title
        if has_desc and not phd and not seniorish:
            job.score, job.score_reasons = score, reasons + ["no PhD signal"]
            return False

    job.score = score
    job.match_score = jd
    job.score_reasons = reasons
    return score >= cfg["scoring"]["min_score"]
