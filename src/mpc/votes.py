"""Parse the Bank of England MPC voting spreadsheet (sheet "Bank Rate Decisions").

Layout of the sheet, as downloaded on 18 October 2026:
  row 4 (index 3): member names, one per column from column D (index 3)
  rows 12 onwards (index 11+): one row per meeting
    column B (index 1): date
    column C (index 2): Bank Rate decided at that meeting, as a decimal (0.005 = 0.5%)
    columns D onwards: each member's preferred Bank Rate, blank if not voting
    column A (index 0): occasional free-text notes

Only Bank Rate votes are read. The asset purchase sheets are ignored.
For August 2025, when there were two voting rounds, the spreadsheet records
the final round (its own note says so), so no adjustment is needed here.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import openpyxl
import pandas as pd

SHEET = "Bank Rate Decisions"
NAME_ROW = 3
FIRST_MEETING_ROW = 11
DATE_COL = 1
DECISION_COL = 2
FIRST_MEMBER_COL = 3

# Rates are stored as decimals with float noise; compare at 0.01 bp.
RATE_TOL = 1e-6


def _clean_name(v) -> str | None:
    if v is None:
        return None
    s = " ".join(str(v).split())
    if s in ("", "Current members", "Past members"):
        return None
    return s


def read_vote_rows(path: Path, start: str | None = "2009-01-01") -> pd.DataFrame:
    """Return one row per meeting: sheet_date, decision (%), member votes (%), note.

    Rows dated before `start` are skipped. The earliest rows (1997-1998) record
    some votes as words ("Increase") rather than rates; they fall outside the
    sample and are not parsed.
    """
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[SHEET]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    names = {j: _clean_name(v) for j, v in enumerate(rows[NAME_ROW])}
    member_cols = [j for j, n in names.items() if n and j >= FIRST_MEMBER_COL]

    records = []
    for r in rows[FIRST_MEETING_ROW:]:
        if r is None or len(r) <= DECISION_COL:
            continue
        d = r[DATE_COL]
        if not isinstance(d, (dt.datetime, dt.date)):
            continue
        if start is not None and pd.Timestamp(d) < pd.Timestamp(start):
            continue
        decision = r[DECISION_COL]
        if not isinstance(decision, (int, float)):
            raise ValueError(f"Non-numeric Bank Rate decision on {d}: {decision!r}")
        votes = {}
        for j in member_cols:
            v = r[j] if j < len(r) else None
            if v is None or (isinstance(v, str) and v.strip() == ""):
                continue
            if not isinstance(v, (int, float)):
                raise ValueError(f"Non-numeric vote for {names[j]} on {d}: {v!r}")
            votes[names[j]] = float(v) * 100.0
        note = r[0] if isinstance(r[0], str) and r[0].strip() else None
        records.append(
            {
                "sheet_date": pd.Timestamp(d).normalize(),
                "decision_pct": float(decision) * 100.0,
                "votes": votes,
                "n_voters": len(votes),
                "note": note,
            }
        )
    df = pd.DataFrame.from_records(records).sort_values("sheet_date").reset_index(drop=True)
    if df["sheet_date"].duplicated().any():
        dups = df.loc[df["sheet_date"].duplicated(), "sheet_date"].tolist()
        raise ValueError(f"Duplicate meeting dates in vote sheet: {dups}")
    return df


def split_from_votes(votes: dict[str, float], decision_pct: float) -> tuple[int, int, int]:
    """Return (n_above, n_below, split) where split = above minus below."""
    above = sum(1 for v in votes.values() if v > decision_pct + RATE_TOL * 100)
    below = sum(1 for v in votes.values() if v < decision_pct - RATE_TOL * 100)
    return above, below, above - below


def add_split(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    res = [split_from_votes(v, d) for v, d in zip(out["votes"], out["decision_pct"])]
    out["n_above"] = [a for a, _, _ in res]
    out["n_below"] = [b for _, b, _ in res]
    out["split"] = [s for _, _, s in res]
    return out
