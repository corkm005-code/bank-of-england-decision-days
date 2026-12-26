# Method and detail

The README has the short version. This page has the data, definitions, tests, full results and limits.

## Terms used

* **MPC**: the Bank of England's Monetary Policy Committee, whose nine members set Bank Rate.
* **Gilt**: a UK government bond. Its **yield** is the return it pays at today's price.
* **bp**: basis point, one hundredth of a percentage point.
* **2s10s**: the 10-year yield minus the 2-year yield.
* **OIS**: overnight index swap. Its 1-month rate reflects where markets expect Bank Rate to be over the next month.
* **Hawkish**: favouring higher interest rates.

## Data

All from the Bank of England, downloaded 18 October 2026.

| Series | Source file | Sheet and column |
|---|---|---|
| 2-year and 10-year nominal gilt spot yields | `glcnominalddata.zip` (2005 to 2015, 2016 to 2024, 2025 to present) | "4. spot curve", columns at 2.0 and 10.0 years |
| 1-month OIS spot rate | `oisddata.zip` | 2009 to 2015 file: "2. spot curve", first column. 2016 onwards: "3. spot, short end", first column |
| Latest month, both curves | `latest-yield-curve-data.zip` | same sheets as above, appended for dates after the archive's last date |
| MPC votes | `mpcvoting.xlsx` | "Bank Rate Decisions", each member's preferred Bank Rate per meeting |
| Announcement dates | the Bank's own announcement page for each meeting (news release before August 2015, Monetary Policy Summary page from August 2015) | "Published on" date, saved in `announcement_pages.csv` |

Coverage: daily data 4 January 2010 to 15 October 2026 (4,241 days). 163 MPC announcements, 7 January 2010 to 17 September 2026. No missing 2-year, 10-year or 1-month OIS values in the sample period. The only missing daily change is the first day.

Announcement dates. Every one of the 163 meeting dates in the vote spreadsheet was checked against the Bank's announcement page. Six spreadsheet rows give the meeting date rather than the announcement date and were replaced:

| Spreadsheet date | Announcement date used |
|---|---|
| 2013-10-09 | 2013-10-10 |
| 2014-04-09 | 2014-04-10 |
| 2014-10-08 | 2014-10-09 |
| 2015-05-08 | 2015-05-11 |
| 2015-06-03 | 2015-06-04 |
| 2015-07-08 | 2015-07-09 |

## Measures

All mechanical, from vote counts and market data.

* Daily change: today's level minus the previous published day's level, in basis points.
* Rate surprise: the decision-day change in 1-month OIS.
* Split: members preferring a Bank Rate above the decision minus members preferring one below it. Bank Rate votes only. For August 2025 the spreadsheet records the final voting round, so that is what is used.
* Change in split: this meeting's split minus the previous meeting's.
* Split-based measures are used only from 6 August 2015, when votes began to be published on decision day.

## Method

1. Placebo test. Mean absolute 2-year change on decision days against 10,000 draws of the same number of ordinary days, drawn without repeats and with the same weekday mix. The p-value is the share of draws whose mean absolute move is at least the actual one.
2. OLS of the decision-day change in the 2-year yield on the rate surprise and the change in split, from 6 August 2015, with Newey-West standard errors (1 lag). Before 6 August 2015, the rate surprise alone. Expected signs positive.
3. The same regressions for the decision-day change in 2s10s (10-year minus 2-year). Expected signs negative.
4. Every test in five samples: full; without the unscheduled meetings of 11 and 19 March 2020; without March 2020 to December 2021; without September to October 2022; without all three.

Pass rule: an effect counts only with two-sided p < 0.05 and the expected sign.

## Results

Full detail for every sample is in [outputs/results.md](../outputs/results.md). Checks added later are in [outputs/extra_checks.md](../outputs/extra_checks.md). PASS and FAIL refer only to the pass rule above.

Full sample:

| Test | n | Estimate | p (two-sided) | Result |
|---|---|---|---|---|
| 1. Placebo, 2-year: decision-day mean abs change vs placebo mean | 163 | 3.84bp vs 2.94bp | < 0.0001 (0 of 10,000 draws) | PASS |
| 2. 2-year, from Aug 2015: rate surprise | 96 | +0.178 | 0.3941 | FAIL |
| 2. 2-year, from Aug 2015: change in split | 96 | +0.700 | 0.0353 | PASS |
| 2. 2-year, before Aug 2015: rate surprise | 67 | +0.090 | 0.7977 | FAIL |
| 3. 2s10s, from Aug 2015: rate surprise | 96 | -0.334 | 0.0003 | PASS |
| 3. 2s10s, from Aug 2015: change in split | 96 | -0.646 | 0.0048 | PASS |
| 3. 2s10s, before Aug 2015: rate surprise | 67 | +0.027 | 0.9457 | FAIL |

Test 4, pass or fail by sample:

| Effect | Full | No unscheduled | No COVID | No gilt crisis | None of the three |
|---|---|---|---|---|---|
| 1. Placebo, 2-year | PASS | PASS | PASS | PASS | PASS |
| 2. 2-year, from Aug 2015: rate surprise | FAIL | FAIL | FAIL | FAIL | FAIL |
| 2. 2-year, from Aug 2015: change in split | PASS | PASS | FAIL (p 0.0550) | PASS | PASS |
| 2. 2-year, before Aug 2015: rate surprise | FAIL | FAIL | FAIL | FAIL | FAIL |
| 3. 2s10s, from Aug 2015: rate surprise | PASS | PASS | FAIL (p 0.0594) | PASS | FAIL (p 0.1453) |
| 3. 2s10s, from Aug 2015: change in split | PASS | PASS | PASS | PASS | PASS |
| 3. 2s10s, before Aug 2015: rate surprise | FAIL | FAIL | FAIL | FAIL | FAIL |

Sample sizes from August 2015: 96 full, 94 without unscheduled meetings, 79 without COVID, 95 without the gilt crisis, 78 without all three. The before-August-2015 regressions have 67 meetings in every sample, since none of the exclusions falls before 2016.

## Implementation choices

1. Test 1 p-value. The share of draws at least as large as the actual is a one-sided p-value. The pass rule asks for two-sided p < 0.05. Both are reported. The two-sided p is twice the smaller of the two tail shares from the same 10,000 draws, capped at 1. Pass or fail uses the two-sided figure. In every sample both figures are below 0.002.
2. For meetings before 6 August 2015, tests 2 and 3 are separate regressions with the rate surprise as the only regressor and Newey-West standard errors (1 lag).
3. Test 4 is reported with each exclusion on its own and with all three together. An exclusion removes every day in the window from both the decision-day and ordinary-day sets.
4. Newey-West implementation: statsmodels 0.15.0, `cov_type="HAC"`, 1 lag, Bartlett weights, no small-sample correction, p-values from the normal distribution. Observations are the decision days in date order.
5. Weekday matching: decision days fall on 160 Thursdays, 2 Mondays (10 May 2010, 11 May 2015) and 1 Wednesday (11 March 2020). Each placebo draw takes the same count from each weekday's ordinary days.

## Limitations

* Daily closing data only, so other news on a decision day is mixed into the move.
* The rate surprise is a rough proxy: the change in 1-month OIS over the whole day. The Bank's event-study database (see the README) has surprises measured in short windows around the announcement. Using it is the natural next step and has not been done here.
* The change in split compares with the previous meeting, not with what the market expected, so part of it may already have been priced in.
* The change-in-split result for 2s10s is clear at the 71 meetings since August 2015 with no change in Bank Rate (p 0.001) but not at the 25 with one (p 0.18). The second group is small.
* The rate-surprise result for 2s10s leans on a few large surprises. Without the five largest, its p-value is about 0.11.
* Bank Rate sat at 0.5% from 2010 to August 2016, so surprises are near zero in most of the pre-August-2015 sample.
* Power is limited. Sample sizes: test 1, 163 decision days (145 to 162 in the exclusion samples) against 3,588 to 4,077 ordinary days; tests 2 and 3 from August 2015, 96 meetings (78 to 95 in the exclusion samples), of which 47 (43 to 46) have a non-zero change in split; tests 2 and 3 before August 2015, 67 meetings.
* A daily change after a weekend or holiday spans more than one calendar day.
* The Bank's fitted curves are smoothed estimates, not traded yields.

## Plain-English explainers

### Placebo test

The question is whether decision days are unusual. Take the actual number: the average size of the 2-year yield move on the 163 decision days, ignoring direction. Then build what that number would look like if decision days were nothing special. Pick 163 ordinary days at random, with the same mix of weekdays as the real decision days (so Thursdays are compared with Thursdays), and compute the same average. Repeat 10,000 times. That gives a distribution of averages that chance alone produces. The p-value is the share of those random averages that come out at least as large as the real one. If almost none do, the real decision-day average is hard to get by luck.

Why a placebo rather than a textbook formula: it makes no assumption about the shape of daily yield changes, which have fat tails, and it compares like with like on weekday.

### OLS regression

Ordinary least squares fits a straight line (or a flat plane with two inputs) through the data so that the squared vertical distances between the points and the line add up to as little as possible. Here each point is one decision day. The outcome is the change in the 2-year yield (or in 2s10s). The inputs are the rate surprise and the change in the vote split. Each fitted coefficient says how many basis points the outcome moves, on average, for one unit more of that input while the other input is held fixed. For example, a coefficient of 1.0 on the change in split would mean that one extra member voting on the hawkish side, compared with the previous meeting, goes with a 2-year yield 1bp higher on the day, holding the rate surprise fixed. Putting both inputs in the same regression is what lets the split be measured beyond the surprise.

The p-value asks: if the true coefficient were zero, how often would an estimate at least this far from zero turn up by chance? The pass rule needs that to be below 5% and the sign to match the prediction.

### Newey-West standard errors

A coefficient is only as useful as its standard error, the estimate of how much it would wobble across different samples. The textbook OLS standard error assumes each observation's error is unrelated to the next and has the same spread. Neither is guaranteed here. Consecutive meetings can share conditions (a hiking cycle, a crisis), so the errors may be correlated over time, and some periods are far more volatile than others. Newey-West keeps the same coefficients but recomputes the standard errors to allow for both: uneven spread, and correlation between each meeting's error and the previous meeting's (that is what "1 lag" means). The Bartlett weighting gives the one-lag correlation half weight, which keeps the variance estimate from going negative. If errors really are independent, Newey-West and the textbook answer come out close; if not, Newey-West is the more honest one.
