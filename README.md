# Do UK bond yields move more on Bank of England decision days?

A small, reproducible study of 163 interest rate decisions between January 2010 and September 2026. It asks two things:

1. Do UK government bond (gilt) yields move more on the days the Bank of England announces its rate decision?
2. Does the split of votes on the rate-setting committee help explain the move, beyond any surprise in the rate itself?

![Average 2-year gilt yield move on decision days and ordinary days, before and from August 2015](outputs/chart3_by_period.png)

A basis point (bp) is one hundredth of a percentage point.

## What it found

**1. Yes, but only since August 2015.** Since then the 2-year yield has moved 4.9bp on an average decision day, against 3.2bp on comparable ordinary days. None of 10,000 random sets of ordinary days showed a move that large. Before August 2015 there was no difference.

August 2015 is when the Bank began publishing the votes together with the decision. Bank Rate was also stuck at 0.5% for the whole of the earlier period, so this study can't say which of the two explains the change.

**2. Partly.**

* **Holds up:** when the vote leans more towards higher rates than at the previous meeting, the gap between 10-year and 2-year yields tends to shrink that day, by about 0.6bp for each extra vote. No single meeting drives this.
* **Weak:** the matching rise in the 2-year yield alone. It passes the original test (p = 0.035), but leaving out any one of 7 of the 96 meetings is enough to break it.

These are patterns in daily data. They don't prove that the votes caused the moves, and they aren't a trading signal.

## How it was made

I made this with Claude, Anthropic's AI model. I set the goals and directed the work. Claude wrote most of the code and drafted this write-up.

The tests, the code and the results were saved together, so there is no dated record that the test plan came first. The split at August 2015 and the check on single meetings were added in December 2026, after the main results were known. They are kept separate in [outputs/extra_checks.md](outputs/extra_checks.md).

## Main limits

* It uses one yield reading a day, so other news on the same day is mixed in.
* The measure of rate surprise is rough: the change in a 1-month interest rate over the whole day.
* The vote is compared with the previous meeting, not with what markets expected.
* The link between votes and the 10-year to 2-year gap is clear at the 71 meetings since August 2015 where Bank Rate didn't change, but not at the 25 where it did.

The full list is in [docs/method.md](docs/method.md#limitations).

## Run it yourself

You need Python 3.11 or later (tested on 3.11), `make` and `curl`.

```
make all PYTHON=python3
```

This sets up the environment, downloads about 50 MB of data from the Bank of England, runs the tests and rebuilds every number and chart. The original results used files downloaded on 18 October 2026. The Bank has updated them since, and a rerun with fresh downloads on 26 December 2026 gave the same results. Later revisions could change them slightly.

## What's here

| Path | Contents |
|---|---|
| [docs/method.md](docs/method.md) | Data, definitions, tests, full results, limits and plain-English explanations of the statistics |
| [outputs/results.md](outputs/results.md) | Every number from the main tests |
| [outputs/extra_checks.md](outputs/extra_checks.md) | Checks added afterwards |
| [src/](src/) | Download, analysis and charts |
| [tests/](tests/) | Tests, mostly on data handling |
| [data/](data/) | The date and source page of each announcement, and checksums of the original downloads |

## Related work

Researchers at the Bank of England have done this far more precisely, using price changes within minutes of each announcement: Braun, Miranda-Agrippino and Saha (2023), [Measuring monetary policy in the UK](https://www.bankofengland.co.uk/working-paper/2023/measuring-monetary-policy-in-the-uk-ukmpd), Staff Working Paper No. 1,050. They also publish their measures as a database. Rerunning this study with it would be the natural next step.

## Data

The data come from the Bank of England, whose yield files also credit Bloomberg Finance L.P. and Tradeweb. The [Bank's terms](https://www.bankofengland.co.uk/legal) allow downloads for personal use and ask for permission for other re-use, so the files are not included here. The code downloads them directly from the Bank.
