"""Build the daily panel and the meeting table.

Daily panel: one row per day on which the Bank of England published a nominal
curve, with 2-year and 10-year yields, 1-month OIS, and their day-on-day
changes in basis points. A change is the difference from the previous
published day. A change is missing if either day's level is missing.

Meeting table: one row per MPC announcement from 2010, with the verified
announcement date, Bank Rate decision, vote split, change in split, rate
surprise and the decision-day yield changes.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import ANNOUNCEMENTS_CSV, RAW_DIR, SAMPLE_END, SAMPLE_START, VOTES_PUBLISHED_FROM
from .curves import load_gilts, load_ois_1m
from .votes import add_split, read_vote_rows

UNSCHEDULED = [pd.Timestamp("2020-03-11"), pd.Timestamp("2020-03-19")]
COVID = (pd.Timestamp("2020-03-01"), pd.Timestamp("2021-12-31"))
GILT_CRISIS = (pd.Timestamp("2022-09-01"), pd.Timestamp("2022-10-31"))


def load_announcement_dates(path: Path = ANNOUNCEMENTS_CSV) -> pd.DataFrame:
    """Map spreadsheet dates to the announcement dates verified on the Bank's pages."""
    a = pd.read_csv(path, dtype=str)
    if a["published_on"].isna().any():
        missing = a.loc[a["published_on"].isna(), "sheet_date"].tolist()
        raise ValueError(f"Unverified announcement dates: {missing}")
    out = pd.DataFrame(
        {
            "sheet_date": pd.to_datetime(a["sheet_date"], format="%Y-%m-%d"),
            "announcement_date": pd.to_datetime(a["published_on"], format="%d %B %Y"),
            "source_url": a["url"],
        }
    )
    gap = (out["announcement_date"] - out["sheet_date"]).dt.days
    if (gap.abs() > 7).any():
        bad = out.loc[gap.abs() > 7]
        raise ValueError(f"Announcement date far from sheet date:\n{bad}")
    return out


def bp_change(level: pd.Series) -> pd.Series:
    """Day-on-day change in basis points; missing if today or the previous day is missing."""
    return (level - level.shift(1)) * 100.0


def build_daily(raw_dir: Path = RAW_DIR, start: str = SAMPLE_START, end: str = SAMPLE_END) -> pd.DataFrame:
    gilts = load_gilts(raw_dir, start).loc[:end]
    ois = load_ois_1m(raw_dir, start)
    df = gilts.join(ois, how="left")
    df["s2s10s"] = df["y10"] - df["y2"]
    for c in ["y2", "y10", "ois1m", "s2s10s"]:
        df[f"d_{c}"] = bp_change(df[c])
    df.index.name = "date"
    return df


def build_meetings(raw_dir: Path = RAW_DIR, daily: pd.DataFrame | None = None) -> pd.DataFrame:
    votes = add_split(read_vote_rows(raw_dir / "mpcvoting.xlsx"))
    votes["prev_split"] = votes["split"].shift(1)
    votes["d_split"] = votes["split"] - votes["prev_split"]
    dates = load_announcement_dates()
    m = dates.merge(votes, on="sheet_date", how="left", validate="one_to_one")
    if m["decision_pct"].isna().any():
        raise ValueError("Verified announcement date with no matching vote row")
    m["date_corrected"] = m["announcement_date"] != m["sheet_date"]
    m["unscheduled"] = m["announcement_date"].isin(UNSCHEDULED)
    m["votes_same_day"] = m["announcement_date"] >= pd.Timestamp(VOTES_PUBLISHED_FROM)
    if daily is None:
        daily = build_daily(raw_dir)
    cols = ["d_y2", "d_y10", "d_ois1m", "d_s2s10s"]
    m = m.merge(daily[cols], left_on="announcement_date", right_index=True, how="left")
    m["in_curve_data"] = m["announcement_date"].isin(daily.index)
    m = m.rename(columns={"d_ois1m": "surprise"})
    return m.drop(columns=["votes"]).sort_values("announcement_date").reset_index(drop=True)


def in_window(dates: pd.Series | pd.DatetimeIndex, window: tuple[pd.Timestamp, pd.Timestamp]):
    return (dates >= window[0]) & (dates <= window[1])


# Sample variants for test 4. Each removes the stated days (decision days and
# ordinary days alike) from every test.
VARIANTS = {
    "full": "Full sample",
    "ex_unscheduled": "Excluding unscheduled meetings (11 and 19 March 2020)",
    "ex_covid": "Excluding COVID period (March 2020 to December 2021)",
    "ex_gilt_crisis": "Excluding gilt crisis (September to October 2022)",
    "ex_all_three": "Excluding all three",
}


def variant_mask(dates, variant: str) -> np.ndarray:
    """Boolean array: True for days kept in this sample variant."""
    dates = pd.DatetimeIndex(dates)
    unsch = np.asarray(dates.isin(UNSCHEDULED))
    cov = np.asarray(in_window(dates, COVID))
    gilt = np.asarray(in_window(dates, GILT_CRISIS))
    if variant == "full":
        return np.ones(len(dates), dtype=bool)
    if variant == "ex_unscheduled":
        return ~unsch
    if variant == "ex_covid":
        return ~cov
    if variant == "ex_gilt_crisis":
        return ~gilt
    if variant == "ex_all_three":
        return ~(unsch | cov | gilt)
    raise KeyError(variant)
