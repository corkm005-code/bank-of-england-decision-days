"""Parse Bank of England yield curve workbooks (nominal gilt and OIS).

Every curve sheet has the same shape: a header row whose first cell is
"years:" giving each column's maturity in years, then one row per day with a
date in column A. Some later files carry a junk row ("#VALUE!" or "Refresh")
between header and data; any row whose first cell is not a date is skipped.
Empty cells and empty strings are read as missing.

Series used (all in percent):
  gilt 2y and 10y: sheet "4. spot curve" of the nominal files, columns at 2.0 and 10.0 years
  OIS 1-month:     2009-2015 file, sheet "2. spot curve", first column (1/12 year)
                   2016 onwards and the current-month file, sheet "3. spot, short end", first column
"""

from __future__ import annotations

import datetime as dt
import io
import re
import zipfile
from pathlib import Path

import openpyxl
import pandas as pd

MATURITY_TOL = 1e-4


def _is_date(v) -> bool:
    return isinstance(v, (dt.datetime, dt.date))


def _num(v):
    if v is None:
        return None
    if isinstance(v, str):
        return None  # "", "#VALUE!" and similar are treated as missing
    return float(v)


def read_curve_sheet(wb: openpyxl.Workbook, sheet: str, maturities_years: dict[str, float]) -> pd.DataFrame:
    """Return a date-indexed frame with one column per requested maturity."""
    ws = wb[sheet]
    rows = ws.iter_rows(values_only=True)
    header = None
    for r in rows:
        if r and isinstance(r[0], str) and r[0].strip().lower().startswith("years"):
            header = r
            break
    if header is None:
        raise ValueError(f"No 'years:' header row in sheet {sheet!r}")
    cols = {}
    for name, target in maturities_years.items():
        hits = [j for j, v in enumerate(header) if isinstance(v, (int, float)) and abs(v - target) < MATURITY_TOL]
        if len(hits) != 1:
            raise ValueError(f"Maturity {target}y found {len(hits)} times in sheet {sheet!r}")
        cols[name] = hits[0]
    recs = []
    for r in rows:
        if not r or not _is_date(r[0]):
            continue
        rec = {"date": pd.Timestamp(r[0]).normalize()}
        for name, j in cols.items():
            rec[name] = _num(r[j]) if j < len(r) else None
        recs.append(rec)
    df = pd.DataFrame.from_records(recs).set_index("date").sort_index()
    return df.astype(float)


def _open_member(zf: zipfile.ZipFile, name: str) -> openpyxl.Workbook:
    return openpyxl.load_workbook(io.BytesIO(zf.read(name)), read_only=True, data_only=True)


def _members(zf: zipfile.ZipFile, pattern: str) -> list[str]:
    return sorted(n for n in zf.namelist() if re.search(pattern, n))


def _concat_append(parts: list[pd.DataFrame]) -> pd.DataFrame:
    """Concatenate in order; a later part only contributes dates after the last date already held."""
    out = parts[0]
    for p in parts[1:]:
        out = pd.concat([out, p.loc[p.index > out.index.max()]])
    return out


def _drop_empty_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Rows where every series is missing are non-trading placeholders (e.g. 1 January)."""
    return df.loc[df.notna().any(axis=1)]


def load_gilts(raw_dir: Path, start: str) -> pd.DataFrame:
    """2-year and 10-year nominal spot yields, percent."""
    mats = {"y2": 2.0, "y10": 10.0}
    parts = []
    with zipfile.ZipFile(raw_dir / "glcnominalddata.zip") as zf:
        for name in _members(zf, r"GLC Nominal daily data_(2005 to 2015|2016 to 2024|2025 to present)\.xlsx$"):
            wb = _open_member(zf, name)
            parts.append(read_curve_sheet(wb, "4. spot curve", mats))
            wb.close()
    with zipfile.ZipFile(raw_dir / "latest-yield-curve-data.zip") as zf:
        wb = _open_member(zf, "GLC Nominal daily data current month.xlsx")
        parts.append(read_curve_sheet(wb, "4. spot curve", mats))
        wb.close()
    df = _drop_empty_rows(_concat_append(parts))
    return df.loc[df.index >= start]


def load_ois_1m(raw_dir: Path, start: str) -> pd.DataFrame:
    """1-month OIS spot rate, percent."""
    mats = {"ois1m": 1.0 / 12.0}
    parts = []
    with zipfile.ZipFile(raw_dir / "oisddata.zip") as zf:
        for name in _members(zf, r"OIS daily data_.*\.xlsx$"):
            wb = _open_member(zf, name)
            sheet = "2. spot curve" if "2009 to 2015" in name else "3. spot, short end"
            parts.append(read_curve_sheet(wb, sheet, mats))
            wb.close()
    with zipfile.ZipFile(raw_dir / "latest-yield-curve-data.zip") as zf:
        wb = _open_member(zf, "OIS daily data current month.xlsx")
        parts.append(read_curve_sheet(wb, "3. spot, short end", mats))
        wb.close()
    df = _drop_empty_rows(_concat_append(parts))
    return df.loc[df.index >= start]
