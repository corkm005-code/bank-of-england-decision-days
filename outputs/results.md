# Results: MPC decision days and gilt yields

Every number from the main tests. For a plain summary see the README, and for definitions docs/method.md.

Generated from Bank of England data. Original download dated 2026-10-18. Daily data 2010-01-04 to 2026-10-15 (4,241 days). MPC announcements 2010-01-07 to 2026-09-17 (163). Votes published on decision day from 2015-08-06.

Pass rule: two-sided p < 0.05 and the expected sign. Changes are in basis points (bp). Rate surprise is the decision-day change in 1-month OIS (bp). Split is members preferring a higher Bank Rate minus members preferring a lower one.

## Headline, full sample

| Test | n | Estimate | p (two-sided) | Result |
|---|---|---|---|---|
| 1. Placebo, 2-year | 163 | 3.84bp vs 2.94bp | < 0.0001 (0 of 10,000 draws) | PASS |
| 2. 2-year, from Aug 2015: surprise | 96 | +0.178 | 0.3941 | FAIL |
| 2. 2-year, from Aug 2015: change in split | 96 | +0.700 | 0.0353 | PASS |
| 2. 2-year, before Aug 2015: surprise | 67 | +0.090 | 0.7977 | FAIL |
| 3. 2s10s, from Aug 2015: surprise | 96 | -0.334 | 0.0003 | PASS |
| 3. 2s10s, from Aug 2015: change in split | 96 | -0.646 | 0.0048 | PASS |
| 3. 2s10s, before Aug 2015: surprise | 67 | +0.027 | 0.9457 | FAIL |

## Test 1. Placebo: mean absolute 2-year change, decision days against ordinary days

10,000 draws, each the same number of ordinary days as decision days, same weekday mix, no repeats within a draw (seed 20261018). One-sided p is the share of draws with a mean absolute move at least the actual one. Two-sided p is twice the smaller tail share, capped at 1.

| Sample | Decision days | Ordinary days | Decision mean abs (bp) | Ordinary mean abs (bp) | Ratio | Placebo mean [5th, 95th pct] (bp) | p one-sided | p two-sided | Result |
|---|---|---|---|---|---|---|---|---|---|
| Full sample | 163 | 4077 | 3.84 | 2.96 | 1.30 | 2.94 [2.61, 3.28] | < 0.0001 (0 of 10,000 draws) | < 0.0001 (0 of 10,000 draws) | PASS |
| Excluding unscheduled meetings (11 and 19 March 2020) | 161 | 4077 | 3.83 | 2.96 | 1.29 | 2.93 [2.60, 3.27] | < 0.0001 (0 of 10,000 draws) | < 0.0001 (0 of 10,000 draws) | PASS |
| Excluding COVID period (March 2020 to December 2021) | 146 | 3629 | 3.80 | 3.10 | 1.23 | 3.06 [2.70, 3.43] | 0.0008 | 0.0016 | PASS |
| Excluding gilt crisis (September to October 2022) | 162 | 4036 | 3.78 | 2.86 | 1.32 | 2.86 [2.55, 3.19] | < 0.0001 (0 of 10,000 draws) | < 0.0001 (0 of 10,000 draws) | PASS |
| Excluding all three | 145 | 3588 | 3.73 | 2.99 | 1.25 | 2.97 [2.63, 3.32] | 0.0007 | 0.0014 | PASS |

Weekday mix of decision days, full sample: Mon 2, Wed 1, Thu 160.

## Test 2. OLS of the change in 2-year yield on decision days, Newey-West standard errors (1 lag)

From 6 August 2015: rate surprise and change in split. Before 6 August 2015: rate surprise alone. Expected signs positive.

### From 6 August 2015

| Sample | n | Regressor | Coefficient (bp per unit) | NW s.e. | z | p (two-sided) | Expected sign | Result |
|---|---|---|---|---|---|---|---|---|
| Full sample | 96 | Rate surprise | +0.178 | 0.209 | +0.85 | 0.3941 | + | FAIL |
| Full sample | 96 | Change in split | +0.700 | 0.333 | +2.10 | 0.0353 | + | PASS |
| Excluding unscheduled meetings (11 and 19 March 2020) | 94 | Rate surprise | +0.213 | 0.297 | +0.72 | 0.4740 | + | FAIL |
| Excluding unscheduled meetings (11 and 19 March 2020) | 94 | Change in split | +0.706 | 0.338 | +2.09 | 0.0364 | + | PASS |
| Excluding COVID period (March 2020 to December 2021) | 79 | Rate surprise | +0.014 | 0.279 | +0.05 | 0.9606 | + | FAIL |
| Excluding COVID period (March 2020 to December 2021) | 79 | Change in split | +0.696 | 0.363 | +1.92 | 0.0550 | + | FAIL |
| Excluding gilt crisis (September to October 2022) | 95 | Rate surprise | +0.280 | 0.208 | +1.34 | 0.1789 | + | FAIL |
| Excluding gilt crisis (September to October 2022) | 95 | Change in split | +0.675 | 0.326 | +2.07 | 0.0383 | + | PASS |
| Excluding all three | 78 | Rate surprise | +0.178 | 0.276 | +0.64 | 0.5201 | + | FAIL |
| Excluding all three | 78 | Change in split | +0.692 | 0.348 | +1.99 | 0.0466 | + | PASS |

| Sample | n | Meetings with a non-zero change in split | Intercept (bp) | R² |
|---|---|---|---|---|
| Full sample | 96 | 47 | -1.009 | 0.049 |
| Excluding unscheduled meetings (11 and 19 March 2020) | 94 | 46 | -0.970 | 0.049 |
| Excluding COVID period (March 2020 to December 2021) | 79 | 44 | -1.066 | 0.057 |
| Excluding gilt crisis (September to October 2022) | 95 | 46 | -1.155 | 0.060 |
| Excluding all three | 78 | 43 | -1.280 | 0.055 |

### Before 6 August 2015

| Sample | n | Regressor | Coefficient (bp per unit) | NW s.e. | z | p (two-sided) | Expected sign | Result |
|---|---|---|---|---|---|---|---|---|
| Full sample | 67 | Rate surprise | +0.090 | 0.352 | +0.26 | 0.7977 | + | FAIL |
| Excluding unscheduled meetings (11 and 19 March 2020) | 67 | Rate surprise | +0.090 | 0.352 | +0.26 | 0.7977 | + | FAIL |
| Excluding COVID period (March 2020 to December 2021) | 67 | Rate surprise | +0.090 | 0.352 | +0.26 | 0.7977 | + | FAIL |
| Excluding gilt crisis (September to October 2022) | 67 | Rate surprise | +0.090 | 0.352 | +0.26 | 0.7977 | + | FAIL |
| Excluding all three | 67 | Rate surprise | +0.090 | 0.352 | +0.26 | 0.7977 | + | FAIL |

| Sample | n | Intercept (bp) | R² |
|---|---|---|---|
| Full sample | 67 | -0.395 | 0.001 |
| Excluding unscheduled meetings (11 and 19 March 2020) | 67 | -0.395 | 0.001 |
| Excluding COVID period (March 2020 to December 2021) | 67 | -0.395 | 0.001 |
| Excluding gilt crisis (September to October 2022) | 67 | -0.395 | 0.001 |
| Excluding all three | 67 | -0.395 | 0.001 |

## Test 3. OLS of the change in 2s10s (10-year minus 2-year) on decision days, Newey-West standard errors (1 lag)

From 6 August 2015: rate surprise and change in split. Before 6 August 2015: rate surprise alone. Expected signs negative.

### From 6 August 2015

| Sample | n | Regressor | Coefficient (bp per unit) | NW s.e. | z | p (two-sided) | Expected sign | Result |
|---|---|---|---|---|---|---|---|---|
| Full sample | 96 | Rate surprise | -0.334 | 0.092 | -3.64 | 0.0003 | - | PASS |
| Full sample | 96 | Change in split | -0.646 | 0.229 | -2.82 | 0.0048 | - | PASS |
| Excluding unscheduled meetings (11 and 19 March 2020) | 94 | Rate surprise | -0.308 | 0.127 | -2.43 | 0.0153 | - | PASS |
| Excluding unscheduled meetings (11 and 19 March 2020) | 94 | Change in split | -0.626 | 0.234 | -2.68 | 0.0074 | - | PASS |
| Excluding COVID period (March 2020 to December 2021) | 79 | Rate surprise | -0.248 | 0.132 | -1.89 | 0.0594 | - | FAIL |
| Excluding COVID period (March 2020 to December 2021) | 79 | Change in split | -0.619 | 0.233 | -2.65 | 0.0080 | - | PASS |
| Excluding gilt crisis (September to October 2022) | 95 | Rate surprise | -0.330 | 0.099 | -3.34 | 0.0008 | - | PASS |
| Excluding gilt crisis (September to October 2022) | 95 | Change in split | -0.647 | 0.228 | -2.84 | 0.0045 | - | PASS |
| Excluding all three | 78 | Rate surprise | -0.222 | 0.153 | -1.46 | 0.1453 | - | FAIL |
| Excluding all three | 78 | Change in split | -0.619 | 0.232 | -2.67 | 0.0076 | - | PASS |

| Sample | n | Meetings with a non-zero change in split | Intercept (bp) | R² |
|---|---|---|---|---|
| Full sample | 96 | 47 | +0.271 | 0.154 |
| Excluding unscheduled meetings (11 and 19 March 2020) | 94 | 46 | +0.176 | 0.123 |
| Excluding COVID period (March 2020 to December 2021) | 79 | 44 | +0.147 | 0.114 |
| Excluding gilt crisis (September to October 2022) | 95 | 46 | +0.265 | 0.148 |
| Excluding all three | 78 | 43 | +0.113 | 0.109 |

### Before 6 August 2015

| Sample | n | Regressor | Coefficient (bp per unit) | NW s.e. | z | p (two-sided) | Expected sign | Result |
|---|---|---|---|---|---|---|---|---|
| Full sample | 67 | Rate surprise | +0.027 | 0.401 | +0.07 | 0.9457 | - | FAIL |
| Excluding unscheduled meetings (11 and 19 March 2020) | 67 | Rate surprise | +0.027 | 0.401 | +0.07 | 0.9457 | - | FAIL |
| Excluding COVID period (March 2020 to December 2021) | 67 | Rate surprise | +0.027 | 0.401 | +0.07 | 0.9457 | - | FAIL |
| Excluding gilt crisis (September to October 2022) | 67 | Rate surprise | +0.027 | 0.401 | +0.07 | 0.9457 | - | FAIL |
| Excluding all three | 67 | Rate surprise | +0.027 | 0.401 | +0.07 | 0.9457 | - | FAIL |

| Sample | n | Intercept (bp) | R² |
|---|---|---|---|
| Full sample | 67 | +0.921 | 0.000 |
| Excluding unscheduled meetings (11 and 19 March 2020) | 67 | +0.921 | 0.000 |
| Excluding COVID period (March 2020 to December 2021) | 67 | +0.921 | 0.000 |
| Excluding gilt crisis (September to October 2022) | 67 | +0.921 | 0.000 |
| Excluding all three | 67 | +0.921 | 0.000 |

## Test 4. Sample variants

Every test above is reported in five samples: the full sample, each of the three exclusions on its own, and all three exclusions together. An exclusion removes every day in the window from both the decision-day and ordinary-day sets. Pass or fail counts by variant:

| Sample | Effects tested | PASS | FAIL |
|---|---|---|---|
| Full sample | 7 | 4 | 3 |
| Excluding unscheduled meetings (11 and 19 March 2020) | 7 | 4 | 3 |
| Excluding COVID period (March 2020 to December 2021) | 7 | 2 | 5 |
| Excluding gilt crisis (September to October 2022) | 7 | 4 | 3 |
| Excluding all three | 7 | 3 | 4 |

## Announcement dates corrected from the vote spreadsheet

| Spreadsheet date | Announcement date used | Source |
|---|---|---|
| 2013-10-09 | 2013-10-10 | https://www.bankofengland.co.uk/news/2013/october/mpc-october-2013 |
| 2014-04-09 | 2014-04-10 | https://www.bankofengland.co.uk/news/2014/april/mpc-april-2014 |
| 2014-10-08 | 2014-10-09 | https://www.bankofengland.co.uk/news/2014/october/mpc-october-2014 |
| 2015-05-08 | 2015-05-11 | https://www.bankofengland.co.uk/news/2015/may/mpc-may-2015 |
| 2015-06-03 | 2015-06-04 | https://www.bankofengland.co.uk/news/2015/june/mpc-june-2015 |
| 2015-07-08 | 2015-07-09 | https://www.bankofengland.co.uk/news/2015/july/mpc-july-2015 |

## Charts

![Placebo distribution](chart1_placebo.png)

![Decision-day 2-year change against rate surprise](chart2_surprise_scatter.png)
