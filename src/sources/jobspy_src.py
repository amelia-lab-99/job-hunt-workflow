"""LinkedIn / Indeed / Glassdoor / Google via the python-jobspy library.

This is the high-volume supplement. Some sites rate-limit; failures for one
query/site are caught so the rest of the run continues.
"""
from __future__ import annotations


def _val(row, key) -> str:
    val = row.get(key)
    if val is None:
        return ""
    try:
        import pandas as pd

        if pd.isna(val):
            return ""
    except Exception:
        pass
    return str(val)


def _salary(row) -> str:
    lo, hi = row.get("min_amount"), row.get("max_amount")
    try:
        import pandas as pd

        lo = None if (lo is None or pd.isna(lo)) else lo
        hi = None if (hi is None or pd.isna(hi)) else hi
    except Exception:
        pass
    if not lo and not hi:
        return ""
    cur = _val(row, "currency") or "USD"
    interval = _val(row, "interval")
    parts = "-".join(str(int(x)) for x in (lo, hi) if x)
    return f"{cur} {parts} {interval}".strip()


def fetch(queries: list[str], jcfg: dict) -> list[dict]:
    try:
        from jobspy import scrape_jobs
    except Exception as e:
        print(f"  [jobspy] library unavailable, skipping ({type(e).__name__}: {e})")
        return []

    rows: list[dict] = []
    for q in queries:
        try:
            df = scrape_jobs(
                site_name=jcfg.get("sites", ["indeed"]),
                search_term=q,
                location=jcfg.get("location", "United States"),
                results_wanted=jcfg.get("results_per_query", 25),
                hours_old=jcfg.get("hours_old", 336),
                country_indeed=jcfg.get("country_indeed", "USA"),
                description_format="markdown",
                verbose=0,
            )
        except Exception as e:
            print(f"  [jobspy] '{q}' failed ({type(e).__name__})")
            continue
        if df is None or len(df) == 0:
            continue
        for _, row in df.iterrows():
            is_remote = row.get("is_remote")
            try:
                import pandas as pd

                is_remote = False if (is_remote is None or pd.isna(is_remote)) else bool(is_remote)
            except Exception:
                is_remote = bool(is_remote) if is_remote is not None else False
            rows.append(
                dict(
                    title=_val(row, "title"),
                    company=_val(row, "company"),
                    location=_val(row, "location"),
                    url=_val(row, "job_url"),
                    description=_val(row, "description"),
                    date_posted=_val(row, "date_posted"),
                    salary=_salary(row),
                    is_remote=is_remote,
                    source="jobspy:" + (_val(row, "site") or "?"),
                )
            )
    print(f"  [jobspy] {len(rows)} postings across {len(queries)} queries")
    return rows
