"""Reproduce every number, table and chart from the downloaded Bank of England files."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mpc import SNAPSHOT_DATE  # noqa: E402
from mpc.analysis import run_all  # noqa: E402
from mpc.dataset import build_daily, build_meetings  # noqa: E402
from mpc.extra import write_extra  # noqa: E402
from mpc.report import write_all  # noqa: E402


def main() -> None:
    daily = build_daily()
    meetings = build_meetings(daily=daily)
    results = run_all(daily, meetings)
    meta = {
        "snapshot": SNAPSHOT_DATE,
        "daily_start": f"{daily.index.min():%Y-%m-%d}",
        "daily_end": f"{daily.index.max():%Y-%m-%d}",
        "n_days": int(len(daily)),
        "first_meeting": f"{meetings['announcement_date'].min():%Y-%m-%d}",
        "last_meeting": f"{meetings['announcement_date'].max():%Y-%m-%d}",
        "n_meetings": int(len(meetings)),
        "n_dates_corrected": int(meetings["date_corrected"].sum()),
    }
    write_all(results, meetings, daily, meta)
    write_extra(daily, meetings)
    print("wrote outputs/results.md, outputs/results.json, outputs/extra_checks.md, three charts, data/processed/*.csv")


if __name__ == "__main__":
    main()
