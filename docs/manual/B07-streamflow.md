## 7. Streamflow and water-level methods

For streamflow the default transform is logarithmic ([§1.2](#12-transformation)), so "linear" relations below act on $\ln Q$ unless the method sets `transform = "none"` (the DAR, recession and GR4J methods do). The donor-based methods accept the same donor definition as Chapter 4.

### 7.1 Donor transfer

#### `flow_dar` — drainage-area ratio

Scales a donor gauge's flow by the ratio of catchment areas (the target's area $A_0$ over the donor's $A_j$),

$$\hat Q_t = \left(\frac{A_0}{A_j}\right)^{b} Q_{j,t},\qquad b = 1.$$

Donors are tried in descending order of correlation and each fills what the previous ones left. It needs the catchment areas (`area_km2` in the station table). With `fit_scale` the area ratio is corrected by the ratio of long-term means over the overlap. Reasonable for neighbouring, similar catchments; it assumes equal specific discharge, so it fails where rainfall, geology or regulation differ.

#### `lagged_regression` — regression with optimal lags

Finds, for each donor, the lag $L \in [-L_{\max}, L_{\max}]$ (default 7 days) that maximises its correlation with the target, shifts the donor accordingly, and then applies the donor regression of [§4.4](#44-linear_regression-and-linear_regression_resid--regression-on-donors) with up to two donors. This accounts for travel time between gauges. A positive lag means the donor *leads* the target (an upstream gauge). The residual option of §4.4 is available.

#### `flow_move` — maintenance of variance extension (MOVE.1)

Hirsch (1982) record extension. A regression minimises error but shrinks variance, so extended records are too smooth; MOVE.1 instead *matches the mean and variance* of the target over the overlap:

$$\hat y_t = \bar y + \frac{s_y}{s_x}\,(x_t - \bar x),$$

where $\bar x, s_x$ and $\bar y, s_y$ are the overlap means and standard deviations (on the log scale for flow, with the donor lagged by up to 3 days). Donors are applied in descending order of correlation. Compared with regression it reproduces the variance of the record and the flow-duration curve better, at the price of a larger point-wise error.

#### `flow_fdc_transfer` — flow-duration-curve transfer

Equal-percentile (quantile-to-quantile) transfer: the donor's flow at a given exceedance probability is replaced by the target's flow at the same probability. From the paired overlap (at least 50 steps, donor lagged by up to 3 days) compute 201 quantiles of each series:

$$\hat y_t = F_y^{-1}\bigl(F_x(x_t)\bigr),$$

by linear interpolation between quantile pairs. It preserves the target's flow-duration curve exactly on the overlap and is invariant to monotone transforms, but it uses only the *rank* of the donor flow, not its amount.

#### `flow_lagged_routing` — lagged routing from an upstream gauge

The same lagged regression, restricted to **non-negative lags** (the donor must lead) and a single donor, over up to 7 days:

$$\hat y_t = \beta_0 + \beta_1\,x_{t - L},\qquad L \ge 0.$$

A simple stand-in for hydrological routing between an upstream and a downstream gauge.

### 7.2 Single-series flow methods

#### `flow_recession` — master recession curve fill

Fills a gap with the *recession* a catchment shows when there is no new input. Uses the series alone (needs two years and at least 30 recession pairs; no transform).

1. Estimate the daily recession factor $k$ as the median of $Q_t/Q_{t-1}$ over steps where flow falls ($0 < Q_t < Q_{t-1}$), clipped to $[0.5, 0.999]$, and a base flow $Q_b$ as the 5 % quantile of the record.
2. For a gap of $L$ steps starting after the last observed flow $Q_s$, the recession curve is

$$\hat Q_t = \max\bigl(Q_b,\ Q_s\,k^{\,t}\bigr),\qquad t = 1,\dots,L.$$

3. If a flow $Q_e$ is also observed after the gap, bend the curve in log space so that it meets $Q_e$ at $t = L+1$:

$$\ln \hat Q_t = \ln\bigl[\max(Q_b, Q_s k^{\,t})\bigr] + \frac{t}{L+1}\Bigl(\ln Q_e - \ln\bigl[\max(Q_b, Q_s k^{\,L+1})\bigr]\Bigr).$$

A gap with only a later observation is filled with the constant $Q_e$.

The method has **no information about rain events inside the gap**. It therefore never produces a rise, and it is appropriate only for short gaps in a recession (low-flow season) and for gaps filled by the bend towards $Q_e$. It systematically misses floods.

#### `flow_seasonal_percentile` — seasonal flow percentile

For each day of the year $d$, take all observed flows within $\pm w/2$ days of $d$ (window $w$ = 15 days, circular over the year) from all years, and use their $q$-quantile ($q = 0.5$, the median, by default):

$$\hat Q_d = \mathrm{quantile}_q\{\,Q_u : |\mathrm{doy}(u) - d|_{\mathrm{circ}} \le w/2\,\}.$$

Needs five years. A pure climatology: right for the season's typical flow, wrong for any particular event. The quantile can be changed to fill with a wetter or drier typical flow.

### 7.3 Rainfall–runoff model

#### `flow_gr4j` — GR4J daily rainfall–runoff model

A conceptual daily model with four parameters (Perrin, Michel and Andréassian, 2003), driven by rainfall $P$ and potential evapotranspiration $E$ in mm/day. It needs a rainfall series (`forcing`) and two years of flow, and it works on a **daily** time step.

**Parameters.** $X_1$ production-store capacity (mm), $X_2$ groundwater exchange coefficient (mm/day), $X_3$ routing-store capacity (mm), $X_4$ unit-hydrograph time base (days).

**Production store** (level $S$, initial $0.3X_1$). Net rainfall and evapotranspiration:

$$P_n = P - E,\ E_n = 0 \ \text{ if } P \ge E;\qquad P_n = 0,\ E_n = E - P \ \text{ otherwise}.$$

If $P_n > 0$, the part of net rainfall that fills the store is

$$P_s = \frac{X_1\bigl(1 - (S/X_1)^2\bigr)\tanh(P_n/X_1)}{1 + (S/X_1)\tanh(P_n/X_1)},$$

otherwise the store evaporates

$$E_s = \frac{S\,(2 - S/X_1)\tanh(E_n/X_1)}{1 + (1 - S/X_1)\tanh(E_n/X_1)}.$$

The store is updated, $S \leftarrow S - E_s + P_s$, then loses percolation

$$\mathrm{Perc} = S\Bigl[1 - \bigl(1 + (4S/9X_1)^4\bigr)^{-1/4}\Bigr],\qquad S \leftarrow S - \mathrm{Perc},$$

and the effective rainfall is $P_r = \mathrm{Perc} + (P_n - P_s)$.

**Routing.** 90 % of $P_r$ goes through unit hydrograph UH1 (time base $X_4$) into the routing store, 10 % through UH2 (time base $2X_4$) directly. The unit-hydrograph ordinates are differences of the S-curves

$$SH_1(t) = \begin{cases}(t/X_4)^{5/2} & 0 < t < X_4\\ 1 & t \ge X_4,\end{cases}$$

$$SH_2(t) = \begin{cases}\tfrac12 (t/X_4)^{5/2} & 0 < t < X_4\\ 1 - \tfrac12(2 - t/X_4)^{5/2} & X_4 \le t < 2X_4\\ 1 & t \ge 2X_4,\end{cases}$$

that is $UH(i) = SH(i) - SH(i-1)$. With the UH outputs $Q_9$ and $Q_1$, and the groundwater exchange $F = X_2\,(R/X_3)^{7/2}$, the routing store (level $R$, initial $0.5X_3$) gives

$$R \leftarrow R + Q_9 + F,\qquad Q_r = R\Bigl[1 - \bigl(1 + (R/X_3)^4\bigr)^{-1/4}\Bigr],$$

$$R \leftarrow R - Q_r,\qquad Q_d = \max(Q_1 + F, 0),$$

and the simulated flow is $Q = Q_r + Q_d$.

**Potential evapotranspiration.** Use the supplied PET series if there is one; otherwise a default seasonal curve, $E_t = 3.5\,[1 + 0.5\cos(2\pi(\mathrm{doy} - 120)/365.25)]$ mm/day. For a catchment whose climate is far from this, supply PET.

**Calibration.** The four parameters are found with differential evolution (seeded; 18 generations, population factor 8) within the bounds $X_1 \in [20, 1500]$, $X_2 \in [-4, 4]$, $X_3 \in [10, 400]$, $X_4 \in [0.6, 4]$, with $X_1$ and $X_3$ searched on a log scale. For each candidate, simulated flow is multiplied by the least-squares volume scale $\kappa = \sum s\,o / \sum s^2$ (which absorbs the catchment area and unit conversion) and scored by

$$J = -\bigl[\,0.5\,\mathrm{NSE}(Q) + 0.5\,\mathrm{NSE}(\ln Q)\,\bigr],$$

the mean of the Nash–Sutcliffe efficiencies of flow and log flow, evaluated on observed steps after a one-year warm-up (when at least 200 steps remain). The fill is $\hat Q_t = \kappa\,Q^{\mathrm{sim}}_t$. Because calibration uses only the observed flows, GR4J can fill long gaps, including those with no donors, if rainfall is known; it will not match flow errors that rainfall cannot explain. Cost is high; Numba, if installed, speeds the model loop.

#### `flow_gr4j_errcorr` — GR4J with error correction from the gap edges

The same calibrated simulation, then corrected near the gap edges by propagating the model's log-space error with an AR(1) decay. With $\epsilon = 0.01\,\bar Q$:

$$r_t = \ln(Q_t + \epsilon) - \ln(Q^{\mathrm{sim}}_t + \epsilon)\quad(\text{observed steps}),$$

$$\phi = \text{lag-1 autocorrelation of } r,\ \ \phi \in [0, 0.995].$$

For a missing step $t$ with the last observed step at $t_a$ and the next at $t_b$,

$$a = \phi^{\,t - t_a},\quad b = \phi^{\,t_b - t},\qquad c_t = \frac{a\,r_{t_a} + b\,r_{t_b}}{\max(1,\ a + b)},$$

$$\hat Q_t = \max\bigl(\exp[\ln(Q^{\mathrm{sim}}_t + \epsilon) + c_t] - \epsilon,\ 0\bigr).$$

The correction starts at the observed error at each edge and decays as the gap is entered, so the fill is anchored to observations at the ends and to the rainfall-driven simulation in the middle. It is the preferred variant for gaps shorter than a few weeks.

### 7.4 Water level

#### `wl_slope_interpolation` — interpolation between two gauges

For stage or water-level records with at least two neighbouring gauges (needs coordinates).

1. Pick donors with $r \ge 0.5$ and align each with its best lag (up to 3 days).
2. Take the two donors nearest to the target and combine them with inverse-distance weights,
$$c_t = w_1 x_{1,t} + w_2 x_{2,t},\qquad w_j = \frac{1/d_j}{1/d_1 + 1/d_2}.$$
3. Fit $y = \beta_0 + \beta_1 c$ by least squares on the paired steps (at least 30) and fill with $\hat\beta_0 + \hat\beta_1 c_t$.

The linear map absorbs the gauges' datum offsets and the slope of the water surface between them, so the target's level is interpolated along the river.

**References.** Hirsch, R. M. (1982), Water Resour. Res. 18(4), 1081–1088. Vogel, R. M. and Stedinger, J. R. (1985), Water Resour. Res. 21(5), 715–723. Perrin, C., Michel, C. and Andréassian, V. (2003), J. Hydrol. 279, 275–289. Tallaksen, L. M. (1995), J. Hydrol. 165, 349–370. Nash, J. E. and Sutcliffe, J. V. (1970), J. Hydrol. 10, 282–290.
