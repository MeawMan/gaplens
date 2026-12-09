## 2. Temporal methods (the series alone)

These methods use only the target series. They need no neighbours, so they are always available, but they cannot recover information that is absent from the record itself. Notation: $t_a$ and $t_b$ are the nearest observed times before and after a gap, $y_a$ and $y_b$ the values there.

![Several methods on one gap](img/figures/methods-on-gap.png)

*Figure 2.1. Six methods fill the same six-day gap of the temperature example, whose true values are known. Interpolation follows the straight path between the gap edges; the seasonal and neighbour methods add information from outside the gap.*

### 2.1 `locf` — last or next value carried

Forward-fill from the last observation, then back-fill the leading edge:

$$\hat y_t = y_a \quad (\text{or } y_b \text{ if no earlier value exists}).$$

An optional `limit` bounds how many steps are carried. Suitable only for isolated points (G1) or for variables that change slowly and step-wise (a reservoir level). It flattens variability and biases variance low in longer gaps.

### 2.2 `linear` — linear interpolation

Time-weighted linear interpolation between the two nearest observations:

$$\hat y_t = y_a + (y_b - y_a)\,\frac{t - t_a}{t_b - t_a}.$$

Before the first and after the last observation the nearest value is carried. An optional `max_gap` limits the number of steps filled. Linear interpolation is hard to beat for isolated points and very short runs of smooth variables (temperature, water level) and is the default last resort in a cascade. **It is not recommended for rainfall**: it invents light drizzle across dry spells and destroys wet-day frequency. Over long gaps it produces a featureless straight line and underestimates variance.

### 2.3 `pchip` — monotone cubic interpolation

Piecewise cubic Hermite interpolation (Fritsch and Carlson, 1980) through the observed points. Slopes at the knots are chosen so that the interpolant is monotone between observations and never overshoots them. Outside the observed range the nearest value is carried. Better than a plain cubic spline across a gap with a one-sided trend because it cannot overshoot; like all interpolants it fills only what lies between two observations.

### 2.4 `akima` — Akima interpolation (gaps up to 7 days)

Akima (1970) piecewise cubic interpolation, whose local slope is estimated from neighbouring points only, which reduces the wiggling of a global spline. **Gaps longer than `max_gap_days` (default 7 days) are left empty** for the next method, because Akima and spline curves are not bounded by the gap end points and can swing far outside the plausible range over long gaps. Fewer than four observed values: linear interpolation is used.

### 2.5 `spline` — cubic spline (gaps up to 7 days)

Natural cubic spline through the observed points ($S''=0$ at both ends of the record), no extrapolation outside the record (the nearest value is carried). As for Akima, gaps longer than `max_gap_days` (default 7 days) are left for the next method. The recorded USGS example in `examples/` shows the practical effect: a spline limited to short gaps fills fewer values than linear interpolation, so its error must be read together with its coverage (`fill_share`).

### 2.6 `moving_mean`, `moving_median` — moving-window fill

A centred window of $w = \max\bigl(3,\ \mathrm{round}(d \cdot s)\bigr)$ steps, where $d$ is `window_days` (default 7) and $s$ the steps per day. Each missing value is replaced by the mean (or median) of the available values in the window:

$$\hat y_t = \operatorname{mean}\{\,y_u : |u - t| \le w/2,\ y_u\ \text{available}\}.$$

If gaps remain (a gap wider than the window), the window is doubled and the pass repeated, up to eight times, with earlier estimates counting as values in later passes. A final forward/back-fill clears any leftover. Smooths strongly; the median variant is robust to isolated spikes.

### 2.7 `climatology_mean`, `climatology_median` — seasonal climatology

For daily data the climatological value for each day of the year ($d \in 1,\dots,365$; day 366 is merged with 365) is the mean (or median) of the observed values on that day over all years,

$$\bar y_d = \operatorname{mean}\{\,y_t : \mathrm{doy}(t) = d\,\},$$

circularly smoothed over `smooth_days` (default 7) so that the seasonal cycle wraps at the year end. For sub-daily data the key is day of year *and* hour. Missing values are replaced by $\bar y_{d(t)}$ and any remaining holes are linearly interpolated. Requires at least three years. This is the sensible choice for long blocks (G3), seasonal windows (G4) and leading/trailing gaps (G5) when nothing better is available, but it reproduces **no weather**: it returns the typical value for the season, so extremes, wet spells and floods are not recovered and the variance of the filled stretch is far too small.

### 2.8 `harmonic_regression` — Fourier regression

Ordinary least squares of the observed values on the Fourier design matrix of [§1.7](#17-shared-helpers):

$$y_t = \beta_0 + \beta_1 t_{\mathrm{yr}} + \sum_{k=1}^{K_y}\bigl[a_k \sin(2\pi k\,\mathrm{doy}/365.25) + b_k \cos(2\pi k\,\mathrm{doy}/365.25)\bigr] + \varepsilon_t,$$

with $K_y = 3$ and a linear trend by default (and $K_d = 2$ diurnal harmonics for sub-daily data). Missing values are filled with the fitted value $\hat y_t = \mathbf{x}_t^{\top}\hat{\boldsymbol\beta}$. The returned bounds are $\hat y_t \pm 1.96\,\hat\sigma$ where $\hat\sigma$ is the **residual standard deviation over the observed steps**. This is a constant band, not a prediction interval that widens with uncertainty in $\hat{\boldsymbol\beta}$. Requires two years. Like the climatology it carries no weather.

### 2.9 `stl_interp` — seasonal-trend decomposition

Alternates STL decomposition (Cleveland et al., 1990) with residual interpolation:

1. Start from a linearly interpolated series $w$.
2. Fit STL to $w$, giving trend $T$ and seasonal $S$; set $C = T + S$.
3. Compute the residual $r_t = y_t - C_t$ at observed steps; linearly interpolate $r$ across the gaps.
4. Set the gaps of $w$ to $C_t + \tilde r_t$; repeat three times.

The seasonal period is 365 for daily data longer than two years, the number of steps per day for sub-daily data, and $\max(7, n/4)$ otherwise. An optional `tau` damps the interpolated residual with $\exp(-d/\tau)$, with $d$ the distance to the nearest observation. Needs two years. Good for long gaps in strongly seasonal records, where it keeps both the seasonal shape and the local anomaly near the gap ends; far from the ends the estimate relaxes to trend plus season.

**References.** Akima, H. (1970), J. ACM 17(4), 589–602. Fritsch, F. N. and Carlson, R. E. (1980), SIAM J. Numer. Anal. 17(2), 238–246. Cleveland, R. B. et al. (1990), J. Official Stat. 6(1), 3–73.
