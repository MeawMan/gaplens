## 1. How every method runs

All gap-filling methods share one wrapper (`gaplens.methods.base`). Understanding it explains behaviour common to every method below.

### 1.1 Contract

A method is a function `fn(series, others, ctx, **params)`. It receives the target series with `NaN` at the gaps, a table of other series (neighbouring stations, gridded products, drivers) on the same time index, and a context object (variable type, target name, station coordinates, catchment areas, seed). It returns the series with the gaps it can fill, optionally with a lower and an upper bound. **Positions a method cannot fill stay `NaN`**, so the next method in a fill cascade can handle them.

> **Observed values are never changed.** After every method, the wrapper restores the original value at every observed step: $\hat y_t = y_t$ if $y_t$ is observed.

### 1.2 Transformation

Streamflow, sediment and discharge are strongly skewed, so for these variables GapLens works on a logarithmic scale by default (`transform = "auto"`):

$$z = \ln\bigl(\max(y,0) + c\bigr), \qquad c = 0.01\,\bar y_{+}$$

where $\bar y_{+}$ is the mean of the strictly positive observed values (or $10^{-3}$ if there are none). The offset $c$ keeps zero values finite. Results are mapped back with

$$y = \max\bigl(e^{z} - c,\;0\bigr).$$

The same transform is applied to the other series passed to the method. Rainfall, temperature, tide and groundwater are not transformed by default. A method can switch the transform off if it handles its own scale (the sediment and rating-curve methods do). A `transform` parameter (`log`, `sqrt` or `none`) overrides the default. For $\sqrt{\ }$ the transform is $z=\sqrt{\max(y,0)}$ and the inverse is $z^2$.

> **Consequence.** A method that is linear in $z$ is a *geometric* (multiplicative) estimator in $y$. Back-transforming the mean of $z$ gives roughly the median of $y$, not its mean, which can bias totals low. The sediment rating methods correct for this explicitly (see [Chapter 8](#8-sediment-concentration-methods)).

### 1.3 Physical bounds

For rainfall, streamflow, sediment and discharge the output is clipped at zero (or at a user-supplied `lower`); an `upper` bound can also be set. Bounds are applied to the estimate and to its interval.

### 1.4 Uncertainty bounds

Methods flagged *uncertainty* return a lower and upper bound, usually

$$\hat y_t \pm 1.96\,\hat\sigma_t.$$

The meaning of $\hat\sigma_t$ differs by method (a Kalman smoother variance, a residual standard deviation, a Gaussian-process predictive deviation, an ensemble spread) and is stated in each entry. These are **not** all calibrated prediction intervals. The comparison step (Chapter 12) evaluates interval coverage where it can.

### 1.5 Requirements (applicability)

Before a method runs, GapLens checks its declared requirements. A method that fails is reported as *not applicable* with the reason, and is skipped.

| Requirement | Test |
|---|---|
| `series` | at least 10 observed values |
| `years>=k` | observed span (including the last step) at least $k$ years |
| `donor` / `neighbors` | at least one *usable donor*: another series (not a gridded product) with at least 30 overlapping observed steps, non-zero variance in the overlap, and Pearson correlation $r \ge 0.2$ with the target |
| `neighbors>=2` | at least two usable donors |
| `stations`, `stations>=2` | as above, excluding products and covariates |
| `coords` | coordinates for the target and all donors |
| `areas` | catchment areas for the target and donors |
| `product` | a gridded or reanalysis series flagged as a product |
| `forcing` | a rainfall series to drive a model |
| `elevation` | station elevations |
| `gaugings` | a stage-discharge gauging table |
| `manual_rating` | a rating set in the Rating-curve editor |
| `driver`, `surrogate`, `pair` | a stage/discharge driver, a surrogate (such as turbidity), or a paired series |

A method is also skipped if it is not designed for the variable (for example a tidal method on rainfall) or if its status is `unavailable` (its optional library is not installed).

### 1.6 Time step

Many methods adapt to the time step. GapLens estimates the number of steps per day, $s = 1\,\mathrm{day} / \mathrm{median}(\Delta t)$: $s = 1$ for daily data, $s = 24$ for hourly data. "Sub-daily" below means $s > 1.5$.

### 1.7 Shared helpers

- **Calendar features**: $\sin(2\pi\,\mathrm{doy}/365.25)$ and $\cos(2\pi\,\mathrm{doy}/365.25)$, where doy is the day of year plus hour/24; for sub-daily data also $\sin(2\pi h/24)$ and $\cos(2\pi h/24)$ with $h$ the hour of day.
- **Gap edges**: for every step, the previous and next observed values and the distances to them in steps. Used by methods that blend towards the gap ends.
- **Fourier design matrix** (used by harmonic regression, ARIMA and the state-space model): columns $1$, optionally $t$ (years since the start), and for $k = 1,\dots,K_y$

$$\sin\!\Bigl(\tfrac{2\pi k\,\mathrm{doy}}{365.25}\Bigr),\quad \cos\!\Bigl(\tfrac{2\pi k\,\mathrm{doy}}{365.25}\Bigr),$$

and for sub-daily data, for $k = 1,\dots,K_d$, $\sin(2\pi k h/24)$ and $\cos(2\pi k h/24)$. Defaults are $K_y = 3$ and $K_d = 2$.
