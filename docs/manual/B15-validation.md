## 15. Validation, calibration and corrections

The **Validate two series** page and the **Calibrate a built-in model** page use the module `gaplens.calval`. This chapter documents what it computes. It is independent of gap filling: it compares an *observation* with a *simulation* (a model, a satellite product, a second gauge, a rating curve) that you supply.

![Calibration and validation periods of each scheme](img/figures/calval-schemes.png)

*Figure 15.1. The periods used by each cross-validation scheme on a ten-year daily record.*

### 15.1 Alignment

`align()` puts the two series on one regular time axis and looks for three common mistakes.

**Common step.** The common step is the *coarser* of the two median steps. The finer series is resampled to it, by the **mean** (levels, rates) or the **sum** (volumes, totals), as chosen with *Aggregation* on the page. A note records that this happened.

**Time lag.** The cross-correlation
$$r(k) = \operatorname{corr}\big(o_t,\; s_{t+k}\big)$$
is computed for $k = -k_{\max},\dots,k_{\max}$ (positive $k$: the simulation is later). The default $k_{\max}$ is the smaller of $\max(3, 2\,\text{steps per day})$, 72 steps and one tenth of the paired values. A lag $k \neq 0$ is reported when $r(k) - r(0) > 0.02$. The note adds a hint when the shift is a whole number of hours on sub-daily data (a possible time-zone or daylight-saving error) or one day on daily data (a possible day-boundary difference between 09:00 readings and midnight totals). The lag is removed from the simulation only if *Remove a detected lag* is ticked.

**Unit factor.** After any lag correction, the regression slope $b$ of $o$ on $s$ and the median ratio $o/s$ (over $s > 0$) are compared with a table of common factors (×1000, ×0.001, ×86.4, ×0.3048 ft to m, ×0.0283168 ft³/s to m³/s, ×25.4 inch to mm, ×24, ×3600, ×100 and their inverses). A factor is reported only if the correlation is above 0.8, the slope is within 25 % of the factor and the median ratio within 6 %. The median ratio is used as well because noise in the simulation attenuates the slope.

**Datum offset.** If no unit factor fits, the slope is within 0.08 of 1, the correlation is above 0.9 and the intercept exceeds a quarter of the standard deviation of the observations, a constant offset $\overline{o - s}$ is reported (a datum or zero-level mistake).

Fewer than 20 paired values: no check is made.

### 15.2 Validation report

`validate()` scores the pairs on the steps where both series are present. The table has one row per metric with the value, the lower and upper bound of a **block-bootstrap** interval, and a qualitative rating.

**Metrics.** The core set is NSE, KGE, modified KGE (`kge2012`), PBIAS, RSR, RMSE, MAE, bias, Pearson correlation, log-NSE and the non-parametric KGE (`npkge`); definitions are in [Chapter 11](#11-metrics). RSR is $\mathrm{RMSE}/\sigma_o$. The metric groups of the variable's own set are added to the full table (*All metrics*).

**Moving-block bootstrap.** The pairs are resampled in contiguous blocks, which keeps the serial correlation of the errors. The block length is the decorrelation length of the error series $o - s$, the first lag at which its autocorrelation falls below $1/e$, limited to between 5 steps and one tenth of the record. 200 resamples are drawn (seed 0) and the 5 % and 95 % quantiles of each metric are reported (a 90 % interval). Fewer than 30 pairs give no interval.

**Ratings.** The thresholds are held in the dictionary `THRESHOLDS` and can be edited in Python.

| Measure | Rule | very good | good | satisfactory | otherwise |
|---|---|---|---|---|---|
| NSE (2015) | higher is better | $> 0.80$ | $> 0.70$ | $> 0.50$ | unsatisfactory |
| PBIAS (2015) | $\lvert\text{PBIAS}\rvert$ | $< 5$ | $< 10$ | $< 15$ | unsatisfactory |
| RSR (2015) | lower is better | $\le 0.45$ | $\le 0.55$ | $\le 0.70$ | unsatisfactory |
| NSE (2007) | higher is better | $> 0.75$ | $> 0.65$ | $> 0.50$ | unsatisfactory |
| PBIAS (2007) | $\lvert\text{PBIAS}\rvert$ | $< 10$ | $< 15$ | $< 25$ | unsatisfactory |
| RSR (2007) | lower is better | $\le 0.50$ | $\le 0.60$ | $\le 0.70$ | unsatisfactory |

The classes are those of Moriasi et al. (2007; 2015) for streamflow. **KGE** has no standard classes; the bands used (good $> 0.75$, fair $> 0.50$, poor $> -0.41$, below that "worse than the mean of the observations") are indicative only. The value $-0.41$ is the KGE of a simulation equal to the mean of the observations (Knoben et al., 2019).

**Automatic notes.** The report adds a note when the volume ($\beta$ of the KGE) is more than 20 % off, when the correlation exceeds 0.9 while NSE is below 0.5 (right shape, wrong scale or timing: try a linear correction or a lag), and when NSE or KGE is below the mean-of-observations benchmark.

### 15.3 Calibration and validation schemes

`make_splits()` produces pairs of boolean masks. *Warm-up* steps at the start of the record are excluded from both.

| Scheme | Splits | Purpose |
|---|---|---|
| `split_sample` | calibrate on the first half, validate on the second | the classical split-sample test (Klemeš, 1986) |
| `split_sample_swap` | the split-sample test in both directions | removes the dependence on which half is used first |
| `differential` | calibrate on the driest half of the years (by annual mean), validate on the wettest, and the reverse; needs at least four years | tests transfer between climatic conditions |
| `blocked_kfold` | $k = 5$ contiguous blocks, each validated once, the rest calibrates | uses all data; contiguous blocks respect serial correlation |
| `rolling_origin` | four origins starting at 40 % of the record; each calibrates on everything before and validates on the next block | time-series cross-validation; never uses the future |
| `leave_one_year_out` | each calendar year (more than 10 steps) validated once | year-to-year robustness |

### 15.4 Corrections

A correction is learned on calibration pairs and applied to any simulated series. Six are available.

| Name | Form | Parameters |
|---|---|---|
| `none` | $s$ | none |
| `bias_scale` | $\hat o = k\,s$ | $k = \sum o / \sum s$ |
| `bias_shift` | $\hat o = s + d$ | $d = \overline{o - s}$ |
| `linear` | $\hat o = a + b\,s$ | ordinary least squares |
| `power` | $\hat o = a\,s^{b}$ | log-log regression on $o, s > 0$, with $a = \exp(\hat\alpha + \tfrac12\hat\sigma^2)$ |
| `quantile_map` | empirical quantile mapping on 100 quantiles between 0.005 and 0.995 | $\hat o = F_o^{-1}(F_s(s))$ |

The $\tfrac12\hat\sigma^2$ in the power correction is the lognormal back-transformation term, which removes the downward bias of an exponentiated log regression. Beyond the calibration range the quantile map applies the constant ratio of the extreme quantiles, so it never extrapolates a flat line. A correction with fewer than ten pairs is the identity.

**Choosing a correction.** `compare_corrections()` cross-validates every correction with the chosen scheme (default `blocked_kfold`) and reports the mean and the spread of the validation metrics. The row marked *recommended* is the simplest correction within one standard error (Breiman et al., 1984) of the best KGE, with the order *none, bias scale, bias shift, linear, power, quantile map*. This prevents a flexible correction from replacing a scale factor for a gain that cross-validation cannot distinguish from noise. The standard error of folds of a long record is very small, so a *tolerance* in KGE units sets a minimum margin; the band is the larger of the two.

### 15.5 Built-in models

![Rating forms and the moving zero-flow stage](img/figures/rating-forms.png)

*Figure 15.2. Parameters of the rating model: the exponent $n$, the coefficient $C$ and the stage of zero flow $e$.*

| Model | Equation | Parameters (search range) | Input |
|---|---|---|---|
| power-law rating | $Q = a\,(h - h_0)^b$ | $a$ (0.001–10 000, log scale), $b$ (0.5–4), $h_0$ (below the lowest stage) | stage |
| linear reservoir | $S_t = S_{t-1} + cP_t,\; q_t = S_t/K,\; S_t \leftarrow S_t - q_t,\; Q_t = \text{scale}\cdot q_t$ | $K$ (1–300 steps), $c$ (0.01–1.5), scale (0.001–10 000) | rainfall |
| GR4J | Perrin et al. (2003) rainfall–runoff model with a volume scale, so the output is in m³/s | $x_1$ (20–1500), $x_2$ ($-4$ to 4), $x_3$ (10–400), $x_4$ (0.6–4), scale (0.01–1000) | rainfall and evaporation |

Parameters marked *log scale* are searched on a $\log_{10}$ axis. For the power-law rating $h_0$ is bounded above by the lowest stage minus a small amount, so the base of the curve is below the observed stages.

### 15.6 Objective functions and optimisers

**Objectives.** `nse`, `kge`, `kge2012`, `log_nse`, `npkge` (maximised), `rmse`, `mae` (minimised) and `nse_logmix`,
$$J = \tfrac12\,\mathrm{NSE} + \tfrac12\,\mathrm{NSE}_{\ln},$$
which balances high and low flows. A run that fails, or returns a non-finite value, receives a very poor score instead of stopping the search.

**Optimisers.** All three work within the bounds and stop after about *Runs* model evaluations (default 1200).

- **Differential evolution** (`de`), the default: a population of 8–15 candidates per parameter dimension that recombine and mutate; robust and needs no starting point.
- **Shuffled complex evolution** (`sce`, SCE-UA; Duan et al., 1992): complexes of $2n+1$ points evolve by reflecting the worst point through the centroid (with contraction and random replacement) and are shuffled between rounds.
- **Latin hypercube + simplex** (`lhs`): 70 % of the runs sample the space with a Latin hypercube; the best point starts a Nelder–Mead simplex with the remaining runs.

**Equifinality.** Every evaluation is recorded. The best 5 % of them (at least five) are the *behavioural set*. For each parameter the **spread** is
$$\text{spread}_j = \frac{q_{0.9}(\theta_j) - q_{0.1}(\theta_j)}{\theta_j^{\max} - \theta_j^{\min}},$$
computed on the search axis (log for log-scaled parameters). A spread near 1 means almost any value of that parameter fits about as well: the parameter is poorly identified.

### 15.7 The whole cycle and its warnings

`run_calval()` calibrates on the calibration period of each split, scores the result on both periods, and adds warnings:

| Condition | Warning |
|---|---|
| KGE falls by more than 0.2 from calibration to validation | the parameters do not transfer to this period |
| $\lvert\text{PBIAS}\rvert > 25\ \%$ on validation | the validation volume is far off |
| the spread of any parameter exceeds 0.5 | many parameter sets fit almost equally well; the single best set is not reliable |

A final fit on all steps after the warm-up gives the reported parameters, the simulated series and the final metrics with their intervals.

**What this does not show.** Validation on a period of your own record does not prove that a model is correct, only that it is not over-fitted to the periods used. A high score with a wide equifinality spread means the *predictions* are stable while the *parameters* are not; do not interpret the parameters physically.
