"""MPC decision days and gilt yield reactions."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT_DATE = "2026-10-18"
RAW_DIR = REPO_ROOT / "data" / "raw"  # downloaded by `make fetch`, not committed
ANNOUNCEMENTS_CSV = REPO_ROOT / "data" / "announcement_pages.csv"
CHECKSUMS = REPO_ROOT / "data" / "SHA256SUMS"
PROCESSED_DIR = REPO_ROOT / "data" / "processed"
OUTPUT_DIR = REPO_ROOT / "outputs"

SAMPLE_START = "2010-01-01"
SAMPLE_END = "2026-10-15"  # last day in the original download; later data are ignored
VOTES_PUBLISHED_FROM = "2015-08-06"
