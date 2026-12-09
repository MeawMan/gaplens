## 6. Rainfall and temperature methods

### 6.1 Rainfall

Daily rainfall is **zero-inflated and skewed**: most days are dry, wet-day amounts are roughly gamma-distributed, and totals are dominated by a few heavy days. A good rainfall fill therefore has to get three things right: *whether* it rained (occurrence), *how much* (intensity), and the *distribution* (wet-day frequency, extremes). No transform is applied to rainfall. The wet-day threshold is `wet_threshold` = 0.1 mm by default.

In this chapter "product" means a gridded or reanalysis series flagged as such (several products are averaged), and "donor" means a neighbouring gauge ([§1.5](#15-requirements-applicability)).

#### `rain_two_step` — wet/dry classification, then amount

Occurrence and amount are modelled separately (a hurdle model).

*Features* for every step, from up to six donor gauges (those with $r \ge 0.1$, ranked by correlation): for each donor, an indicator of whether it is wet ($\ge$ threshold) and $\ln(1 + \text{amount})$; where a donor is missing, the average over the available donors is used instead; plus the fraction of available donors that are wet, the log of their mean amount, and the seasonal terms $\sin$, $\cos$ of the day of year. This vector is $\mathbf{f}_t$.

*Step 1 — occurrence.* A logistic regression ($C = 1$) is fitted on the observed steps,

$$P(\text{wet}_t) = \frac{1}{1 + e^{-\mathbf{w}^\top \mathbf{f}_t}}.$$

In the default `threshold` mode, a missing day is declared wet if $\hat p_t$ exceeds the cut-off chosen so that **the predicted wet-day frequency equals the observed wet-day frequency** (the $1 - \text{freq}$ quantile of $\hat p$ over observed steps). In `stochastic` mode the day is wet with probability $\hat p_t$ (seeded draw).

*Step 2 — amount.* A ridge regression ($\alpha = 1$) of $\ln y$ on $\mathbf{f}$ is fitted on observed wet days. A wet day is filled with

$$\hat y_t = \max\!\bigl(\theta,\ e^{\mathbf{b}^\top \mathbf{f}_t} \cdot \bar s\bigr),\qquad \bar s = \frac{1}{n}\sum_i e^{\hat\varepsilon_i},$$

where $\theta$ is the wet threshold and $\bar s$ is Duan's (1983) smearing factor, the mean of the exponentiated training residuals, which corrects the bias of back-transforming a log-scale prediction. Dry days are set to 0. The default mode gives a sensible wet-day frequency but, because amounts are conditional means, it under-represents the heaviest days.

#### `rain_simolo` — distribution-preserving neighbour method

A simplified method *in the spirit of* Simolo et al. (2010), not a replica, which keeps the distribution of the target by working in normal-score space.

1. **Normal scores.** For the target and each of up to five donors (ranked by correlation, $r \ge 0.1$), replace each observed value with $z = \Phi^{-1}\bigl((\mathrm{rank} - 0.5)/n\bigr)$, with tied ranks averaged (so all dry days share one score).
2. **Combine.** Let $r_j$ be the correlation between the target's and donor $j$'s normal scores and $\mathbf{R}_{xx}$ the donors' correlation matrix. At a missing step with available donors $A$, take weights $w_j = \max(r_j, 10^{-3})$ and form

$$\hat z_t = \frac{\sum_{j \in A} w_j\,z_{j,t}}{\sqrt{\mathbf{w}_A^{\top}\mathbf{R}_{xx,AA}\,\mathbf{w}_A}},$$

which has unit variance by construction, whatever donors are available.
3. **Map back** with the target's own empirical quantiles: $\hat y_t = \hat F_y^{-1}\bigl(\Phi(\hat z_t)\bigr)$.

The filled values therefore follow the target's marginal distribution (including its fraction of dry days and its heaviest observed days) by construction, at the price of a larger point-wise error than regression-type fills: where the donors are only moderately correlated, the combined score $\hat z_t$ is a noisy guide to the true rank and a distribution-preserving mapping does not shrink it towards the mean.

#### `rain_quantile_mapping` — quantile mapping of a gridded product

Corrects the product's distribution to the gauge's. From the steps where both gauge and product are observed (at least 100), compute $n_q + 1 = 101$ matching quantiles, $q_g(\tau)$ for the gauge and $q_p(\tau)$ for the product, $\tau = 0, 0.01, \dots, 1$. The fill is

$$\hat y_t = q_g\bigl(F_p(p_t)\bigr)$$

obtained by linear interpolation between the quantile pairs. Above the product's largest quantile the mapping is extended proportionally, $\hat y_t = q_g(1)\,p_t/q_p(1)$. Fills with the right distribution and no need for neighbours, but the day-to-day *timing* is the product's, so point-wise skill is limited by how well the product places rain. Good for long blocks (G3), seasonal windows (G4) and network outages (G7).

#### `rain_local_scaling` — local intensity scaling of a product

Matches both the product's wet-day frequency and its intensity to the gauge's.

1. Let $f$ be the observed wet-day frequency of the gauge on the paired days. Choose the product threshold $t_p$ as the $(1 - f)$ quantile of the product, so that the product is "wet" as often as the gauge.
2. Compute one scale factor over the product's wet days,

$$s = \frac{\sum g_t}{\sum_{p_t > t_p} p_t}.$$

3. Fill: $\hat y_t = s\,p_t$ if $p_t > t_p$, else $0$.

Simple, robust, and it conserves the paired total rainfall. Like the quantile mapping it takes timing from the product.

#### `rain_regression_merge` — regression merge

Regression on a square-root scale to reduce skewness and heteroscedasticity:

$$\sqrt{g_t} = \beta_0 + \beta_1\sqrt{p_t} + \varepsilon_t,\qquad \hat y_t = \bigl[\max(\hat\beta_0 + \hat\beta_1\sqrt{p_t},\,0)\bigr]^2,$$

fitted on the paired steps (at least 100), with any estimate below the wet threshold set to 0. A conditional-mean fill: it minimises squared error well but, like all regression fills, it smooths peaks and produces too many light-rain days.

#### `rain_weather_generator` — first-order Markov chain with gamma amounts

A stochastic generator fitted separately for each calendar month $m$ on the observed data of the target alone (needs five years).

*Occurrence:* two-state first-order Markov chain with transition probabilities estimated from consecutive observed days,

$$p_{01}(m) = P(\text{wet}_t \mid \text{dry}_{t-1}),\qquad p_{11}(m) = P(\text{wet}_t \mid \text{wet}_{t-1}).$$

*Amount* on a wet day: gamma distribution with moment estimates

$$k = \frac{\bar y^{2}}{s^{2}},\qquad \vartheta = \frac{s^{2}}{\bar y},$$

(falling back to $k = 0.8$ and a default scale when a month has fewer than five wet days), with the draw floored at the threshold. Along a gap, the chain is run forward from the last observed day (and re-anchored at every observed day), drawing occurrence and amount with a seeded generator.

> **This method produces a random realisation, not a best estimate.** It is intended to reproduce the *statistics* of rainfall (wet-day frequency, spell lengths, amount distribution) across a long gap, not the weather on a given day, so its point-wise RMSE is poor by design and it should be judged on the distribution and spell metrics.

#### Repair of accumulated totals (G13)

Not a gap-filling method but a repair applied when the diagnosis finds an *accumulated total* (gap type G13: the reading after a missing stretch holds the total for the whole stretch). The total $T$ is spread over the gap days and the reading day in proportion to the mean donor rainfall $w_i$ on those days (equal weights if no donor data exist),

$$y_i = T\,\frac{w_i}{\sum_k w_k},$$

which conserves the total exactly.

### 6.2 Temperature

Daily temperature is smooth, strongly seasonal and spatially coherent, so interpolation from neighbours works well. Neither method applies a transform.

#### `temp_neighbor_elevation` — neighbour interpolation with elevation adjustment

Uses up to five donors with $r \ge 0.5$, nearest first. If station elevations $z$ are known, each donor is first adjusted to the target's elevation with a **lapse rate** $\Gamma = 6.5\ {}^\circ\mathrm{C\,km^{-1}}$,

$$\tilde x_{j,t} = x_{j,t} + \Gamma\,\frac{z_j - z_0}{1000},$$

and then any remaining mean offset on the overlap is removed, $\tilde x_{j,t} \leftarrow \tilde x_{j,t} + \overline{(y - \tilde x_j)}$. The adjusted donors are combined with inverse-distance weights ($p = 2$) exactly as in `idw` ([§4.2](#42-idw--inverse-distance-weighting)). The offset correction means the actual local lapse rate is learned from the data; the nominal 6.5 °C/km only sets the starting point.

#### `temp_diurnal_anomaly` — mean diurnal shape plus interpolated daily level

For **daily** data this is plain time-weighted linear interpolation. For **sub-daily** data (needs one year):

1. A day is *complete* if at least 80 % of its steps are observed. Compute each day's mean and each step's anomaly from its day mean.
2. Estimate the mean diurnal shape $\bar a(m, h)$ for each (month, hour) pair from the complete days.
3. Interpolate the daily means of complete days linearly across days that are not complete, giving a base level $L_d$.
4. Fill: $\hat y_t = L_{d(t)} + \bar a(m(t), h(t))$.

It reconstructs the typical day-night cycle around an interpolated daily level, which linear interpolation across a multi-hour gap would flatten.

**References.** Duan, N. (1983), J. Am. Stat. Assoc. 78, 605–610. Simolo, C., Brunetti, M., Maugeri, M. and Nanni, T. (2010), Int. J. Climatol. 30, 1564–1576. Wilks, D. S. (2011), *Statistical Methods in the Atmospheric Sciences*, 3rd ed., Academic Press. Cannon, A. J., Sobie, S. R. and Murdock, T. Q. (2015), J. Climate 28, 6938–6959 (quantile mapping).
