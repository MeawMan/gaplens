## 3. Time-series models

These methods model the dependence of the series on its own past and future, usually through a state-space representation and the Kalman smoother. Because they use observations on both sides of a gap, the estimate for a missing step is a **smoothed** expectation, $E[y_t \mid \text{all observed data}]$, not a forecast.

### 3.0 Shared machinery: smoothed expectation and fallback

For the three statsmodels methods (`arima_kalman`, `state_space_uc`, `dynreg_arma`) the estimate is the *smoothed forecast* of the observation, with variance given by the smoothed forecast-error variance, so that

$$\hat y_t = E[y_t \mid y_{\text{obs}}],\qquad \hat y_t \pm 1.96\sqrt{\widehat{\mathrm{Var}}_t}.$$

If the smoothed forecasts are not available, or deviate from the observed values by more than half the standard deviation of the series at observed steps (a sign of numerical trouble in a model with no measurement error), GapLens falls back to the **filtered** one-step-ahead forecasts. The filtered estimate uses only the past, so it is a weaker fill.

### 3.1 `arima_kalman` — ARIMA with Kalman smoother

A regression with ARMA errors fitted by maximum likelihood (`SARIMAX`, order $(2,0,1)$ by default):

$$y_t = c + \sum_{k=1}^{K}\bigl[a_k \sin(2\pi k\,\mathrm{doy}/365.25) + b_k \cos(2\pi k\,\mathrm{doy}/365.25)\bigr] + u_t,$$

$$u_t = \phi_1 u_{t-1} + \phi_2 u_{t-2} + \eta_t + \theta_1 \eta_{t-1},\qquad \eta_t \sim N(0,\sigma^2),$$

with $K = 2$ seasonal harmonics (plus two diurnal harmonics for sub-daily data). Missing observations are handled exactly by the Kalman filter, which skips the update step at those times; parameters are estimated from the observed steps only (at most 60 optimiser iterations). The filled value is the smoothed expectation described in §3.0, with its 95 % band. Requires one year. Best for short and medium gaps (G1–G3) in autocorrelated records; in a long gap the estimate decays to the seasonal mean at the rate set by $\phi$.

### 3.2 `state_space_uc` — structural state-space model

An unobserved-components model (Harvey, 1989) with three parts:

$$y_t = \mu_t + \gamma_t + u_t,\qquad \mu_{t+1} = \mu_t + \xi_t,\qquad u_t = \rho\,u_{t-1} + \eta_t,$$

where $\mu_t$ is a stochastic local level (random walk), $\gamma_t$ is a **deterministic** trigonometric seasonal with period $365.25\,s$ steps and two harmonics, and $u_t$ is an AR(1) component. Fitted by maximum likelihood (40 iterations) and smoothed as in §3.0. Needs two years of record; cost is high. Suitable for long records with a slowly drifting level, where the local level absorbs drift that a fixed regression would miss.

### 3.3 `ssa` — singular spectrum analysis

Iterative SSA gap filling (Kondrashov and Ghil, 2006), implemented directly in NumPy.

1. Standardise: $z_t = (y_t - \mu)/\sigma$ using observed values; set $z_t = 0$ at gaps (the mean).
2. Build the $L \times K$ trajectory (Hankel) matrix $\mathbf{M}$ with entries $M_{ij} = z_{i+j}$, $K = n - L + 1$. The window is $L = \min(n/3,\,200)$ for daily data ($192$ for sub-daily), at least 10.
3. Eigen-decompose the lag-covariance matrix $\mathbf{M}\mathbf{M}^\top = \mathbf{U}\,\mathrm{diag}(\lambda)\,\mathbf{U}^\top$ and keep the leading $r$ components that explain 90 % of the variance (at most 40).
4. Reconstruct $\tilde{\mathbf{M}} = \mathbf{U}_r \mathbf{U}_r^\top \mathbf{M}$ and average along anti-diagonals to obtain a series $\tilde z_t$.
5. Replace $z_t$ at the gaps by $\tilde z_t$ (observed steps keep their values). Repeat until the root-mean-square change at the gaps is below $2\times10^{-3}$ or 30 iterations are reached.
6. Rescale: $\hat y_t = \sigma \tilde z_t + \mu$.

SSA captures the dominant oscillations in the record (annual and multi-year cycles) and interpolates them across gaps. It returns no uncertainty band. It works best for G2–G3 gaps in records with strong quasi-periodic structure, and it needs two years.

### 3.4 `gp_local` — Gaussian-process regression in local windows

A separate Gaussian process is fitted around **each gap**. For a gap of length $\ell$ steps, the context window extends $\max(60,\,3\ell)$ steps on each side. Up to 200 observed points in the window are used (evenly subsampled if there are more), standardised to zero mean and unit variance. The kernel is

$$k(t,t') = C\,\exp\!\Bigl(-\tfrac{(t-t')^2}{2\,\lambda^2}\Bigr) + \sigma_n^2\,\delta_{tt'},$$

with the constant $C \in [10^{-2}, 10^{2}]$, length-scale $\lambda \in [1, 2000]$ steps (initial value $\max(5, \ell/2)$) and noise $\sigma_n^2 \in [10^{-5}, 1]$ chosen by maximising the marginal likelihood. The posterior mean fills the gap and the predictive standard deviation gives $\hat y_t \pm 1.96\,\mathrm{sd}$. Windows with fewer than eight observed points are skipped; leftover holes are interpolated linearly. A single stationary smooth kernel gives a smooth reconstruction that reverts to the window mean inside a long gap, with a band that widens accordingly.

### 3.5 `dynreg_arma` — dynamic regression on donors with ARMA errors

Regression on one or two neighbouring stations with ARMA(1,1) errors, again by `SARIMAX`:

$$y_t = c + \sum_{j} \beta_j\,\tilde x_{j,t} + u_t,\qquad u_t = \phi\,u_{t-1} + \eta_t + \theta\,\eta_{t-1}.$$

The donors $x_j$ (at most `max_donors` = 2) are the usable donors (see [§1.5](#15-requirements-applicability)) with the highest correlation with the target, excluding gridded products. Each donor is linearly interpolated across its own gaps and standardised, $\tilde x_j = (x_j - \bar x_j)/s_j$. The estimate is the smoothed expectation of §3.0. Using a donor lets the method reproduce day-to-day variation inside a gap, which the purely univariate models above cannot.

**References.** Harvey, A. C. (1989), *Forecasting, Structural Time Series Models and the Kalman Filter*, Cambridge University Press. Durbin, J. and Koopman, S. J. (2012), *Time Series Analysis by State Space Methods*, 2nd ed., Oxford University Press. Kondrashov, D. and Ghil, M. (2006), Nonlin. Processes Geophys. 13, 151–159. Rasmussen, C. E. and Williams, C. K. I. (2006), *Gaussian Processes for Machine Learning*, MIT Press.
