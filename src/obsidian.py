"""Write matched jobs into an Obsidian vault as notes + a dashboard."""
from __future__ import annotations

import pathlib
import re

from .models import Job

INVALID = re.compile(r'[<>:"/\\|?*\n\r]+')
def existing_uids(vault: pathlib.Path) -> set[str]:
    """uids that already have a note anywhere under Jobs/.

    Note filenames end in `[<uid>].md`, so one glob is enough. Used to keep a
    re-run (notably `--fresh`) from writing a second note for a job the user
    has already triaged, which would reset its status to `new`.
    """
    out: set[str] = set()
    for p in (vault / "Jobs").rglob("*.md"):
        m = re.search(r"\[([0-9a-f]{6,})\]$", p.stem)
        if m:
            out.add(m.group(1))
    return out


def profile_prefixes(profiles):
    """Per-profile id prefix, e.g. {"biotech": "BIO"}.

    Uses each profile's optional `id_prefix` from config.yaml; otherwise the
    first 3 alphanumerics of the profile name, uppercased. Collisions get a
    numeric suffix so two profiles never share a prefix.
    """
    out, used = {}, set()
    for name, body in (profiles or {}).items():
        pref = ((body or {}).get("id_prefix") or "").strip().upper()
        if not pref:
            pref = "".join(c for c in str(name) if c.isalnum())[:3].upper() or "JOB"
        base, n = pref, 2
        while pref in used:
            pref, n = f"{base}{n}", n + 1
        used.add(pref)
        out[name] = pref
    return out
DUTY_HEADER = re.compile(
    r"(?i)(responsibilit|what you'?ll do|what you will do|in this role|"
    r"the role|your role|key duties|day[- ]to[- ]day|you will|what you'?ll be doing)"
)
BULLET = re.compile(r"^\s*([\*\-•·–‣]|\d+[.)])\s+\S")


def _safe(name: str, limit: int = 80) -> str:
    name = INVALID.sub(" ", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name[:limit].strip()


def stars(match_score: int) -> str:
    """3-tier JD-match rating."""
    if match_score >= 20:
        return "★★★"
    if match_score >= 12:
        return "★★☆"
    return "★☆☆"


def _clean_bullet(s: str) -> str:
    s = re.sub(r"^\s*([\*\-•·–‣]|\d+[.)])\s+", "", s)   # leading marker
    s = re.sub(r"[*_`#>]+", "", s)                        # md emphasis
    return re.sub(r"\s+", " ", s).strip()


# Leading action verbs to drop so a bullet starts on the actual science.
_LEAD_VERBS = {
    "design", "develop", "execute", "lead", "serve", "collaborate", "contribute",
    "provide", "support", "perform", "conduct", "work", "working", "responsible",
    "assist", "participate", "drive", "implement", "utilize", "apply", "help",
    "demonstrate", "maintain", "build", "create", "identify", "manage", "oversee",
    "coordinate", "advance", "generate", "characterize", "analyze", "investigate",
    "evaluate", "leverage", "define", "ensure", "establish", "plan", "qualify",
    "run", "validate", "curate", "review", "assemble", "construct", "screen",
    "engineer", "optimize", "produce", "prepare", "author", "present", "deliver",
    "communicate", "be", "make", "makes", "exercise", "exercises", "turn", "use",
    "lead", "spearhead", "own", "enable",
}
_LEAD_SKIP = {
    "and", "or", "to", "the", "a", "an", "of", "&", "as", "with", "in", "for",
    "independently", "proactively", "closely", "effectively", "actively",
    "innovative", "new", "various", "relevant", "complex", "cross-functional",
    "scalable", "robust",
}
# Bullets dominated by these are admin/soft-skill filler, not science.
_FLUFF = (
    "proposal", "communicat", "documentation", "literature", "stay informed",
    "work ethic", "data integrity", "attention to detail", "mentor",
    "presentation", "stakeholder", "high standards", "best quality",
    "scientific quality", "subject matter expert", "subject-matter expert",
    "knowledge gap", "travel to customer", "develop strategy",
    "financial", "productivity goals", "experimental records", "white paper",
    "application note", "content that sells", "resume that includes",
    "displaced employee", "blood sample", "occupational health",
)


def _strip_lead(text: str) -> str:
    tokens = text.split()
    i = 0
    while i < len(tokens):
        w = tokens[i].strip(",.:;&()").lower()
        if w in _LEAD_VERBS or w in _LEAD_SKIP or w == "":
            i += 1
        else:
            break
    rest = " ".join(tokens[i:]).strip(" ,;:.-")
    return rest if len(rest) >= 12 else text


def _shorten(text: str, limit: int = 72) -> str:
    text = text.split(";")[0]
    for cut in (" to ensure", " in order to", " that will", " so that",
                " including", " — ", " – ", ", and "):
        i = text.find(cut)
        if i > 22:
            text = text[:i]
    text = text.strip(" ,;:.-")
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:.-") + "…"
    return text


def summarize_duties(description: str, max_bullets: int = 3) -> list[str]:
    """Pull a few short, science-focused 'what you'd do' phrases (no AI)."""
    if not description:
        return []
    lines = description.splitlines()
    start = 0
    for i, l in enumerate(lines):
        if len(l) < 90 and DUTY_HEADER.search(l):
            start = i + 1
            break

    def collect(seq, cap=10):
        out = []
        for l in seq:
            if BULLET.match(l):
                b = _clean_bullet(l)
                if len(b) > 10:
                    out.append(b)
            if len(out) >= cap:
                break
        return out

    raw = collect(lines[start:]) if start else []
    if not raw:                           # no header section → scan whole doc
        raw = collect(lines)
    if not raw:                           # no bullets at all → first sentences
        text = re.sub(r"\s+", " ", " ".join(lines)).strip()
        raw = [p for p in re.split(r"(?<=[.!?])\s+", text)[:3] if len(p) > 10]

    skip_heads = {"collaboration", "communication", "teamwork", "leadership",
                  "mentorship", "documentation", "other duties", "qualifications"}
    out: list[str] = []
    for b in raw:
        if any(f in b.lower() for f in _FLUFF):
            continue
        # Drop a short "Mini-Header: real content" prefix and show the content.
        if ":" in b:
            head, _, tail = b.partition(":")
            if len(head) <= 32 and len(tail.strip()) >= 12:
                if head.strip().lower() in skip_heads:
                    continue
                b = tail.strip()
        s = _shorten(_strip_lead(b)).replace("|", "/")
        if len(s) >= 12:
            out.append(s[0].upper() + s[1:])
        if len(out) >= max_bullets:
            break
    return out


def ensure_vault(vault: pathlib.Path) -> None:
    for sub in ("Jobs", "Templates", "Dashboards", "Research"):
        (vault / sub).mkdir(parents=True, exist_ok=True)


def _yaml_list(items) -> str:
    return "[" + ", ".join(items) + "]"


def job_filename(job: Job) -> str:
    prefix = f"{job.jid} " if job.jid else ""
    return f"{prefix}{_safe(job.company)} - {_safe(job.title)} [{job.uid}].md"


def write_job_note(vault: pathlib.Path, job: Job, subfolder: str = "") -> str:
    fname = job_filename(job)
    folder = vault / "Jobs" / subfolder if subfolder else vault / "Jobs"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / fname
    desc = job.description or ""
    if len(desc) > 4000:
        desc = desc[:4000] + "\n\n…(truncated — see original posting)…"

    fm = [
        "---",
        "status: new",          # ← kept first so it's at the top of Obsidian's
        f"jid: {job.jid}",      #   Properties panel and easy to change
        f'company: "{job.company}"',
        f'title: "{job.title}"',
        f'location: "{job.location}"',
        f"profile: {job.profile}",
        f"score: {job.score}",
        f"match_score: {job.match_score}",
        f'source: "{job.source}"',
        f'url: "{job.url}"',
        f'date_posted: "{job.date_posted}"',
        f"remote: {str(job.is_remote).lower()}",
        f"tags: {_yaml_list(['job', job.profile])}",
        "---",
    ]
    body = [
        f"# {job.title}",
        f"**{job.company}** · {job.location or 'location n/a'} · score **{job.score}**",
        "",
        f"🔗 [Open / Apply]({job.url})" if job.url else "",
        "",
        f"**Why it matched:** {', '.join(job.score_reasons)}",
        f"**Salary:** {job.salary}" if job.salary else "",
        "",
        "**Status:** `new` · `interested` · `applied` · `interview` · `offer` · "
        "`rejected` · `skip` — change the **status** property at the top of this note.",
        "",
        "## Tailor materials",
        "- [ ] Generate tailored resume + cover letter "
        "(run the `jobhunt-tailor` skill in Claude Code on this note)",
        "- [ ] Review & export",
        "- [ ] Submitted",
        "",
        "## Job description",
        desc,
    ]
    text = "\n".join(fm) + "\n\n" + "\n".join(l for l in body if l is not None)
    path.write_text(text, encoding="utf-8")
    return fname


# The weekly boards (with a Status column), the home index, and the master
# tracker are all generated FROM the job notes in src/tracker.py — so they
# refresh together via `python -m src.tracker` without re-fetching anything.
