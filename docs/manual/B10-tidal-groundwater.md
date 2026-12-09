## 10. Tidal and groundwater methods

Both families use the same idea: **model the predictable part, then fill the remainder separately** and bridge it between the gap edges with an autoregressive residual.

### 10.1 The AR(1) residual bridge

Let $r_t = y_t - \hat m_t$ be the residual of the observed data from the model $\hat m_t$. Estimate the lag-1 autocorrelation $\phi$ of $r$ over the observed steps (clipped to $[0, 0.9995]$; $0.9$ if fewer than 50 pairs exist). For a missing step $t$ that is $d_p$ steps after the last observed residual $r_p$ and $d_n$ steps before the next one $r_n$, the conditional mean of an AR(1) process is

$$\hat r_t = \frac{\phi^{d_p}\bigl(1 - \phi^{2 d_n}\bigr)\,r_p + \phi^{d_n}\bigl(1 - \phi^{2 d_p}\bigr)\,r_n}{1 - \phi^{2(d_p + d_n)}}.$$

At the ends of the record, where only one neighbour exists, $\hat r_t = \phi^{d}\,r$. The filled value is $\hat y_t = \hat m_t + \hat r_t$. The residual is thus anchored to the observations at both ends of a gap and decays towards the model inside it, at a rate set by $\phi$. In a very long gap the estimate reduces to the model alone (the bridge "fades to zero").

![The AR(1) residual bridge](img/figures/ar1-bridge.png)

*Figure 10.1. A synthetic tide with a 60-hour gap. Top: the tide-only fill and the tide plus AR(1) bridge against the hidden truth. Bottom: the non-tidal residual; the bridge is anchored at both edges of the gap and fades towards zero inside it.*

### 10.2 Tidal methods

A tidal water-level record is a mean level, a tide made of harmonic constituents, and a **non-tidal residual** (surge, river flow, seasonal level). Time is taken from the index, so any time step works; the methods need at least 48 observed hours.

#### Harmonic model

$$y(t) = z_0 + \sum_{k=1}^{K} f_k(t)\bigl[A_k\cos(\sigma_k t + u_k(t)) + B_k\sin(\sigma_k t + u_k(t))\bigr] + \varepsilon(t),$$

with $t$ in hours since the first time step, $\sigma_k$ the constituent speed in degrees per hour (M2 = 28.984, S2 = 30.000, N2 = 28.440, K1 = 15.041, O1 = 13.943, and so on), and $A_k$, $B_k$ fitted by ordinary least squares (with a tiny ridge, $10^{-8}$, for conditioning). The amplitude and phase of a constituent are $\sqrt{A_k^2 + B_k^2}$ and $\operatorname{atan2}(B_k, A_k)$; the standard error of $A_k, B_k$ gives a 95 % interval on the amplitude.

**Nodal corrections.** The lunar node (period 18.6 years) modulates some constituents. With the node longitude $N = 125.04452^\circ - 0.05295377\,d$ ($d$ in days since 2000-01-01 12:00), the amplitude factor $f$ and phase correction $u$ are, for example,

| Constituents | $f$ | $u$ |
|---|---|---|
| M2, N2, μ2, ν2, 2N2, L2 | $1.0004 - 0.0373\cos N$ | $-2.14^\circ\sin N$ |
| K1 | $1.006 + 0.115\cos N$ | $-8.86^\circ\sin N$ |
| O1, Q1, J1, 2Q1 | $1.009 + 0.187\cos N$ | $10.80^\circ\sin N$ |
| K2 | $1.024 + 0.286\cos N$ | $-17.74^\circ\sin N$ |
| M4 | $f_{\mathrm{M2}}^{\,2}$ | $2u_{\mathrm{M2}}$ |
| MS4, MN4 | as M2 | as M2 |

All other constituents have $f = 1$, $u = 0$. These are low-order approximations of the standard nodal corrections.

**Choosing the constituents (Rayleigh criterion).** Two constituents with speeds differing by $\Delta\sigma$ (degrees per hour) can be separated only if the record is longer than their beat period, $360/\Delta\sigma$ hours. Starting from the priority list M2, S2, N2, K1, O1, M4, K2, P1, Q1, MS4, MN4, 2N2, MU2, NU2, L2, T2, J1, OO1, M6, S4, Mf, Mm, MSf, Sa, Ssa, GapLens keeps a constituent if the **observed hours** (number of valid steps × step length) are at least $360/\Delta\sigma_{\min}$, where $\Delta\sigma_{\min}$ is the smallest separation from any constituent already kept *and from zero* (the mean level). Constituents whose speed exceeds 90 % of the Nyquist speed ($180^\circ/\Delta t$ hours) are dropped. The Rayleigh table (which constituents are used, which are dropped and why, and how many days each would need) is shown with the results.

#### `tide_harmonic` — harmonic analysis, tide only

Fits the model above and fills the gap with the predicted tide $\hat m_t$. **The non-tidal residual is not filled**, so surges and river effects inside the gap are missed.

#### `tide_harmonic_ar` — harmonic tide plus AR(1) bridge

The same tide with the residual bridged as in §10.1. The residual fades to zero in long gaps, so for gaps longer than the residual's memory (days) the fill is effectively the pure tide.

#### `tide_harmonic_nonodal` — without nodal corrections

As above with $f = 1$, $u = 0$ for all constituents. Appropriate for short records (a year or less), where the nodal modulation cannot be separated from other effects, and as a check on how much the corrections matter.

#### `tide_harmonic_river` — non-stationary harmonics with river discharge

For tidal rivers and estuaries where freshwater discharge $Q$ raises the mean level and damps the tide. With normalised discharge $q = \min(Q/Q_{\max}, 1.5)$, the model adds a mean-level response and modulates the main constituents,

$$y(t) = z_0 + \beta_1 q + \beta_2 q^2 + \sum_{k} f_k\bigl[(A_k + C_k q)\cos\theta_k + (B_k + D_k q)\sin\theta_k\bigr] + \varepsilon,$$

$$\theta_k = \sigma_k t + u_k,$$

where only the constituents M2, S2, N2, K2, M4, MS4, K1 and O1 that were retained are given a discharge-dependent amplitude ($C_k$, $D_k$). The AR(1) bridge is applied to the residual. Needs discharge across the gap, has more parameters and costs more; it is the method of choice where the river signal is strong (gap types T3, T5).

#### `tide_utide` — UTide

Calls the UTide package (Codiga, 2011) with automatic constituent selection and the AR(1) bridge; needs the latitude. Listed as unavailable when the package is not installed.

### 10.3 Groundwater methods

Groundwater head responds slowly to recharge. These methods predict the head from the rainfall series (named as the `driver`), then bridge the residual as in §10.1. They need rainfall **across the gap** and at least two years and 60 observations.

#### `gw_exp_response` — exponential recharge response

A transfer-function–noise model with an exponential response function fitted by grid search (own implementation, in the spirit of Pastas; von Asmuth et al., 2002). The recharge signal is the rainfall above a threshold $\vartheta$, passed through a first-order low-pass filter with time constant $\tau$,

$$x_t = a\,x_{t-1} + (1 - a)\max(P_t - \vartheta,\,0),\qquad a = e^{-1/(\tau s)},$$

where $s$ is steps per day. Head is regressed on a trend and $x$,

$$y_t = \beta_0 + \beta_1 t + \beta_2 x_t + r_t.$$

$\tau$ is searched over {10, 20, 40, 60, 90, 140, 220} days and $\vartheta$ over {0, 3, 6, 10, 15} mm per step; the pair with the smallest sum of squared errors on the observed head is kept. The residual is bridged (§10.1). Good for slowly responding aquifers with long memory.

#### `gw_distributed_lag` — distributed-lag regression

A linear regression on rainfall averaged over trailing windows of 7, 30, 90, 180 and 365 days, plus a linear trend,

$$y_t = \beta_0 + \sum_{w}\beta_w\,\bar P_{t,w} + \beta_T\,t + r_t,\qquad \bar P_{t,w} = \frac{1}{w}\sum_{u=t-w+1}^{t} P_u,$$

with the features standardised and the coefficients estimated by ridge regression ($\alpha = 1$). The weights on different windows approximate an arbitrary smooth response. Linear response only.

#### `gw_seasonal_ar` — seasonal harmonics plus trend

Ignores the rainfall driver: $y_t = \beta_0 + \beta_1 t + \beta_2\sin(2\pi\,\mathrm{doy}/365.25) + \beta_3\cos(2\pi\,\mathrm{doy}/365.25) + r_t$, with the residual bridged. The baseline against which the rainfall-driven models should be compared.

#### `gw_pastas` — Pastas

Uses the Pastas package (Collenteur et al., 2019) with an exponential response function and the AR(1) bridge; listed as unavailable when Pastas is not installed. The browser version loads Pastas 1.5.0 and replaces its optional speed-up library `numba`, which Pyodide does not provide, with a pass-through stand-in; the results are the same, only slower.

**References.** Codiga, D. L. (2011), Univ. Rhode Island Tech. Rep. 2011-01. Pawlowicz, R., Beardsley, B. and Lentz, S. (2002), Comput. Geosci. 28, 929–937. von Asmuth, J. R., Bierkens, M. F. P. and Maas, K. (2002), Water Resour. Res. 38(12). Collenteur, R. A. et al. (2019), Groundwater 57(6), 877–885.
