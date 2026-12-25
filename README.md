# From Palm Oil to Packaging

**Can chips turn India–Malaysia trade into a lasting partnership?** This is the model behind my working paper *From Palm Oil to Packaging: Semiconductor supply chains and the political economy of India-Malaysia relations, 2027 to 2040* (December 2026).

It links eight political scenarios to 200,000 simulated futures for trade, and adds a game of technology sharing, a model of how late India's chip plants run, and three tools from finance: value at risk, option pricing and an event study.

![Middle estimates and ranges for chips and computers and for palm oil, 2026 to 2040](results/figures/trade_projection.png)

## What it finds

| Question | Paper | This code |
|---|---:|---:|
| Chance of a lasting partnership in the 2030s | 24% | 24% |
| Chance of competitive coexistence | 35% | 35% |
| Malaysia's chips and computers to India in 2030, US\$ billion (range) | 2.8 (1.4–6.1) | 2.8 (1.3–6.1) |
| Chance they exceed palm oil in 2035 | 44% | 44% |
| The same, if the partnership holds | 64% | 65% |
| Malaysia's loss in the worst year out of twenty, US\$ billion | 2.04 | 2.02 |
| What a joint plant must be worth for each dollar it costs | US\$1.49 | US\$1.49 |
| Chance India's largest packaging plant is half full by 2031 | 61% | 60% |

Two results matter most:

- **Trade totals are a poor test of friendship.** The world chip cycle explains about 43% of the uncertainty in 2030. Politics explains under 10%.
- **Shared ownership removes the reason to cheat.** Once each side owns about a third of the other's gains, cooperation pays even for a government that ignores the future.

![Chance that chips and computers exceed palm oil in each long-term scenario](results/figures/chance_by_scenario.png)

## How the pieces connect

```mermaid
flowchart LR
    A[Scenario odds<br/>judgement] --> D[200,000 simulated<br/>futures for trade]
    B[World chip cycle<br/>40 years of data] --> D
    C[Palm oil prices<br/>34 years of data] --> D
    D --> E[Trade ranges to 2040]
    D --> F[Value at risk]
    G[Plant delays<br/>and ramp-up] --> H[Option model:<br/>why governments wait]
    I[Share prices] --> H
    I --> J[Event study]
    K[Technology-sharing<br/>game] --> L[Why shared<br/>ownership helps]
```

[docs/METHODS.md](docs/METHODS.md) explains each part and links it to a section of the paper.

## Run it

You need Python 3.11 or later.

```bash
pip install -e ".[dev]"
python scripts/run_model.py        # tables and charts in results/, about 10 seconds
pytest                             # 33 checks
```

To measure the parameters again from the original data:

```bash
python scripts/download_data.py          # several minutes, UN Comtrade is slow
python scripts/estimate_parameters.py
python scripts/compare_with_paper.py     # every published number next to this code's
```

**To test your own view**, change a number in [config/assumptions.toml](config/assumptions.toml) and run the model again. All the model's inputs are there, tagged with where it comes from.

## Does it match the paper?

Of 259 published numbers, **213 come out the same, 44 are close and 2 differ**. The full list is in [results/comparison_with_paper.md](results/comparison_with_paper.md).

The two that differ are both in the test of the 80% range (Section 11.3). In each, one past year falls on the other side of the line.

**Correction, 25 December 2026.** Building this repository turned up an error in earlier copies of the paper. Figure 24 and the weekly test in Section 11.7 averaged two Indian chip shares together with two market indices, which made the Indian results about half their real size. The paper has been corrected. No conclusion changed. [docs/METHODS.md](docs/METHODS.md#correction-to-the-paper) gives the old and new numbers.

This is a tidied version of the original scripts. Parts of them could be read directly. The rest was rebuilt from the paper and checked against what the original printed, and [docs/METHODS.md](docs/METHODS.md#where-the-settings-come-from) says which is which.

## What to be careful about

- **The scenario odds, political drifts and game payoffs are judgement.** The model shows what follows if they hold. It does not test them.
- **Nothing in 40 years of data looks like 2026.** World chip sales more than doubled in a year.
- **The monthly trade series is short:** 58 months, which leaves 44 observations for the beta.
- **Quote the ranges, not only the middle values.**

## What is in here

| Folder | Contents |
|---|---|
| `config/` | Every assumption, with its source |
| `src/chipscenarios/` | The model, one file for each part of the paper |
| `scripts/` | Run the model, download data, estimate parameters, compare with the paper |
| `results/` | Tables and charts from the last full run |
| `tests/` | Worked examples from the paper and checks on the estimators |

## Data

The raw series are not stored here, because their owners set the terms of use. The download script fetches them from [WSTS](https://www.wsts.org/67/Historical-Billings-Report) (world chip sales), the [IMF through FRED](https://fred.stlouisfed.org/series/PPOILUSDM) (palm oil prices), [UN Comtrade](https://comtradeplus.un.org/) (Malaysia's exports to India) and [Yahoo Finance](https://finance.yahoo.com/) (share prices). Series get revised, so later downloads can differ slightly.

## Author

**Anurag Karmakar**, BA (Honours) History and Political Science with a minor in Economics, CHRIST (Deemed to be University), Bengaluru. [LinkedIn](https://www.linkedin.com/in/anuragkarmakar-5876b7271)

The models and code were built with the help of an AI assistant (Claude). This is academic work and not investment advice. The code is under the [MIT License](LICENSE).
