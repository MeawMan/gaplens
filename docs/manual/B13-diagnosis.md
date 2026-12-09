## 13. Gap diagnosis and mechanism tests

The **Profile** step classifies the gaps into 15 types (G1–G15) with evidence, and probes the **missingness mechanism**. The thresholds below are the defaults of `ProfileConfig`; they were tuned on the benchmark of 22 synthetic cases whose true gap types are known (§13.5).

### 13.1 Preparation

1. **Regularise.** Duplicate timestamps are dropped (first kept), the index is sorted, and the series is reindexed on a regular grid at the median time step. The share of irregular steps is recorded.
2. **Sentinels (G12).** Codes such as −999, −9999, 9999 or ±1e30 are detected and replaced by missing. A value $v$ occurring at least twice is treated as a sentinel if it is in the list of common codes **and** lies outside the range of the remaining data by 25 % of that range (or is negative where negative values are impossible: rainfall, streamflow, sediment, discharge), **or** is far outside the interquartile range (beyond 8 IQR), a round number, isolated (its count at least three times that of values within 10 % of it) and frequent enough ($\ge 3$ and $\ge 0.1$ % of values).
3. **Clipping and stuck values (G11).** Clipping: the maximum (and, except for rainfall and non-negative variables, the minimum) occurs in at least 0.5 % of values, at least 5 times, and at least 5 times as often as the mean count of the next five distinct values. Flat-lining: runs of identical values (non-zero for rainfall, excluding the clipped ceiling) lasting at least 5 days (at least 3 steps).

### 13.2 Gap-type tests

A **run** is a maximal sequence of consecutive missing steps. Runs at the start (*lead*) or end (*trail*) of the record are separate from *interior* runs. A run is **single** (one step), **short** (up to 10 days) or **long** (more than 10 days).

| Code | Name | Test (default thresholds) |
|---|---|---|
| **G1** | isolated points | at least 60 % of interior missing steps are single-step runs (or at least 20 %, if the short-run test fails); at least 3 runs |
| **G2** | short runs | short runs hold at least 15 % of interior missing steps and number at least 3 |
| **G3** | long blocks | long runs hold at least 25 % of interior missing steps, or any run is at least 30 days. In sparse series: sample spacings above $\max(5\times\text{median spacing}, 10\ \text{d})$ |
| **G4** | seasonal windows | the same calendar window is missing in several years (below) |
| **G5** | leading/trailing gaps | a lead or trail gap of at least 2 % of the record (for one series, or for every series) |
| **G6** | monotone dropout | the same, when some but not all series stop early while others continue |
| **G7** | network outage | interior gaps of at least 5 steps with the same start and end (tolerance $\max(1, 5\,\%\text{ of length})$) in at least half the series (at least 2); not if the events recur at the same time of year |
| **G8** | isolated station | one series holds at least 90 % of all missing values while every other has at most 1 % missing (needs $\ge 3$ series; the station at least 1 % missing) |
| **G9** | thin overlap | a gap of at least 10 days could use a donor observed during $\ge 90$ % of the gap, but the best such donor overlaps the series for fewer than 180 days |
| **G10** | extreme-linked missingness | edge or neighbour test below ($\lvert z\rvert \ge 3$) |
| **G11** | clipped / flat-lined values | §13.1 |
| **G12** | sentinel-coded gaps | §13.1 |
| **G13** | accumulated totals | below (rainfall and other additive variables only) |
| **G14** | QC removal | the values are indistinguishable from G10; a hit on either is reported as G10 |
| **G15** | irregular sparse sampling | fewer than 30 % of steps observed and the median observed run at most 2 steps |

#### G4: permutation test for a recurring window

Leading and trailing gaps are ignored. For each calendar day (365) and year, the day is "missing" if more than half its steps are missing, giving a day × year table. The statistic is

$$T = \max_{\text{windows } W}\ \min_{d\in W}\ \bigl(\text{number of years in which day } d \text{ is missing}\bigr),$$

taken over circular windows of at least 15 consecutive days, i.e. the largest number of years in which **every** day of some 15-day window is missing. A recurring window is reported when $T \ge 3$ and the permutation $p$-value is at most 0.01. The null distribution is built by **shifting each year's pattern by a random circular offset** (199 permutations), which keeps the run lengths and destroys the common calendar position; $p = (1 + \#\{T^* \ge T\})/(1 + 199)$. The reported window is the stretch around the best window in which at least $\max(3, \lceil T/2\rceil)$ years are missing. Needs at least four years.

#### G13: accumulated totals

Two tests, for rainfall and other additive variables.

1. **Alone.** After each interior gap, take the next reading. Over at least 15 gaps, compare the proportion of wet readings ($\ge 0.1$ mm) with the overall wet fraction $p_0$ by a one-sided binomial test, and the wet amounts after gaps with the overall wet amounts by a one-sided Mann–Whitney test. G13 requires both $p < 0.001$ (frequency) and $p < 0.01$ (amount): after a gap the reading is wet more often *and* larger than usual, as if it held the total of the missing days.
2. **With neighbours.** Pooled over all series (at least 40 gaps), regress the square-root of the reading after a gap on the square-root of the neighbour mean at that step and on the **sum of the square-roots of the neighbour means over the gap days**:

$$\sqrt{x_{e}} = \beta_0 + \beta_1\sqrt{\bar n_{e}} + \beta_2\sum_{t\in\text{gap}}\sqrt{\bar n_t} + \varepsilon.$$

G13 is reported if $\beta_2 > 0.05$ and its one-sided $t$-test has $p < 0.001$. Square-roots stabilise the skewed rainfall distribution.

#### G10 (and G14): missingness next to extremes

Each value is converted to its **seasonal percentile rank** (rank within its calendar month), so the seasonal cycle does not matter. Under random missingness the rank is uniform on $[0, 1]$ with mean 0.5 and variance $1/12$.

- **Edge test.** For each interior gap, take the mean rank of the values just before and just after (just before only, if the series was flagged G13). With $m$ gaps (at least 5) and mean $\bar q$ of these,

$$z = \frac{\bar q - 0.5}{\sqrt{1/12}\,/\sqrt{m}}.$$

$\lvert z\rvert \ge 3$ reports unusually high or low values beside the gaps.
- **Neighbour test.** The mean rank of the *other* series on the steps where this one is missing; the effective sample size is the number of gap runs (not steps), because gaps are long. Same threshold.

Series with a seasonal window (G4) are skipped, because a recurring window is expected to coincide with a season.

> These tests can **suggest** MNAR. They cannot prove it: missingness that depends on the unobserved value itself leaves no direct trace in the data.

### 13.3 Mechanism diagnosis

Rubin's (1976) taxonomy: **MCAR** (missing completely at random), **MAR** (missingness depends on observed information) and **MNAR** (missingness depends on the missing values). GapLens runs these probes (informational; none proves a mechanism):

- **Gap starts by month** (chi-square). With at least 12 interior gaps, the number of gap starts per month is compared with the number expected from the month lengths. $p < 0.01$ indicates seasonal missingness.
- **MAR classifier.** Logistic regression of the missing indicator on (a) season (sine and cosine of the annual cycle and its first harmonic) and (b) season plus the other series (up to 6, standardised, missing filled with 0), using the cross-validated **area under the ROC curve** (AUC) over five **blocked** (contiguous) folds. AUC 0.5 means no predictability; $\text{AUC}_{\text{season}} \ge 0.65$ indicates seasonal dependence; $\text{AUC}_{\text{season+series}} - \text{AUC}_{\text{season}} \ge 0.08$ indicates dependence on the other series.
- **Little's (1988) MCAR test** with the EM estimate of a multivariate normal (§4.6). For missingness patterns with at least 10 rows,

$$d^2 = \sum_{j}n_j\,(\bar x_{j} - \hat\mu_{j})^{\top}\hat\Sigma_{j}^{-1}(\bar x_{j} - \hat\mu_{j}),\qquad \mathrm{df} = \sum_j p_j - p,$$

compared with $\chi^2_{\mathrm{df}}$ ($p_j$ observed variables in pattern $j$, $p$ the total). Rainfall is square-rooted first. This test assumes serially independent normal data, so serial correlation inflates $d^2$; it is shown for information and does **not** enter the verdict.

**Verdict.** In this order: (1) if G10 was found, "MNAR suspect"; (2) else if the month test, the seasonal AUC, the dependence on other series or a G4 finding applies, "MAR-compatible" with the reason (season, values of other series); (3) else "MCAR-compatible: no dependence ... was found". The verdict is a **diagnosis of what the observed data can show**.

### 13.4 Donors

For every ordered pair of series, GapLens tabulates the number of days with both observed, the correlation $r$ over those days (needs $\ge 30$ days, non-constant), and the share of the target's missing steps in which the donor *is* observed. A donor is **usable** if the overlap is at least 30 days and $r \ge 0.2$ (the `usable_donors` requirement of §1.5). The decorrelation time (the lag at which the autocorrelation first drops below $1/e$ of its lag-0 value, computed on the linearly interpolated series, at most 400 steps) is recorded for each series and compared with the length of each gap.

### 13.5 Validation against known gap types

`diagnosis.py` scores the profiler on 22 synthetic cases built from a known basin by imposing known gap types. A gap type can imply another one legitimately (a 90-day seasonal window is also a long block; a network outage leaves long blocks in every station), so such extra detections count as **explained**; G10 and G14 count as one group. The results are reported as recall of the true gap types, the number of unexplained extra detections per case, and the number of exact cases. Defaults are tuned on these cases, so the numbers describe the benchmark, not an independent test.

**References.** Rubin, D. B. (1976), Biometrika 63, 581–592. Little, R. J. A. (1988), J. Am. Stat. Assoc. 83, 1198–1202. Little, R. J. A. and Rubin, D. B. (2019), *Statistical Analysis with Missing Data*, 3rd ed., Wiley. Good, P. (2005), *Permutation, Parametric and Bootstrap Tests of Hypotheses*, Springer.
