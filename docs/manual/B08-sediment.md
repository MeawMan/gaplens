## 8. Sediment (concentration) methods

Suspended-sediment concentration is usually measured by occasional samples (gap type G15, *irregular sparse sampling*), while discharge $Q$ — and sometimes turbidity — is recorded continuously. The methods here fill the concentration record from those continuous **drivers**. The driver column is named in the dataset settings (`driver` for discharge, `surrogate` for turbidity or another surrogate).

### 8.1 Common scale and bias correction

All methods work in **natural-log space** for both concentration and driver. The wrapper transforms the target $C$ and the other series with the transform of [§1.2](#12-transformation),

$$y = \ln(C + c),\qquad x = \ln(Q + c),$$

(the offset $c$ is computed from the positive concentrations and is also applied to the driver), runs the method, and maps the result back with $\max(e^{y} - c, 0)$. A straight line in $(x, y)$ is then a **power law**, $C \approx a\,Q^{b}$.

**Retransformation bias.** Back-transforming a log-space regression estimates the *median* of $C$ given $Q$, not its mean, so concentrations and loads are biased low (Ferguson, 1986). Where noted, methods add **Duan's (1983) smearing correction** in log space:

$$\hat y_t = \hat\beta_0 + \hat\beta_1 x_t + \ln\bigl(\overline{e^{\hat\varepsilon}}\bigr),\qquad \overline{e^{\hat\varepsilon}} = \frac{1}{n}\sum_{i=1}^{n} e^{\hat\varepsilon_i},$$

with residuals $\hat\varepsilon_i$ clipped to $[-5, 5]$ for numerical safety. Smearing assumes the residual spread is similar across the flow range.

Every method fills steps where the driver is available and leaves the rest empty. A method with fewer than 8 paired samples (12 for the two-predictor model, 30–40 for the larger ones) returns the series unchanged.

![Retransformation bias and Duan smearing](img/figures/smearing.png)

*Figure 8.1. Synthetic concentration–discharge data. A log-log regression back-transformed without correction runs below the data cloud; the smearing term lifts it to the mean.*

### 8.2 Rating-type methods

#### `sed_rating` — power-law rating, no bias correction

$$y = \beta_0 + \beta_1 x + \varepsilon,\qquad \hat y_t = \hat\beta_0 + \hat\beta_1 x_t.$$

Ordinary least squares on the paired samples. Included as the baseline that shows what omitting the bias correction costs: it **underestimates** concentration and load.

#### `sed_rating_smear` — power-law rating with smearing

The same fit with the smearing term of §8.1 added. This is the usual reference method for sediment loads.

#### `sed_rating_seasonal` — four seasonal rating curves

Separate lines, each with its own smearing term, for the four seasons: December–February, March–May, June–August and September–November. A season with fewer than 12 samples (or no spread in the driver) uses the pooled line. Captures seasonal changes in sediment supply at the cost of fewer samples per fit. Needs two years.

#### `sed_rating_limb` — rising and falling limb curves

Two lines, one for the rising and one for the falling limb of the hydrograph, with smearing. A step is on the rising limb if the log-driver increases across it, $x_{t+1} - x_{t-1} > 0$. Reproduces **hysteresis** (concentrations are higher on the rising limb for the same discharge when sediment is flushed early). Needs a short time step so the limb can be read from the discharge series.

### 8.3 Surrogate methods

#### `sed_turbidity` — regression on turbidity

$$y = \beta_0 + \beta_1 \ln(T + c) + \varepsilon,$$

with smearing. Turbidity is a much better predictor than discharge when it is available, but the relation between turbidity and concentration changes with particle size (Gray and Gartner, 2009).

#### `sed_turbidity_discharge` — turbidity and discharge together

$$y = \beta_0 + \beta_1 x_Q + \beta_2 x_T + \varepsilon,$$

with smearing, fitted on steps where concentration, discharge and turbidity are all observed (at least 12). Both drivers must be available to fill a step.

### 8.4 Time-varying and machine-learning methods

#### `sed_wrtds` — weighted regression on time, discharge and season

A WRTDS-type method (Hirsch, Moyer and Archfield, 2010): a **separate, locally weighted regression for every missing step**,

$$y = \beta_0 + \beta_1\,t + \beta_2\,x + \beta_3\sin(2\pi s) + \beta_4\cos(2\pi s) + \varepsilon,$$

with $t$ the time in years and $s$ the fraction of the year. Each observed sample $i$ gets a weight that is the product of three **tricube kernels**,

$$w_i = K\!\left(\frac{|t_i - t_0|}{h_t}\right)K\!\left(\frac{|x_i - x_0|}{h_x}\right)K\!\left(\frac{d_s(s_i, s_0)}{h_s}\right),\qquad K(u) = \bigl(1 - \min(u,1)^3\bigr)^3,$$

where $d_s$ is the circular distance within the year and the half-windows are $h_t = 4$ years, $h_x = 2$ log-units and $h_s = 0.5$ year (season window capped at twice its nominal size). If the **effective sample size** $(\sum w)^2/\sum w^2$ is below 25, all windows are widened by a factor of 1.6 and the weights recomputed, up to six times. The weighted fit gives $\hat y_0$, to which a **local smearing term** $\ln\bigl(\sum w_i e^{\hat\varepsilon_i}/\sum w_i\bigr)$ is added. WRTDS lets the discharge–concentration relation drift over the years and seasons; it needs many samples (at least 40 paired) and three years, and is computationally heavier.

#### `sed_gbm` — gradient boosting on hydrological features

A histogram-based gradient-boosting regressor (depth 4, learning rate 0.06, 250 rounds), trained on the observed samples with the features: log discharge, the one-step change in log discharge, moving averages of log discharge over 3, 14 and 60 days (antecedent flow), the seasonal sine and cosine, and the surrogate if supplied. Needs 30 complete samples. Captures non-linear and antecedent-flow effects that a rating curve misses, but **cannot extrapolate above the sampled flows** and has no explicit bias correction (trees average the log samples, so the same median-type bias applies).

> **Load estimation.** Filling concentration is not the same as estimating load. If the samples are taken preferentially at high flow (the `storm_biased` benchmark design) any method that reads only the samples inherits that bias. The comparison step has a dedicated hold-out design for sparse sampling for this reason ([§12.2](#122-hold-out-designs)).

**References.** Ferguson, R. I. (1986), Water Resour. Res. 22(1), 74–76. Duan, N. (1983), J. Am. Stat. Assoc. 78, 605–610. Gray, J. R. and Gartner, J. W. (2009), Water Resour. Res. 45, W00D29. Hirsch, R. M., Moyer, D. L. and Archfield, S. A. (2010), J. Am. Water Resour. Assoc. 46(5), 857–880. Cohn, T. A. et al. (1989), Water Resour. Res. 25(5), 937–942.
