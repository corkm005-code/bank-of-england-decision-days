"""Download the Bank of England files, and optionally re-verify announcement dates.

The files are not committed. `make fetch` downloads them into data/raw/ and
compares them with the checksums of the original 18 October 2026 download in
data/SHA256SUMS. `make verify-dates` repeats the announcement-date check.

Announcement-date verification: for every meeting in the vote spreadsheet from
2010, fetch the Bank of England's own announcement page for that meeting and
read its "Published on" date. Before August 2015 the announcement is the news
release (news/<year>/<month>/mpc-<month>-<year>). From August 2015 it is the
Monetary Policy Summary page. The result is saved as
data/announcement_pages.csv.
"""

from __future__ import annotations

import csv
import hashlib
import html
import re
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

from . import ANNOUNCEMENTS_CSV, CHECKSUMS, RAW_DIR, SAMPLE_END, SAMPLE_START
from .votes import read_vote_rows

BOE = "https://www.bankofengland.co.uk"
DOWNLOADS = {
    "glcnominalddata.zip": f"{BOE}/-/media/boe/files/statistics/yield-curves/glcnominalddata.zip",
    "oisddata.zip": f"{BOE}/-/media/boe/files/statistics/yield-curves/oisddata.zip",
    "latest-yield-curve-data.zip": f"{BOE}/-/media/boe/files/statistics/yield-curves/latest-yield-curve-data.zip",
    "mpcvoting.xlsx": f"{BOE}/-/media/boe/files/monetary-policy-summary-and-minutes/mpcvoting.xlsx",
}

# Meetings sharing a month with another meeting, where the month slug is
# ambiguous. URLs found on the Bank's site and still verified by fetching.
URL_OVERRIDES = {
    "2020-03-11": [
        "news/2020/march/boe-measures-to-respond-to-the-economic-shock-from-covid-19",
    ],
    "2020-03-19": [
        "monetary-policy-summary-and-minutes/2020/monetary-policy-summary-for-the-special-monetary-policy-committee-meeting-on-19-march-2020",
    ],
}

MONTHS = [
    "january", "february", "march", "april", "may", "june", "july",
    "august", "september", "october", "november", "december",
]


def _curl(url: str, out: Path | None = None, timeout: int = 60) -> tuple[int, str, str]:
    """Return (http_code, final_url, body) using curl (follows redirects)."""
    args = ["curl", "-sS", "-L", "-m", str(timeout), "-w", "\n%{http_code} %{url_effective}"]
    if out is not None:
        args += ["-o", str(out)]
    args.append(url)
    for attempt in range(3):
        p = subprocess.run(args, capture_output=True, text=True)
        if p.returncode == 0:
            body, _, tail = p.stdout.rpartition("\n")
            code, _, final = tail.partition(" ")
            return int(code), final, body
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"curl failed three times for {url}: {p.stderr.strip()}")


def download_snapshot(dest: Path = RAW_DIR) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for name, url in DOWNLOADS.items():
        code, _, _ = _curl(url, out=dest / name, timeout=300)
        if code != 200:
            raise RuntimeError(f"{url} returned HTTP {code}")
        print(f"downloaded {name}")


def compare_checksums(dest: Path = RAW_DIR, sums: Path = CHECKSUMS) -> dict[str, bool]:
    """Report which files match the original download. A mismatch is expected once the Bank updates a file."""
    out = {}
    for line in sums.read_text().splitlines():
        want, name = line.split()
        out[name] = hashlib.sha256((dest / name).read_bytes()).hexdigest() == want
        print(f"{name}: {'same as the original download' if out[name] else 'updated by the Bank since the original download'}")
    return out


def _page_facts(body: str) -> tuple[str | None, str | None]:
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    text = re.sub(r"\s+", " ", text)
    pub = re.search(r"Published on (\d{1,2} [A-Z][a-z]+ \d{4})", text)
    title = re.search(r"<title>(.*?)</title>", body, flags=re.S)
    return (
        pub.group(1) if pub else None,
        " ".join(html.unescape(title.group(1)).split()) if title else None,
    )


def candidate_paths(sheet_date: pd.Timestamp) -> list[str]:
    key = sheet_date.strftime("%Y-%m-%d")
    if key in URL_OVERRIDES:
        return URL_OVERRIDES[key]
    y, m = sheet_date.year, MONTHS[sheet_date.month - 1]
    news = f"news/{y}/{m}/mpc-{m}-{y}"
    mps = [
        f"monetary-policy-summary-and-minutes/{y}/{m}-{y}",
        f"monetary-policy-summary-and-minutes/{y}/mpc-{m}-{y}",
    ]
    if sheet_date < pd.Timestamp("2015-08-01"):
        return [news] + mps
    return mps + [news]


def verify_announcement_dates(dest: Path = RAW_DIR) -> pd.DataFrame:
    votes = read_vote_rows(dest / "mpcvoting.xlsx")
    meetings = votes.loc[votes["sheet_date"].between(SAMPLE_START, SAMPLE_END), "sheet_date"]
    rows = []
    for d in meetings:
        found = None
        for path in candidate_paths(d):
            code, final, body = _curl(f"{BOE}/{path}")
            if code == 200 and "/error/" not in final:
                pub, title = _page_facts(body)
                if pub:
                    found = (final, code, pub, title)
                    break
            time.sleep(0.3)
        if found is None:
            rows.append([d.date(), "", "", "", ""])
            print(f"{d.date()}: NOT FOUND", file=sys.stderr)
        else:
            final, code, pub, title = found
            rows.append([d.date(), final, code, pub, title])
            print(f"{d.date()}: published {pub}")
        time.sleep(0.3)
    out = ANNOUNCEMENTS_CSV
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sheet_date", "url", "http_status", "published_on", "page_title"])
        w.writerows(rows)
    return pd.read_csv(out)


if __name__ == "__main__":
    if "--verify-dates" in sys.argv:
        verify_announcement_dates()
    else:
        download_snapshot()
        compare_checksums()
