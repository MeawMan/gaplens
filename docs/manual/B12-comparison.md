## 12. Hold-out comparison and ranking

No method is best everywhere. The **Compare** step tests every applicable method on **your own data**: observed values are hidden, each method fills them, and the filled values are scored against the truth that is still known ([Chapter 11](#11-metrics)). Real gaps are never scored, because their truth is unknown.

### 12.1 Which methods run

Each method's requirement checks ([§1.5](#15-requirements-applicability)) are applied first. When no methods are named, every applicable method of cost *low* or *medium* runs; methods of cost *high* run only when named. A method whose requirements are not met (no usable donor, too few observations, missing driver or gaugings, an optional library that is not installed) is **skipped**, and the reason is listed. A method that fails during a test is recorded as an error and does not stop the comparison.

### 12.2 Hold-out designs

A repetition hides a set of blocks of observed values. Several repetitions with different random placements (default 5 in the library, 4 in the app) give bootstrap intervals. Blocks are separated by a margin of one free step.

| Design | What is hidden | Used when |
|---|---|---|
| `ladder` | blocks of 1, 3, 7, 30 and 90 steps; about 10 % of the observed values in total, shared equally among the lengths | default for ordinary series |
| `match` | blocks drawn at random from the **lengths of your real interior gaps**, until 10 % of the observed values are hidden | to test on the gap lengths you actually have |
| `mnar_upper` | the ladder, but block positions are drawn with probability $\propto e^{8\,p}$, where $p$ is the highest percentile rank in the block | to test missingness that favours high values (MNAR; the placement is an *assumed* mechanism) |
| `sample` | **single observed values**: 25 % of the observed samples (at least 3, always leaving at least 8) | sparse, isolated observations (G15) |
| `auto` | `sample` if fewer than 30 % of the steps are observed and the median observed run is at most 2 steps; otherwise `ladder` | default |

Long blocks are placed first because they are hardest to fit. Leading and trailing gaps are excluded when taking real gap lengths, since they cannot be reproduced inside the record. Hidden blocks are scored **per length class** as well as overall, so the table shows how each method degrades with gap length.

### 12.3 Methods that leave values empty

A method may leave some hidden values unfilled (for example a rating curve where the driver is missing, or a spline limited to short gaps). Those values are scored as they would be in a **fill cascade**, by linear interpolation of the filled series (with the variable's transform and bounds). The share of hidden values the method filled by itself is reported as `fill.share` and as `fill_share` in the ranking. A method with a low fill share is judged mostly by the fallback, so read its score with care.

### 12.4 Ranking

For one preset, the ranking proceeds in three steps from the table of mean metrics (method × metric).

1. **Losses.** Each ranked metric is converted to a loss (§11, *Direction*).
2. **Rank within each metric.** Methods are ranked by loss, 1 = best, ties averaged (NaN values stay unranked).
3. **Group rank.** The ranks of the metrics inside a group are averaged. The **weighted rank** of a method is

$$R_m = \frac{\sum_{g} w_g\,\bar r_{m,g}}{\sum_{g:\,\bar r_{m,g}\ \text{finite}} w_g},$$

where $\bar r_{m,g}$ is the mean rank of method $m$ in group $g$ and $w_g$ is the preset weight of group $g$ (groups not in the preset are ignored). A smaller $R_m$ is better. Rank-based aggregation avoids mixing metrics with different units and is robust to a single outlying value, but it ignores **how much** better one method is than another; look at the metric tables for that.

#### Use-case presets

Weights of the metric groups (groups absent from a preset get weight 0):

| Preset | Weights |
|---|---|
| `balanced` | pointwise 1, efficiency 1, correlation 0.5, distribution 1, extremes 1, volume 1, occurrence 1, spells 0.5, temporal 0.5, trend 0.5, signatures 0.5, extrapolation 0.5, load 1, tidal 1, constituents 0.5 |
| `flood_frequency` | extremes 3, distribution 2, efficiency 1, pointwise 0.5 |
| `water_balance` | volume 3, pointwise 2, efficiency 1, distribution 0.5 |
| `drought` | occurrence 2, spells 2, extremes 2, distribution 2, volume 1 |
| `climate_trend` | trend 3, temporal 2, distribution 1, pointwise 1 |
| `model_calibration` | efficiency 3, signatures 2, distribution 1, volume 1, temporal 1 |
| `sediment_load` | load 3, volume 2, pointwise 1, distribution 1, efficiency 1, extrapolation 1 |
| `tidal` | tidal 3, constituents 2, pointwise 2, extremes 1, temporal 1, efficiency 1 |
| `rating_use` | extrapolation 2, pointwise 2, volume 2, efficiency 1, distribution 1, extremes 1 |

Different uses of a record reward different qualities: a method that minimises RMSE (smooth, mean-like) is a poor choice for flood frequency, which needs realistic extremes. Changing the preset re-ranks the **same** test results; nothing is recomputed.

### 12.5 Uncertainty of the ranking

For a chosen metric, the **bootstrap interval** of a method's mean over the repetitions is computed by resampling the repetition values with replacement (500 resamples) and taking the 2.5 and 97.5 % quantiles. With few repetitions the interval is wide or degenerate; when intervals of two methods overlap, the data do not support a clear difference between them. The number of repetitions is the main control on this.

### 12.6 Limits of the hold-out test

- The test is only as representative as the hidden blocks. A design that does not resemble the real gaps (for example hiding random blocks when the real gaps are all at flood peaks) will favour the wrong method. Use `match`, and `mnar_upper` if the mechanism check suggests MNAR.
- A hold-out test can only hide values that exist. Methods are never tested on stretches that are already missing.
- Scores are estimates from a limited number of hidden values; differences smaller than the bootstrap interval are not meaningful.

**References.** Moritz, S. and Bartz-Beielstein, T. (2017), R Journal 9(1), 207–218 (hold-out evaluation of imputation). Efron, B. and Tibshirani, R. (1993), *An Introduction to the Bootstrap*, Chapman & Hall.
