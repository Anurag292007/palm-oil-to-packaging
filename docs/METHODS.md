# Methods

Each part below names the section of the paper it comes from and the file that holds the code.

## 1. Scenario odds: Section 9, `scenarios.py`

Four short-term scenarios (2027 to 2029) lead to four long-term ones (2030 to 2040). The chance of each long-term scenario is a weighted sum over the short-term ones:

$$P(L_j)=\sum_{i=1}^{4}P(S_i)\,P(L_j\mid S_i)$$

For partnership: 0.42 × 0.42 + 0.30 × 0.08 + 0.16 × 0.10 + 0.12 × 0.22 = 24%.

The odds are uncertain themselves, so the code also draws 100,000 alternative sets around them from a Dirichlet distribution.

## 2. The technology-sharing game: Section 8.1, `game.py`

Before 2030 both sides do best by cooperating. After 2030 the payoffs form a prisoner's dilemma. If each side holds a share *s* of the other's payoff, cooperation lasts when both value the future at least this much:

$$\delta^{*}=\frac{1-3s}{2-3s}$$

## 3. Plant delays and ramp-up: Section 10, `plants.py`

Bayes' rule turns a starting belief (6 months late, give or take 8) and four real cases (14, 18, 18 and 12 months) into an estimate of 14 months, give or take 3.

Further delays are drawn from a normal curve and never fall below zero. Output then follows an S-curve, where *t* is years since opening, *D* is years to mature and *u* is peak use:

$$\text{share in use}=u\left(1-e^{-(1.55\,t/D)^{1.6}}\right)$$

The model draws delays, speeds and peaks 100,000 times. It also gives the rate at which India's need for outside packaging shrinks, about 19% a year, which feeds the option model.

## 4. World chip sales: Sections 11.2 and 11.4, `world.py`

The market is calm or turbulent, with a fixed chance of switching each quarter (Hamilton 1989). The state sets the size of the shocks. Half of the paths keep growing by 6.3% a year from today's level, and half drift back toward the 2006–25 trend. In a third of all paths, 2027 starts from the industry's own forecast.

## 5. Palm oil: Section 11.4, `palm.py`

Prices are pulled back to a slowly rising normal level (Schwartz 1997), with a half-life of two years. Volumes move around a trend, and part of each good or bad year carries into the next. There is a 5 to 14% chance each year of a political cut like the one in 2020.

## 6. Trade: Section 11.4, `simulate.py`

$$\ln L_t=\ln L_{2026}+\beta(\ln W_t-\ln W_{2026})+\sum_{k=2027}^{t}(d_k+u_k)$$

*L* is chips and computers going to India, *W* is world chip sales, *d* is the drift set by the scenario and *u* is a yearly shock.

To see what drives the uncertainty, each cause is compared on its own with the ratio of chip trade to palm oil trade (its R²), and the results are scaled to 100%.

## 7. Value at risk: Section 11.5, `risk.py`

The fall in Malaysia's sales in the worst year out of twenty, and the average fall in the years that are worse still.

## 8. The value of waiting: Section 11.6, `options.py`

A government should commit only when a project's worth *V* reaches a multiple of its cost *I* (Dixit and Pindyck 1994):

$$\frac{V^{*}}{I}=\frac{b}{b-1},\qquad b=\frac12-\frac{r-\delta}{\sigma^{2}}+\sqrt{\left(\frac{r-\delta}{\sigma^{2}}-\frac12\right)^{2}+\frac{2r}{\sigma^{2}}}$$

A decision tree handles the version with a deadline. The tests check that tree against the Black-Scholes formula and against a separate simulation.

## 9. Event study: Section 11.7, `events.py`

Excess return is what a share did minus what the market would predict. The market model uses the local index and the previous night's return on American chip shares, fitted on 120 trading days that end about a month before the event.

A second test asks whether Malaysian packagers and Indian chip makers rise and fall together in ordinary weeks, once both stock markets and American chip shares are allowed for.

## 10. Back-tests: Section 11.3, `backtest.py`

Six forecasting rules compete on Malaysia's monthly chip exports to India. Separately, the world chip model is started in each past year, and the code counts how often its 80% range held the truth.

## Where the settings come from

Most inputs are printed in Appendix B of the paper. The rest fall into two groups, tagged in `config/assumptions.toml`.

**`[original]`: read from the original scripts.** The random seed, the growth of the normal palm oil price, and the delays and ramp-up of Jagiroad and Dholera. The forecasting rules, the event study and the scenario tests also follow the original code.

**`[rebuilt]`: chosen so that the original results come out.** These parts of the scripts could not be read. Agreement on the tables they feed is therefore partly by design.

| Setting | Value | Matched to |
|---|---|---|
| Normal palm oil price | US\$965 a tonne | Palm oil values for 2027 to 2040. The 1992–2026 trend line gives US\$998 |
| Palm oil volumes | 15% yearly noise, 60% of which carries into the next year | The same, and Table 12 |
| How firmly the odds are held | Dirichlet concentration of 17 | The ranges of 14–36% and 24–47% |
| Peak use of packaging plants | Most likely 79% | Yearly odds that Jagiroad is half full |
| Chance that Jagiroad falls far short | 6% | The same: the odds never pass 94% |
| Opening dates of the smaller plants | 2026 to 2028 | Yearly packaging totals |
| Second programme | Most likely 25 of 0–70 million units a day | Yearly packaging totals |
| Dholera's peak use and shortfall | 55–92%; 0–50% of normal if it falls short | Yearly wafer output |

## Choices in the estimates

| Step | Choice | What the alternatives give |
|---|---|---|
| Removing seasons from chip sales | Average effect of each quarter | Other methods give 3.1 to 3.2% growth in calm quarters and 0.9 to 1.6% in turbulent ones, against 3.3% and 0.2% |
| Growth window for the beta | Three-month sums from January 2022, compared with a year earlier (44 observations) | Single months give 0.81. Starting in 2021 gives 0.74 to 0.78 |
| Volatility of packaging shares | Equal-weighted basket of the three | The average of the three separate volatilities is 45% |

## Correction to the paper

Copies of the paper made before 25 December 2026 contain an error in Section 11.7. The original script took the average of every column in its table of Indian returns. That table held Kaynes, CG Power, the Nifty 50 and the American chip index, so the two shares made up only half of the average.

| Result | Before | Corrected |
|---|---:|---:|
| Figure 24: Tata and CG plants approved | +3.6% | +7.1% |
| Figure 24: India-Malaysia chip note | +3.5% | +7.1% |
| Figure 24: Nexperia picks Tata | +0.8% | +1.5% |
| Figure 24: US licence rule | −2.2% | −4.4% |
| Weekly link, 2023-24 | 0.38 (p = 0.02) | 0.18 (p = 0.02) |
| Weekly link, 2025-26 | 0.10 (p = 0.62) | 0.04 (p = 0.68) |
| Change between the two periods | p = 0.29 | p = 0.28 |

The other three Indian results in Figure 24 were close to zero and still are. The error bars for the Indian shares are corrected as well. So are a few bars for Malaysian shares, which had been drawn from rounded numbers.

No conclusion changes. One result in 21 still passes the usual 5% threshold, and the results for Malaysian shares are the same.

## Known differences from the paper

**Range test (Section 11.3).** The 80% range holds the truth 80% of the time at one year and 84% at two, against 75% and 79% in the paper. Each gap is one past year. The three- and four-year results match.

## Not included

- Jobs, India's chip demand and Dholera's share of it (Table 8).
- The theory, policy and stakeholder sections, which are arguments and not calculations.
