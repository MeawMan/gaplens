## 11. Metrics

The comparison step ([Chapter 12](#12-hold-out-comparison-and-ranking)) scores every method by hiding observed values, filling them, and comparing the filled values $s_i$ with the hidden truth $o_i$. Metrics come in **groups**. A metric is named `group.metric` (for example `pointwise.rmse`).

**Scope.** *Hidden-scope* groups judge only the hidden steps (the filled values). *Full-scope* groups judge the whole record after filling, with the truth record as reference, so they measure what filling does to statistics of the series (trend, persistence, signatures). Pairs with a non-finite truth or fill are never scored.

**Direction.** For ranking, each metric is turned into a **loss** (smaller is better):

| Direction | Meaning | Loss |
|---|---|---|
| `min` | smaller is better | $x$ |
| `zero` | signed error, best at 0 | $\lvert x\rvert$ |
| `one` | ratio, best at 1 | $\lvert x - 1\rvert$ |
| `max` | larger is better | $-x$ |

Metrics with no direction are reported but not ranked. Below, $n$ is the number of scored steps, $\bar o$ the mean of the truth, and $\sigma_o$ its standard deviation.

### 11.1 Hidden-scope groups

**`pointwise`**

$$\mathrm{RMSE} = \sqrt{\tfrac1n\sum(s_i - o_i)^2},\quad \mathrm{MAE} = \tfrac1n\sum|s_i - o_i|,\quad \mathrm{bias} = \tfrac1n\sum(s_i - o_i),$$

$$\mathrm{PBIAS} = 100\,\frac{\sum(s_i - o_i)}{\sum o_i},\quad \mathrm{NRMSE} = \frac{\mathrm{RMSE}}{\max o - \min o},$$

$$\max\text{-error} = \max|s_i - o_i|.$$

**`efficiency`**

$$\mathrm{NSE} = 1 - \frac{\sum(s_i - o_i)^2}{\sum(o_i - \bar o)^2}\qquad(\text{Nash and Sutcliffe, 1970}).$$

The **Kling–Gupta efficiency** combines correlation $r$, a variability ratio $\alpha$ and a bias ratio $\beta$:

$$\mathrm{KGE} = 1 - \sqrt{(r-1)^2 + (\alpha-1)^2 + (\beta-1)^2},\quad \beta = \frac{\bar s}{\bar o},$$

with $\alpha = \sigma_s/\sigma_o$ in the original form (Gupta et al., 2009; `kge`, `kge_r`, `kge_alpha`, `kge_beta`) and $\alpha = (\sigma_s/\bar s)/(\sigma_o/\bar o)$, the ratio of coefficients of variation, in the 2012 form (`kge2012`, `kge2012_gamma`; Kling et al., 2012). The **non-parametric KGE** (`npkge`; Pool et al., 2018) uses Spearman's $\rho$ for $r$ and replaces $\alpha$ by $1 - \tfrac12\sum_k |\hat f^s_k - \hat f^o_k|$, the difference of the normalised, sorted values (flow-duration curves). Willmott's index of agreement,

$$d = 1 - \frac{\sum(s_i - o_i)^2}{\sum\bigl(|s_i - \bar o| + |o_i - \bar o|\bigr)^2},$$

and **log-NSE** (`log_nse`), the NSE of $\ln(x + \epsilon)$ with $\epsilon = 0.01\,\bar o$, which weights low values, complete the group. Log-NSE is undefined if any value is negative.

**`correlation`**: Pearson, Spearman and Kendall coefficients between $s$ and $o$ (need at least four pairs with non-constant values).

**`distribution`**: the Kolmogorov–Smirnov statistic `ks`; the **quantile errors** $\bigl(Q_p(s) - Q_p(o)\bigr)/\sigma_o$ at $p = 0.05, 0.25, 0.5, 0.75, 0.95, 0.99$; the flow-duration-curve volume biases (percent, on values sorted in decreasing order) `fhv` (top 2 %), `fmv` (the 20–70 % exceedance segment) and `flv` (the lowest 30 %); the variance ratio $\sigma^2_s/\sigma^2_o$; and the difference of skewness. A good filling method keeps the distribution, not just the mean.

**`extremes`**: the peak error $(\max s - \max o)/|\max o|$ and the minimum error. When the hidden values form contiguous blocks, for each block of at least two steps with a positive peak: the relative **block peak error** $(\max s_b - \max o_b)/\max o_b$, its absolute value, and the **peak timing error** (absolute difference of the step index of the block maxima), averaged over blocks. If a high-flow threshold exists (default: the 95 % quantile of the truth), the error in the number of steps exceeding it.

**`volume`**: total volume error $100\,(\sum s - \sum o)/|\sum o|$ (`total_err_pct`).

**`occurrence`** *(rainfall only)*: with wet-day threshold $\theta$ (default 0.1 mm), a contingency table of hits $H$, misses $M$, false alarms $F$ and correct negatives $N$ gives the probability of detection $H/(H+M)$, false-alarm ratio $F/(H+F)$, critical success index $H/(H+M+F)$ and the Heidke skill score

$$\mathrm{HSS} = \frac{2(HN - MF)}{(H+M)(M+N) + (H+F)(F+N)},$$

together with the error of wet-day frequency and of mean wet-day amount.

**`probabilistic`**: for methods that return an interval $[lo, hi]$ ([§1.4](#14-uncertainty-bounds)): the **coverage** (share of hidden truths inside the interval; compare with the nominal level) and the mean interval width. Added automatically when the method returns an interval.

**`extrapolation`**: needs a driver (stage, discharge). With the driver range $[h_{\min}, h_{\max}]$ covered by the calibration data (the gaugings if supplied, else the observed pairs), steps outside the range are "outside". Reports the share outside and, for inside and outside separately, RMSE and PBIAS (at least three steps each). Reveals rating-curve extrapolation errors that an overall RMSE would hide.

**`load`** *(sediment)*: the mass load per step is $L = k\,C\,Q$ with $k = 0.0864\,\Delta t$ (t/day for $C$ in mg/L and $Q$ in m³/s, $\Delta t$ the step in days). Reports the total load error in percent and the RMSE of load.

**`tidal`** *(tide)*: on hidden blocks that span at least 1.1 tidal cycles (12.42 h), peaks of the truth are located (prominence at least 5 % of the block range, spaced at least half a cycle) and the filled series is searched within ±0.25 cycle for its own extremum. Reports the mean absolute and signed error of **high-water and low-water height**, the mean absolute timing error in hours, and the error of the **daily tidal range** (peak-to-peak over 24.84 h windows).

### 11.2 Full-scope groups

These compare the whole record after filling with the truth record and need enough data.

**`temporal`**: the variance ratio of the whole record, and the error of the autocorrelation at lags 1, 2, 3 and 7 steps, $\hat\rho_k(\text{filled}) - \hat\rho_k(\text{truth})$. Interpolation tends to raise autocorrelation and lower variance.

**`trend`** (needs at least six years): the Sen slope difference of annual means, the Mann–Kendall $\tau$ difference, and the annual variance ratio. The **Sen slope** is the median of $(y_j - y_i)/(j - i)$ over all pairs (Sen, 1968). These show whether filling manufactures or hides a trend.

**`signatures`** (streamflow and similar; needs at least 100 values): difference of the **baseflow index** from the Lyne–Hollick filter (Lyne and Hollick, 1979; $\alpha = 0.925$, three passes), the relative difference of the **Richards–Baker flashiness**, $\sum|Q_t - Q_{t-1}|/\sum Q_t$ (Baker et al., 2004), and the difference of the flow-duration-curve mid-slope, $\ln Q_{33} - \ln Q_{66}$.

**`spells`** *(rainfall)*: the error of mean wet-spell and dry-spell length and of wet-day frequency over the whole record.

**`constituents`** *(tide; needs 15 days)*: M2, S2, N2, K1 and O1 are fitted by least squares to the truth and to the filled record; reports the amplitude and phase errors (degrees, wrapped to ±180°). Shows whether the filled record keeps the tide.

### 11.3 Default groups by variable

| Variable | Groups |
|---|---|
| rainfall | pointwise, efficiency, correlation, distribution, extremes, volume, occurrence, spells, temporal, trend |
| streamflow | pointwise, efficiency, correlation, distribution, extremes, volume, temporal, trend, signatures |
| all others | pointwise, efficiency, correlation, distribution, extremes, volume, temporal, trend |

Added automatically: `extrapolation` when a driver is set, `load` for sediment with a driver, `tidal` and `constituents` for tide. `occurrence` and `spells` are removed for variables other than rainfall.

**References.** Nash, J. E. and Sutcliffe, J. V. (1970), J. Hydrol. 10, 282–290. Gupta, H. V. et al. (2009), J. Hydrol. 377, 80–91. Kling, H., Fuchs, M. and Paulin, M. (2012), J. Hydrol. 424–425, 264–277. Pool, S., Vis, M. and Seibert, J. (2018), Hydrol. Sci. J. 63, 1941–1953. Willmott, C. J. (1981), Phys. Geogr. 2, 184–194. Sen, P. K. (1968), J. Am. Stat. Assoc. 63, 1379–1389. Lyne, V. and Hollick, M. (1979), Hydrology and Water Resources Symposium. Baker, D. B. et al. (2004), J. Am. Water Resour. Assoc. 40, 503–522. Heidke, P. (1926), Geogr. Ann. 8, 301–349.
