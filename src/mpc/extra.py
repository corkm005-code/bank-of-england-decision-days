"""Extra checks, added on 24 December 2026 after the main results were known.

They were not part of tests 1 to 4 and do not change any of those results.

A. Test 1 run separately before and from 6 August 2015.
B. How far the change-in-split results depend on single meetings and on the
   choice of standard error (HC3 with a t distribution, against Newey-West).
C. Holm correction across the seven full-sample effects in tests 1 to 3.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.api as sm

from . import OUTPUT_DIR, VOTES_PUBLISHED_FROM
from .analysis import ALPHA, N_DRAWS, nw_ols, placebo, regression

XS = ["surprise", "d_split"]
CUT = pd.Timestamp(VOTES_PUBLISHED_FROM)


def placebo_by_period(daily: pd.DataFrame, meetings: pd.DataFrame) -> dict[str, dict]:
    dates = pd.DatetimeIndex(meetings["announcement_date"])
    return {
        "Before 6 August 2015": placebo(daily.loc[daily.index < CUT], dates),
        "From 6 August 2015": placebo(daily.loc[daily.index >= CUT], dates),
    }


def split_robustness(meetings: pd.DataFrame, y: str) -> dict:
    d = meetings.loc[meetings["announcement_date"] >= CUT].dropna(subset=[y] + XS)
    main, n = nw_ols(d, y, XS)
    hc3 = sm.OLS(d[y], sm.add_constant(d[XS])).fit(cov_type="HC3", use_t=True)
    drop_one = [float(nw_ols(d.drop(i), y, XS)[0].pvalues["d_split"]) for i in d.index]
    return {"n": n, "p": float(main.pvalues["d_split"]), "p_hc3": float(hc3.pvalues["d_split"]),
            "worst": max(drop_one), "n_lost": sum(p >= ALPHA for p in drop_one)}


def holm(pvalues: dict[str, float]) -> dict[str, float]:
    """Holm step-down adjusted p-values."""
    out, running = {}, 0.0
    for i, (k, p) in enumerate(sorted(pvalues.items(), key=lambda kv: kv[1])):
        running = max(running, min(1.0, (len(pvalues) - i) * p))
        out[k] = running
    return out


def full_sample_pvalues(daily: pd.DataFrame, meetings: pd.DataFrame) -> dict[str, float]:
    # No draw reached the actual move, so 1/N_DRAWS is used as an upper bound rather than zero.
    t1 = placebo(daily, pd.DatetimeIndex(meetings["announcement_date"]))["p_two_sided"]
    ps = {"1. Placebo, 2-year": max(t1, 1 / N_DRAWS)}
    for test, y, sign in [("2. 2-year", "d_y2", 1), ("3. 2s10s", "d_s2s10s", -1)]:
        for period, label in [("post", "from Aug 2015"), ("pre", "before Aug 2015")]:
            for x, c in regression(meetings, y, sign, period)["coefs"].items():
                ps[f"{test}, {label}: {'rate surprise' if x == 'surprise' else 'change in split'}"] = c["p"]
    return ps


def chart_by_period(by_period: dict[str, dict], path) -> None:
    """Average 2-year move on decision days and on matched ordinary days, by period."""
    ink, soft, grid = "#191919", "#666666", "#e2e2e2"
    series = [("Rate decision days", "decision_mean_abs_bp", "#257de0", -0.17),
              ("Comparable ordinary days", "placebo_mean_bp", "#f47230", 0.17)]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for label, key, colour, shift in series:
        xs = [i + shift for i in range(len(by_period))]
        ys = [t[key] for t in by_period.values()]
        ax.bar(xs, ys, width=0.32, color=colour, label=label, zorder=2)
        for x, y in zip(xs, ys):
            ax.text(x, y + 0.08, f"{y:.1f}", ha="center", va="bottom", color=ink, fontsize=12)
    ax.set_xticks(range(len(by_period)),
                  [f"{name}\n({t['n_decision']} decisions)" for name, t in by_period.items()], color=ink, fontsize=11)
    ax.set_ylim(0, 5.8)
    ax.set_ylabel("Average daily move, basis points", color=soft)
    ax.tick_params(axis="y", colors=soft, length=0)
    ax.tick_params(axis="x", length=0)
    ax.grid(axis="y", color=grid, lw=1, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    ax.set_title("2-year gilt yields move more on decision days, but only since August 2015",
                 loc="left", color=ink, fontsize=12.5, pad=30)
    ax.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(-0.01, 1.0), labelcolor=ink)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def write_extra(daily: pd.DataFrame, meetings: pd.DataFrame) -> None:
    fmt = lambda p: "< 0.001" if p < 0.001 else f"{p:.3f}"
    L = ["# Extra checks", "",
         "Added on 24 December 2026, after the main results were known. They were not part of tests 1 to 4.", "",
         "## A. Test 1 by period", "",
         "| Period | Decision days | Decision mean abs (bp) | Placebo mean (bp) | p one-sided | p two-sided |",
         "|---|---|---|---|---|---|"]
    by_period = placebo_by_period(daily, meetings)
    for name, t in by_period.items():
        L.append(f"| {name} | {t['n_decision']} | {t['decision_mean_abs_bp']:.2f} | {t['placebo_mean_bp']:.2f} | "
                 f"{fmt(t['p_one_sided'])} | {fmt(t['p_two_sided'])} |")
    L += ["", "## B. Change in split, from 6 August 2015", "",
          "| Outcome | n | p, Newey-West | p, HC3 | Highest p after dropping one meeting | Meetings whose removal gives p of 0.05 or more |",
          "|---|---|---|---|---|---|"]
    for name, y in [("2-year yield", "d_y2"), ("2s10s", "d_s2s10s"), ("10-year yield", "d_y10")]:
        r = split_robustness(meetings, y)
        L.append(f"| {name} | {r['n']} | {r['p']:.3f} | {r['p_hc3']:.3f} | {r['worst']:.3f} | {r['n_lost']} of {r['n']} |")
    ps = full_sample_pvalues(daily, meetings)
    adj = holm(ps)
    L += ["", f"## C. Holm correction across the {len(ps)} full-sample effects", "",
          "| Effect | p | Holm-adjusted p |", "|---|---|---|"]
    L += [f"| {k} | {fmt(ps[k])} | {fmt(adj[k])} |" for k in ps]
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    chart_by_period(by_period, OUTPUT_DIR / "chart3_by_period.png")
    (OUTPUT_DIR / "extra_checks.md").write_text("\n".join(L) + "\n", encoding="utf-8")
