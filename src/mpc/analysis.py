"""Tests 1 to 4, as described in docs/method.md.

Test 1, placebo. Mean absolute 2-year change on decision days against 10,000
draws of the same number of ordinary days, drawn without repeats and with the
same weekday mix as the decision days.

Tests 2 and 3, OLS with Newey-West standard errors (1 lag).
  From 6 August 2015:  dY = a + b1 * surprise + b2 * change_in_split
  Before 6 August 2015: dY = a + b1 * surprise   (votes not public on the day)
  Test 2: dY = change in 2-year yield.   Expected signs positive.
  Test 3: dY = change in 2s10s.           Expected signs negative.

Test 4, every test in every sample variant in dataset.VARIANTS.

Pass rule: an effect counts only with two-sided p < 0.05 and the expected sign.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm

from . import VOTES_PUBLISHED_FROM
from .dataset import VARIANTS, variant_mask

N_DRAWS = 10_000
SEED = 20261018
NW_LAGS = 1
ALPHA = 0.05


# ---------------------------------------------------------------- test 1

def placebo(daily: pd.DataFrame, decision_dates: pd.DatetimeIndex, col: str = "d_y2",
            n_draws: int = N_DRAWS, seed: int = SEED) -> dict:
    s = daily[col].dropna()
    decision_dates = pd.DatetimeIndex(decision_dates)
    dec = s.loc[s.index.isin(decision_dates)]
    ordinary = s.loc[~s.index.isin(decision_dates)]
    actual = float(dec.abs().mean())

    wd_need = pd.Series(dec.index.dayofweek).value_counts().sort_index()
    pools = {wd: ordinary.loc[ordinary.index.dayofweek == wd].abs().to_numpy() for wd in wd_need.index}
    for wd, k in wd_need.items():
        if len(pools[wd]) < k:
            raise ValueError(f"Not enough ordinary days on weekday {wd}")

    rng = np.random.default_rng(seed)
    n = len(dec)
    draws = np.empty(n_draws)
    for i in range(n_draws):
        total = 0.0
        for wd, k in wd_need.items():
            total += rng.choice(pools[wd], size=int(k), replace=False).sum()
        draws[i] = total / n

    p_upper = float((draws >= actual).mean())  # share of draws at least as large
    p_lower = float((draws <= actual).mean())
    p_two = min(1.0, 2.0 * min(p_upper, p_lower))
    ordinary_mean = float(ordinary.abs().mean())
    return {
        "n_decision": n,
        "n_ordinary": int(len(ordinary)),
        "weekday_mix": {int(k): int(v) for k, v in wd_need.items()},
        "decision_mean_abs_bp": actual,
        "ordinary_mean_abs_bp": ordinary_mean,
        "ratio": actual / ordinary_mean,
        "placebo_mean_bp": float(draws.mean()),
        "placebo_p5_bp": float(np.quantile(draws, 0.05)),
        "placebo_p95_bp": float(np.quantile(draws, 0.95)),
        "p_one_sided": p_upper,
        "p_two_sided": p_two,
        "expected_sign_ok": actual > float(draws.mean()),
        "pass": (p_two < ALPHA) and (actual > float(draws.mean())),
        "draws": draws,
    }


# ---------------------------------------------------------------- tests 2 and 3

def nw_ols(df: pd.DataFrame, y: str, xs: list[str]):
    d = df[[y] + xs].dropna()
    X = sm.add_constant(d[xs], has_constant="add")
    return sm.OLS(d[y], X).fit(cov_type="HAC", cov_kwds={"maxlags": NW_LAGS}), len(d)


def regression(meetings: pd.DataFrame, y: str, expected_sign: int, period: str) -> dict:
    cut = pd.Timestamp(VOTES_PUBLISHED_FROM)
    if period == "post":
        d = meetings.loc[meetings["announcement_date"] >= cut]
        xs = ["surprise", "d_split"]
    elif period == "pre":
        d = meetings.loc[meetings["announcement_date"] < cut]
        xs = ["surprise"]
    else:
        raise KeyError(period)
    res, n = nw_ols(d, y, xs)
    coefs = {}
    for x in xs:
        b, p = float(res.params[x]), float(res.pvalues[x])
        sign_ok = np.sign(b) == expected_sign
        coefs[x] = {
            "coef": b,
            "se": float(res.bse[x]),
            "z": float(res.tvalues[x]),
            "p": p,
            "expected_sign": "+" if expected_sign > 0 else "-",
            "sign_ok": bool(sign_ok),
            "pass": bool(sign_ok and p < ALPHA),
        }
    return {
        "y": y,
        "period": period,
        "n": n,
        "n_split_changed": int((d["d_split"].dropna() != 0).sum()) if "d_split" in xs else None,
        "r2": float(res.rsquared),
        "const": float(res.params["const"]),
        "coefs": coefs,
    }


# ---------------------------------------------------------------- test 4 wrapper

def run_all(daily: pd.DataFrame, meetings: pd.DataFrame) -> dict:
    out = {}
    for v in VARIANTS:
        dmask = variant_mask(daily.index, v)
        mmask = variant_mask(meetings["announcement_date"], v)
        dd, mm = daily.loc[dmask], meetings.loc[mmask]
        out[v] = {
            "test1": placebo(dd, pd.DatetimeIndex(mm["announcement_date"])),
            "test2_post": regression(mm, "d_y2", +1, "post"),
            "test2_pre": regression(mm, "d_y2", +1, "pre"),
            "test3_post": regression(mm, "d_s2s10s", -1, "post"),
            "test3_pre": regression(mm, "d_s2s10s", -1, "pre"),
        }
    return out
