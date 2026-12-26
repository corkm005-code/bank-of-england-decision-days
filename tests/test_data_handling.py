"""Tests on data handling: announcement dates, vote parsing, missing values."""

from __future__ import annotations

import io

import numpy as np
import openpyxl
import pandas as pd
import pytest

from mpc import RAW_DIR, SAMPLE_END
from mpc.curves import _concat_append, read_curve_sheet
from mpc.dataset import bp_change, build_daily, build_meetings, load_announcement_dates, variant_mask
from mpc.votes import add_split, read_vote_rows, split_from_votes


@pytest.fixture(scope="module")
def daily():
    return build_daily()


@pytest.fixture(scope="module")
def meetings(daily):
    return build_meetings(daily=daily)


@pytest.fixture(scope="module")
def votes():
    return add_split(read_vote_rows(RAW_DIR / "mpcvoting.xlsx"))


# ------------------------------------------------------------ announcement dates

CORRECTED = {
    # spreadsheet date -> announcement date on the Bank's own page
    "2013-10-09": "2013-10-10",
    "2014-04-09": "2014-04-10",
    "2014-10-08": "2014-10-09",
    "2015-05-08": "2015-05-11",
    "2015-06-03": "2015-06-04",
    "2015-07-08": "2015-07-09",
}


def test_corrected_dates_use_announcement_date():
    a = load_announcement_dates().set_index("sheet_date")["announcement_date"]
    for sheet, ann in CORRECTED.items():
        assert a.loc[pd.Timestamp(sheet)] == pd.Timestamp(ann)


def test_only_listed_dates_were_corrected():
    a = load_announcement_dates()
    changed = a.loc[a["announcement_date"] != a["sheet_date"], "sheet_date"].dt.strftime("%Y-%m-%d")
    assert set(changed) == set(CORRECTED)


def test_every_meeting_verified_and_unique(meetings):
    assert meetings["source_url"].str.startswith("https://www.bankofengland.co.uk/").all()
    assert meetings["announcement_date"].is_unique
    assert meetings["announcement_date"].is_monotonic_increasing


def test_announcement_dates_are_weekdays_in_curve_data(meetings, daily):
    assert (meetings["announcement_date"].dt.dayofweek < 5).all()
    assert meetings["announcement_date"].isin(daily.index).all()


def test_unscheduled_meetings_flagged(meetings):
    flagged = meetings.loc[meetings["unscheduled"], "announcement_date"].dt.strftime("%Y-%m-%d").tolist()
    assert flagged == ["2020-03-11", "2020-03-19"]


def test_same_day_vote_flag_starts_6_august_2015(meetings):
    first = meetings.loc[meetings["votes_same_day"], "announcement_date"].min()
    assert first == pd.Timestamp("2015-08-06")
    last_pre = meetings.loc[~meetings["votes_same_day"], "announcement_date"].max()
    assert last_pre == pd.Timestamp("2015-07-09")


# ------------------------------------------------------------ vote parsing

def _row(votes, d):
    return votes.loc[votes["sheet_date"] == pd.Timestamp(d)].iloc[0]


def test_split_counts_above_minus_below():
    v = {"a": 0.75, "b": 0.5, "c": 0.5, "d": 0.25, "e": 0.75}
    assert split_from_votes(v, 0.5) == (2, 1, 1)


def test_split_tolerates_float_noise():
    # 0.0075 * 100 in floating point is 0.7500000000000001
    v = {"a": 0.0075 * 100, "b": 0.0075 * 100}
    assert split_from_votes(v, 0.75) == (0, 0, 0)


def test_august_2015_split(votes):
    r = _row(votes, "2015-08-06")
    assert r["decision_pct"] == pytest.approx(0.5)
    assert (r["n_above"], r["n_below"], r["split"]) == (1, 0, 1)


def test_september_2022_three_way_split(votes):
    r = _row(votes, "2022-09-22")
    assert r["decision_pct"] == pytest.approx(2.25)
    assert (r["n_above"], r["n_below"], r["split"]) == (3, 1, 2)


def test_august_2025_uses_final_round(votes):
    r = _row(votes, "2025-08-07")
    assert r["decision_pct"] == pytest.approx(4.0)
    assert r["votes"]["Alan Taylor"] == pytest.approx(4.0)
    assert r["n_below"] == 0


def test_change_in_split_uses_previous_meeting(meetings):
    m = meetings.set_index("announcement_date")
    assert m.loc["2015-08-06", "d_split"] == 1  # July 2015 was unanimous
    assert (m["d_split"] == m["split"] - m["prev_split"]).all()


def test_eight_member_meetings_parse(votes):
    r = _row(votes, "2017-05-11")
    assert r["n_voters"] == 8


def test_all_sample_meetings_have_seven_to_nine_voters(meetings):
    assert meetings["n_voters"].between(7, 9).all()


def test_non_numeric_vote_raises(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bank Rate Decisions"
    for _ in range(3):
        ws.append([None])
    ws.append([None, None, None, "Member A", "Member B"])
    for _ in range(7):
        ws.append([None])
    ws.append([None, pd.Timestamp("2015-01-08").to_pydatetime(), 0.005, 0.005, "Increase"])
    p = tmp_path / "votes.xlsx"
    wb.save(p)
    with pytest.raises(ValueError, match="Non-numeric vote"):
        read_vote_rows(p, start=None)


def test_blank_vote_is_non_voter(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bank Rate Decisions"
    for _ in range(3):
        ws.append([None])
    ws.append([None, None, None, "Member A", "Member B", "Member C"])
    for _ in range(7):
        ws.append([None])
    ws.append([None, pd.Timestamp("2016-01-14").to_pydatetime(), 0.005, 0.0075, "", None])
    p = tmp_path / "votes.xlsx"
    wb.save(p)
    df = read_vote_rows(p, start=None)
    assert df.loc[0, "n_voters"] == 1
    assert df.loc[0, "votes"] == {"Member A": pytest.approx(0.75)}


# ------------------------------------------------------------ missing values

def _curve_wb(rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "4. spot curve"
    ws.append([None, "UK nominal spot curve"])
    ws.append(["Maturity"])
    ws.append(["years:", 0.5, 1.0, 2.0])
    for r in rows:
        ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return openpyxl.load_workbook(buf, read_only=True, data_only=True)


def test_junk_rows_skipped_and_blanks_missing():
    d = lambda s: pd.Timestamp(s).to_pydatetime()
    wb = _curve_wb([
        ["#VALUE!", None, None, None],
        ["Refresh", "Refresh", "Refresh", "Refresh"],
        [d("2026-10-01"), 4.0, 4.1, 4.2],
        [d("2026-10-02"), 4.0, 4.1, ""],
        [d("2026-10-05"), 4.0, 4.1, None],
    ])
    df = read_curve_sheet(wb, "4. spot curve", {"y2": 2.0})
    assert list(df.index.strftime("%Y-%m-%d")) == ["2026-10-01", "2026-10-02", "2026-10-05"]
    assert df["y2"].iloc[0] == pytest.approx(4.2)
    assert df["y2"].iloc[1:].isna().all()


def test_missing_maturity_column_raises():
    wb = _curve_wb([[pd.Timestamp("2026-10-01").to_pydatetime(), 4.0, 4.1, 4.2]])
    with pytest.raises(ValueError, match="Maturity 10.0y"):
        read_curve_sheet(wb, "4. spot curve", {"y10": 10.0})


def test_append_only_adds_later_dates():
    idx = lambda *s: pd.DatetimeIndex(s)
    a = pd.DataFrame({"y2": [1.0, 2.0]}, index=idx("2026-09-30", "2026-10-01"))
    b = pd.DataFrame({"y2": [9.0, 3.0]}, index=idx("2026-10-01", "2026-10-02"))
    out = _concat_append([a, b])
    assert out["y2"].tolist() == [1.0, 2.0, 3.0]


def test_no_missing_levels_and_one_missing_change(daily):
    assert daily[["y2", "y10", "ois1m"]].notna().all().all()
    assert daily["d_y2"].isna().sum() == 1  # the first day has no previous day
    assert daily.index.is_unique and daily.index.is_monotonic_increasing


def test_change_is_missing_when_a_level_is_missing():
    s = pd.Series([1.0, np.nan, 1.2, 1.3], index=pd.date_range("2026-01-05", periods=4, freq="B"))
    d = bp_change(s)
    assert d.isna().tolist() == [True, True, True, False]
    assert d.iloc[3] == pytest.approx(10.0)


def test_sample_stops_at_fixed_end_date(daily):
    assert daily.index.max() == pd.Timestamp(SAMPLE_END)


def test_daily_dates_are_weekdays(daily):
    assert (daily.index.dayofweek < 5).all()


def test_variant_masks():
    dates = pd.DatetimeIndex(["2019-12-19", "2020-03-11", "2020-03-26", "2022-09-22", "2023-02-02"])
    assert variant_mask(dates, "full").tolist() == [True] * 5
    assert variant_mask(dates, "ex_unscheduled").tolist() == [True, False, True, True, True]
    assert variant_mask(dates, "ex_covid").tolist() == [True, False, False, True, True]
    assert variant_mask(dates, "ex_gilt_crisis").tolist() == [True, True, True, False, True]
    assert variant_mask(dates, "ex_all_three").tolist() == [True, False, False, False, True]
