# Point-in-Time Equity Risk

[![Tests](https://github.com/agalkova/point-in-time-equity-risk/actions/workflows/tests.yml/badge.svg)](https://github.com/agalkova/point-in-time-equity-risk/actions/workflows/tests.yml)

This project asks a practical question: **after a stock rises quickly, can we identify which stocks
are most likely to suffer a large decline next?**

The main study uses price, trading volume, and historical index membership to estimate the risk
of a stock losing at least 15% during the next 40 trading days. The
model does not try to predict an exact future price. It ranks stocks from lower to higher drawdown
risk, where a drawdown is a decline from the price observed when the prediction is made.

Identifying that risk before a decline could help investors review vulnerable positions, size
exposure more carefully, and decide when additional risk controls may be warranted.

## Quick start

Run the public demo from a fresh checkout with Python 3.12 or newer. It uses the synthetic data
included in the repo and needs no API keys.

```bash
make install
make verify
make demo
```

`make verify` runs lint checks, all tests, the public-repository audit, and the synthetic pipeline.
`make demo` writes a local demonstration report to `reports/example/`. Synthetic metrics are not
research evidence.

### Install and check without `make`

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip install -e . --no-deps
python -m unittest discover -s tests -v
python scripts/verify_public_repo.py
python scripts/run_example_pipeline.py --check
```

## Reproducing the main study

The primary study has one configuration, one entry point, and one result report:

1. [`configs/research.toml`](configs/research.toml) freezes the sample dates, features, target, and
   validation rules.
2. [`scripts/run_modern_replication.py`](scripts/run_modern_replication.py) builds the point-in-time
   panel, fits the frozen model, and evaluates the later S&P 500 holdout.
3. [`docs/RESULTS.md`](docs/RESULTS.md) reports the resulting tests and limitations.

With the local source data described in the data guide, run:

```bash
python scripts/run_modern_replication.py
```

The headline S&P 500 model uses market data. The S&P 400 study tests the same model on a
different universe, and a separate SEC study tests what happens when financial statements are added.

## What the project does

1. Reconstructs which companies belonged to each index at each point in history.
2. Uses only market and financial information that was publicly available on the prediction date.
3. Trains and evaluates the model in chronological order, so future observations cannot leak into
   the past.
4. Tests the same model on later periods and on a separate group of mid-cap stocks.
5. Examines whether the risk signal improves a momentum strategy after costs and market exposure
   are considered.

The main result is that the model consistently separates higher-risk stocks from lower-risk stocks.
That result also transferred from the S&P 500 to a nearly non-overlapping S&P 400 sample. The
trading experiments did **not** establish a reliable market-beating strategy, so this is best viewed
as a drawdown-risk and financial-data-engineering project rather than a claim of proven alpha.

“Point-in-time” means that every prediction is built from the information an investor could
actually have known on that date. This matters because using today’s index members, revised company
identifiers, or financial statements before their filing dates can make a historical model look
better than it really was.

## Project origin

I started this project as a student-designed study supported by the James Rocco Quantitative Data
Research Scholarship. My original question was whether price and volume patterns could help
identify speculative equity bubbles.

I later extended the project with AI coding tools. The extension replaced hindsight-defined bubble
labels with forward drawdown targets, expanded the market history and investment universes, added
filing-date-safe SEC fundamentals, and added leakage-controlled validation, portfolio diagnostics,
and operational monitoring.

## Research question

Among stocks that gained at least 20% over the previous 60 trading days and remain within 10% of
their trailing high, can information available on the signal date rank the risk of a loss of at
least 15% during the next 40 trading days?

## Results

| Study | Sample | Main result | Conclusion |
| --- | ---: | --- | --- |
| S&P 500 out-of-time replication | 91,299 stock-date observations | 0.671 ROC AUC; 1.73× average-precision lift; 26.28% versus 7.44% event rate in the highest and lowest risk deciles | Drawdown risk is rankable out of time |
| Unchanged S&P 400 replication | 85,587 stock-date observations | 0.654 ROC AUC; 1.49× precision lift; positive rank IC in all seven years | The risk model transfers to a nearly non-overlapping universe |
| Exuberance hazard model | 8,464 episodes across three universes | 1.45×–1.57× 40-day precision lift; 18–19 trading days median warning lead time | Supports early-warning ranking, not literal bubble identification |
| SEC fundamental ablation | 34,184 out-of-fold stock-month observations | Combined long-only return of 13.16% versus 10.52% for price-only; rank-IC uplift unstable and statistically unresolved | Fundamentals are a useful research lead, not proven alpha |

The primary S&P 500 risk model produced a mean daily rank IC of 0.178 with a 40-day block-bootstrap
interval of [0.126, 0.226]. Annual risk separation was positive in every year from 2020 through the
partial 2026 sample. A risk-filtered momentum portfolio reduced volatility, beta, and maximum
drawdown, but also reduced return and market exposure. SPY buy-and-hold outperformed.

The independent S&P 400 replication used the same model and feature definitions. Average daily
overlap with the S&P 500 was 0.33%, and all frozen predictive criteria passed. The constituent
history is a pinned public reconstruction rather than licensed official index history.

## Visual summary

Realized drawdown rates increase monotonically across predicted-risk deciles in both the S&P 500
holdout and the independent S&P 400 replication.

![Realized drawdown event rate by predicted-risk decile in the S&P 500 and S&P 400](docs/figures/decile-event-rates.svg)

The cross-sectional ranking remains positive in every out-of-time year for both universes, although
its strength varies with the market environment.

![Annual mean daily rank IC in the S&P 500 and S&P 400](docs/figures/annual-rank-ic.svg)

`python scripts/make_figures.py` redraws both figures from the summary tables in
[`docs/figures/data/`](docs/figures/data/). To update those tables first, run
`python scripts/make_figures.py --rebuild-tables` with the prediction and annual
results for both indexes in `reports/tables/`.

Full results:

- [S&P 500 replication](docs/RESULTS.md)
- [S&P 400 independent replication](docs/SP400_REPLICATION_RESULTS.md)
- [Exuberance hazard model (archived generation)](archive/research-generations/v0.9-hazard/EXUBERANCE_HAZARD_RESULTS.md)
- [SEC fundamental analysis](docs/POINT_IN_TIME_FUNDAMENTAL_RESULTS.md)
- [Operational pipeline](docs/PRODUCTION_RISK_PIPELINE.md)

## System design

```mermaid
flowchart LR
    A[Point-in-time index membership] --> D[Security-date panel]
    B[Daily SIP market data] --> C[Symbol and corporate-action lineage]
    C --> D
    E[SEC quarterly archives] --> F[CIK identity and filing-date fundamentals]
    F --> D
    D --> G[Leakage-controlled features and targets]
    G --> H[Chronological validation]
    H --> I[Cost-aware portfolio tests]
    H --> J[Registered model artifacts]
    J --> K[Daily scoring and drift monitoring]
```

The pipeline uses permanent SEC CIK identifiers where accounting data is involved and dated ticker
aliases for market data. Membership changes are effective only from their recorded dates. Filings
become available on the SEC filing date, not the fiscal period end. Ambiguous joins fail closed.

### A filing-date example

In the [filing join test](tests/test_sec_fundamental_panel.py#L37-L60), a company's fiscal year
ends on December 31, 2019. It files its statement on February 15, 2020.

| Signal date | What the join returns |
| --- | --- |
| February 1, 2020 | No filing. The fiscal year has ended, but the statement hasn't been filed yet. |
| March 1, 2020 | The February 15 filing. It was public by the signal date. |
| January 1, 2022 | No filing. Even the newer February 15, 2021 filing exceeds the test's 300-day limit. |

The [join](src/risk_managed_momentum/features/sec_fundamentals.py#L92) looks up filings by SEC
company ID and checks their filing dates against the signal date.

## Research controls

- Point-in-time S&P 500, Nasdaq-100, and S&P 400 membership panels
- Explicit ticker-reuse and corporate-action handling
- Forward targets that exclude the signal date
- Chronological and purged walk-forward evaluation
- Frozen specifications and pass/fail rules recorded before model comparisons
- Block-bootstrap uncertainty estimates for serially dependent observations
- Transaction costs, turnover, exposure, drawdown, and six-factor attribution
- Immutable model artifacts, input hashes, drift checks, and fail-closed publication
- Automated tests for feature timing, membership timing, outcome integrity, filing timing, and
  operational idempotency

The [CI workflow](https://github.com/agalkova/point-in-time-equity-risk/actions/workflows/tests.yml)
runs the full test suite. The SEC panel has 98.33% point-in-time issuer coverage,
97.37% fresh-filing coverage, and zero filings joined before their public date.

## Repository structure

```text
configs/                   Frozen research, data, and release specifications
archive/                   Superseded research generations retained for history
data/example/              Redistribution-safe synthetic OHLCV data
docs/                      Methods, results, limitations, and operating notes
reports/                   Generated local tables and figures; excluded from Git
scripts/                   Reproducible command-line entry points
src/risk_managed_momentum/ Reusable data, feature, model, evaluation, and operations code
tests/                     Unit and end-to-end pipeline tests
```

Vendor data, derived panels, credentials, and generated reports are excluded from version control.
The public repository contains a deterministic synthetic dataset for schema and execution checks.

The [code map](docs/CODE_MAP.md) identifies the short primary path behind the headline S&P 500
result and the unchanged S&P 400 transfer test. Superseded experiments are catalogued separately in
the [research archive](archive/README.md).

## Reproducing the SEC fundamental study

The study requires the local market, membership, identity, factor, and normalized SEC datasets
described in [Data sources](docs/DATA_SOURCES.md). Once those files are present:

```bash
make fundamentals-research
```

This command rebuilds the filing-date-safe panel and runs the frozen price-only,
fundamentals-only, and combined walk-forward comparison. Machine-readable results are written under
`reports/tables/`.

## Data and credentials

Market data is retrieved from Alpaca with the SIP feed. Credentials belong in an untracked `.env`
file:

```text
APCA_API_KEY_ID=...
APCA_API_SECRET_KEY=...
```

Official SEC bulk archives require no API key. Request identity and download procedures are
documented in [Data sources](docs/DATA_SOURCES.md). Public index histories are pinned to recorded
source revisions and checksums. Their limitations are stated in the corresponding result reports.

## Selected documentation

- [Documentation guide](docs/README.md)
- [Code map](docs/CODE_MAP.md)
- [Research specification](docs/RESEARCH_SPEC.md)
- [Data dictionary](docs/DATA_DICTIONARY.md)
- [Data sources and provenance](docs/DATA_SOURCES.md)
- [Decision log](docs/DECISIONS.md)
- [Research archive](archive/README.md)

## Scope of the claims

This repository supports three claims:

1. Severe post-run-up drawdown risk can be ranked out of time.
2. The frozen risk model transferred to a nearly non-overlapping mid-cap universe.
3. A point-in-time SEC pipeline can evaluate accounting signals without ticker-only joins or filing
   date leakage.

It does not support claims of reliable bubble identification, market-neutral alpha, or production
trading profitability.

The v1.0 research record is closed. Preregistered follow-up ideas remain in the documentation as
historical proposals, but they are outside the completed study and are not presented as results.

## Development note

AI coding tools were used during implementation. The repository includes the frozen research protocol, point-in-time checks, automated tests, and saved results.
