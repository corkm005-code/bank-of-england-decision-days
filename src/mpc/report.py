"""Write outputs: results.md, results.json, meetings.csv, daily.csv and two charts.

Numbers and pass or fail only. No interpretation.
"""

from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import OUTPUT_DIR, PROCESSED_DIR, VOTES_PUBLISHED_FROM
from .analysis import ALPHA, N_DRAWS, NW_LAGS, SEED
from .dataset import VARIANTS

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]


def fmt_p(p: float, n_draws: int | None = None) -> str:
    if n_draws is not None and p == 0.0:
        return f"< {1 / n_draws:.4f} (0 of {n_draws:,} draws)"
    if p < 0.0001:
        return "< 0.0001"
    return f"{p:.4f}"


def pf(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def _t1_row(name: str, t: dict) -> str:
    return (
        f"| {name} | {t['n_decision']} | {t['n_ordinary']} | {t['decision_mean_abs_bp']:.2f} | "
        f"{t['ordinary_mean_abs_bp']:.2f} | {t['ratio']:.2f} | {t['placebo_mean_bp']:.2f} "
        f"[{t['placebo_p5_bp']:.2f}, {t['placebo_p95_bp']:.2f}] | {fmt_p(t['p_one_sided'], N_DRAWS)} | "
        f"{fmt_p(t['p_two_sided'], N_DRAWS)} | {pf(t['pass'])} |"
    )


def _reg_rows(name: str, r: dict) -> list[str]:
    out = []
    for x, c in r["coefs"].items():
        label = {"surprise": "Rate surprise", "d_split": "Change in split"}[x]
        out.append(
            f"| {name} | {r['n']} | {label} | {c['coef']:+.3f} | {c['se']:.3f} | {c['z']:+.2f} | "
            f"{fmt_p(c['p'])} | {c['expected_sign']} | {pf(c['pass'])} |"
        )
    return out


def headline_rows(results: dict) -> list[dict]:
    """Flat list of every test result, for the summary table."""
    rows = []
    for v, t in results.items():
        t1 = t["test1"]
        rows.append({"variant": v, "test": "1. Placebo, 2-year", "n": t1["n_decision"],
                     "estimate": f"{t1['decision_mean_abs_bp']:.2f}bp vs {t1['placebo_mean_bp']:.2f}bp",
                     "p": fmt_p(t1["p_two_sided"], N_DRAWS), "result": pf(t1["pass"])})
        for key, label in [("test2_post", "2. 2-year, from Aug 2015"), ("test2_pre", "2. 2-year, before Aug 2015"),
                           ("test3_post", "3. 2s10s, from Aug 2015"), ("test3_pre", "3. 2s10s, before Aug 2015")]:
            r = t[key]
            for x, c in r["coefs"].items():
                rows.append({"variant": v, "test": f"{label}: {'surprise' if x == 'surprise' else 'change in split'}",
                             "n": r["n"], "estimate": f"{c['coef']:+.3f}", "p": fmt_p(c["p"]), "result": pf(c["pass"])})
    return rows


def write_results_md(results: dict, meetings: pd.DataFrame, daily: pd.DataFrame, meta: dict) -> str:
    L = []
    L.append("# Results: MPC decision days and gilt yields")
    L.append("")
    L.append("Every number from the main tests. For a plain summary see the README, and for definitions docs/method.md.")
    L.append("")
    L.append(f"Generated from Bank of England data. Original download dated {meta['snapshot']}. Daily data {meta['daily_start']} to "
             f"{meta['daily_end']} ({meta['n_days']:,} days). MPC announcements {meta['first_meeting']} to "
             f"{meta['last_meeting']} ({meta['n_meetings']}). Votes published on decision day from "
             f"{VOTES_PUBLISHED_FROM}.")
    L.append("")
    L.append(f"Pass rule: two-sided p < {ALPHA} and the expected sign. Changes are in basis points (bp). "
             f"Rate surprise is the decision-day change in 1-month OIS (bp). Split is members preferring a higher "
             f"Bank Rate minus members preferring a lower one.")
    L.append("")

    L.append("## Headline, full sample")
    L.append("")
    L.append("| Test | n | Estimate | p (two-sided) | Result |")
    L.append("|---|---|---|---|---|")
    for r in headline_rows({"full": results["full"]}):
        L.append(f"| {r['test']} | {r['n']} | {r['estimate']} | {r['p']} | {r['result']} |")
    L.append("")

    L.append("## Test 1. Placebo: mean absolute 2-year change, decision days against ordinary days")
    L.append("")
    L.append(f"{N_DRAWS:,} draws, each the same number of ordinary days as decision days, same weekday mix, no "
             f"repeats within a draw (seed {SEED}). One-sided p is the share of draws with a mean absolute move "
             f"at least the actual one. Two-sided p is twice the smaller tail share, capped at 1.")
    L.append("")
    L.append("| Sample | Decision days | Ordinary days | Decision mean abs (bp) | Ordinary mean abs (bp) | Ratio | "
             "Placebo mean [5th, 95th pct] (bp) | p one-sided | p two-sided | Result |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for v, name in VARIANTS.items():
        L.append(_t1_row(name, results[v]["test1"]))
    L.append("")
    wm = results["full"]["test1"]["weekday_mix"]
    L.append("Weekday mix of decision days, full sample: " +
             ", ".join(f"{WEEKDAYS[k]} {n}" for k, n in sorted(wm.items())) + ".")
    L.append("")

    for test, y, sign in [("2", "change in 2-year yield", "positive"), ("3", "change in 2s10s (10-year minus 2-year)", "negative")]:
        L.append(f"## Test {test}. OLS of the {y} on decision days, Newey-West standard errors ({NW_LAGS} lag)")
        L.append("")
        L.append(f"From 6 August 2015: rate surprise and change in split. Before 6 August 2015: rate surprise alone. "
                 f"Expected signs {sign}.")
        L.append("")
        for per, plabel in [("post", "From 6 August 2015"), ("pre", "Before 6 August 2015")]:
            L.append(f"### {plabel}")
            L.append("")
            L.append("| Sample | n | Regressor | Coefficient (bp per unit) | NW s.e. | z | p (two-sided) | Expected sign | Result |")
            L.append("|---|---|---|---|---|---|---|---|---|")
            for v, name in VARIANTS.items():
                L.extend(_reg_rows(name, results[v][f"test{test}_{per}"]))
            L.append("")
            if per == "post":
                L.append("| Sample | n | Meetings with a non-zero change in split | Intercept (bp) | R² |")
                L.append("|---|---|---|---|---|")
                for v, name in VARIANTS.items():
                    r = results[v][f"test{test}_post"]
                    L.append(f"| {name} | {r['n']} | {r['n_split_changed']} | {r['const']:+.3f} | {r['r2']:.3f} |")
                L.append("")
            else:
                L.append("| Sample | n | Intercept (bp) | R² |")
                L.append("|---|---|---|---|")
                for v, name in VARIANTS.items():
                    r = results[v][f"test{test}_pre"]
                    L.append(f"| {name} | {r['n']} | {r['const']:+.3f} | {r['r2']:.3f} |")
                L.append("")

    L.append("## Test 4. Sample variants")
    L.append("")
    L.append("Every test above is reported in five samples: the full sample, each of the three exclusions on its "
             "own, and all three exclusions together. An exclusion removes every day in the window from both the "
             "decision-day and ordinary-day sets. Pass or fail counts by variant:")
    L.append("")
    L.append("| Sample | Effects tested | PASS | FAIL |")
    L.append("|---|---|---|---|")
    for v, name in VARIANTS.items():
        rs = headline_rows({v: results[v]})
        n_pass = sum(r["result"] == "PASS" for r in rs)
        L.append(f"| {name} | {len(rs)} | {n_pass} | {len(rs) - n_pass} |")
    L.append("")

    L.append("## Announcement dates corrected from the vote spreadsheet")
    L.append("")
    L.append("| Spreadsheet date | Announcement date used | Source |")
    L.append("|---|---|---|")
    for _, r in meetings.loc[meetings["date_corrected"]].iterrows():
        L.append(f"| {r['sheet_date']:%Y-%m-%d} | {r['announcement_date']:%Y-%m-%d} | {r['source_url']} |")
    L.append("")
    L.append("## Charts")
    L.append("")
    L.append("![Placebo distribution](chart1_placebo.png)")
    L.append("")
    L.append("![Decision-day 2-year change against rate surprise](chart2_surprise_scatter.png)")
    L.append("")
    return "\n".join(L)


def chart_placebo(t1: dict, path) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(t1["draws"], bins=60, color="#8da0b6", edgecolor="white")
    ax.axvline(t1["decision_mean_abs_bp"], color="#c0392b", lw=2,
               label=f"Decision days: {t1['decision_mean_abs_bp']:.2f}bp")
    ax.set_xlabel("Mean absolute 2-year change (bp)")
    ax.set_ylabel("Number of draws")
    ax.set_title(f"Test 1, full sample: {N_DRAWS:,} placebo draws of {t1['n_decision']} ordinary days")
    ax.legend(frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_scatter(meetings: pd.DataFrame, path) -> None:
    m = meetings.dropna(subset=["surprise", "d_y2"])
    post = m["votes_same_day"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(m.loc[~post, "surprise"], m.loc[~post, "d_y2"], s=18, color="#8da0b6",
               label=f"Before 6 Aug 2015 (n={int((~post).sum())})")
    ax.scatter(m.loc[post, "surprise"], m.loc[post, "d_y2"], s=18, color="#c0392b",
               label=f"From 6 Aug 2015 (n={int(post.sum())})")
    ax.axhline(0, color="grey", lw=0.6)
    ax.axvline(0, color="grey", lw=0.6)
    ax.set_xlabel("Rate surprise: decision-day change in 1-month OIS (bp)")
    ax.set_ylabel("Decision-day change in 2-year gilt yield (bp)")
    ax.set_title("MPC decision days, full sample")
    ax.legend(frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _jsonable(results: dict) -> dict:
    out = {}
    for v, t in results.items():
        out[v] = {}
        for k, r in t.items():
            out[v][k] = {kk: vv for kk, vv in r.items() if kk != "draws"}
    return json.loads(json.dumps(out, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def write_all(results: dict, meetings: pd.DataFrame, daily: pd.DataFrame, meta: dict) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    chart_placebo(results["full"]["test1"], OUTPUT_DIR / "chart1_placebo.png")
    chart_scatter(meetings, OUTPUT_DIR / "chart2_surprise_scatter.png")
    (OUTPUT_DIR / "results.md").write_text(write_results_md(results, meetings, daily, meta), encoding="utf-8")
    payload = {"meta": meta, "results": _jsonable(results)}
    (OUTPUT_DIR / "results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    cols = ["announcement_date", "sheet_date", "date_corrected", "source_url", "unscheduled", "votes_same_day",
            "decision_pct", "n_voters", "n_above", "n_below", "split", "prev_split", "d_split",
            "surprise", "d_y2", "d_y10", "d_s2s10s"]
    meetings[cols].to_csv(PROCESSED_DIR / "meetings.csv", index=False, float_format="%.6f", date_format="%Y-%m-%d")
    daily.to_csv(PROCESSED_DIR / "daily.csv", float_format="%.6f", date_format="%Y-%m-%d")
