## 9. Rating-curve methods

A **rating curve** converts a continuously recorded *stage* $h$ (water level) into *discharge* $Q$, using a table of manual discharge measurements ("gaugings"). Two problems are covered:

| Class | Situation | Methods | Target / driver |
|---|---|---|---|
| **R1** | discharge missing, stage present | `rating_*` | target = discharge, driver = stage |
| **R2** | stage missing, discharge present | `rating_inv_*` | target = stage, driver = discharge |
| **R5** | stage above the highest gauging | flagged, never silent | scored by the *extrapolation* metric group (Chapter 11) |

The gaugings are supplied as a table with the columns `date`, `stage`, `discharge` and optionally `u_rel`, the **relative standard uncertainty** of each gauging (default 0.05, never below 0.01). Rows with non-finite values or $Q \le 0$ are dropped; at least **8 usable gaugings** are required. The driver column (stage or discharge) is named in the dataset settings. None of the rating methods applies the logarithmic transform of [§1.2](#12-transformation); they handle their own scale.

### 9.1 The power-law rating

The standard single-channel form is

$$Q = a\,(h - h_0)^{b},\qquad h > h_0;\qquad Q = 0 \ \text{ for } h \le h_0,$$

with $h_0$ the stage of zero flow, $a > 0$ a coefficient and $b$ an exponent (typically 1.5–3). In log space the curve is linear for a given $h_0$:

$$\ln Q = \ln a + b\,\ln(h - h_0).$$

**Fitting.** For a fixed $h_0$ the parameters $\ln a$ and $b$ come from weighted least squares with weights

$$w_i = \frac{1}{u_i^2}\quad(\text{normalised to mean } 1),$$

so that gaugings with a larger relative uncertainty count less. $h_0$ is found by a one-dimensional search: a 60-point grid on $[h_{\min} - 2\,\Delta h,\ h_{\min} - 10^{-3}\Delta h]$ ($\Delta h$ the gauged stage range), refined by bounded scalar minimisation of the sum of squared residuals around the best grid point. Setting `weighted = False` gives equal weights.

#### `rating_power` — single power law

The fit above, applied to the stage record: $\hat Q_t = a\,(h_t - h_0)^b$, and $0$ at or below $h_0$. A step is left empty if the stage is missing.

### 9.2 Two-segment rating

#### `rating_segmented`

A second power law above a break stage $h_b$, continuous at the break (Q matches at $h_b$):

$$\ln Q = \begin{cases}\ln a + b_1\ln(h - h_0) & h \le h_b\\[2pt] \ln a + b_1\ln(h_b - h_0) + b_2\ln\dfrac{h - h_0}{h_b - h_0} & h > h_b.\end{cases}$$

The five parameters $(\ln a, b_1, b_2, h_b, h_0)$ are fitted jointly by bounded non-linear least squares in log space ($b_1 \in [0.3, 5]$, $b_2 \in [0.3, 6]$, $h_b$ between the lower quarter and the top 5 % of the gauged range). Because the optimiser can get stuck, it is started from four break stages, the 55, 70, 80 and 90 % quantiles of the gauged stage, and the lowest-SSE solution is kept; a start is used only when at least four gaugings lie above and four below it. **If there are too few gaugings above any break, a single power law is used** and a note is recorded. The second segment typically represents out-of-bank flow or a control change.

### 9.3 Shifts, hysteresis and local fits

#### Shifts of $h_0$ — scour and fill (`rating_shift_power`, `rating_shift_segmented`)

In alluvial channels the bed scours and silts, moving the zero-flow stage. GapLens lets $h_0$ be **piecewise constant in time** while $a$, $b$ (and $b_2$, $h_b$) are shared:

$$Q = a\,(h - h_{0,p(t)})^{b},\qquad p(t) = \text{period containing time } t.$$

Break dates are found by a **greedy search** on the time-ordered gaugings: at each step the cut that most reduces the Bayesian information criterion

$$\mathrm{BIC} = n\ln\frac{\mathrm{SSE}}{n} + k\ln n$$

is tried (candidate cuts every $\lceil n/50\rceil$ gaugings, each period holding at least 6 gaugings) and accepted only if it lowers BIC by at least 12; up to four shifts are allowed. The break date is placed midway between the two neighbouring gaugings. Needs at least 30 gaugings (otherwise the search is skipped and noted). `rating_shift_segmented` combines the shifts with the two-segment form.

#### `rating_shift_hysteresis` — Jones hysteresis factor

During a flood wave, discharge at a given stage is higher on the rising limb than on the falling limb. The Jones (1916) correction multiplies the steady discharge by

$$Q = Q_{\mathrm{steady}}\sqrt{1 + \beta\,\frac{\mathrm{d}h}{\mathrm{d}t}},$$

with $\mathrm{d}h/\mathrm{d}t$ the rate of stage change in m/day (central differences of the stage record) and the factor under the root clipped to $[0.3, 3]$. $\beta \in [-1.5, 1.5]$ is estimated by minimising the weighted squared log residual of the gaugings, $\ln Q_g - \ln Q_{\mathrm{steady}} - \tfrac12\ln(1 + \beta\,\mathrm{d}h/\mathrm{d}t)$, and is **kept only if it reduces the error by more than 0.1 %** (and at least 20 gaugings exist); otherwise $\beta = 0$. This variant uses the two-segment form with shifts. Hysteresis is not inverted by the R2 methods.

![Hysteresis loop](img/figures/hysteresis.png)

*Figure 9.1. A flood wave (left) and the Jones factor applied to a steady rating (right): discharge on the rising limb exceeds the steady value and on the falling limb falls below it.*

#### `rating_local_pairs` — local rating from the concurrent record

Needs no gauging table. For each contiguous gap, it looks at the observed (stage, discharge) pairs in a window of $\pm 90$ days around the gap; if there are fewer than 60 pairs the window is doubled, up to 720 days. A single power law (equal weights) is fitted to those pairs (at least 20 positive values with non-zero stage range) and applied to the stage inside the gap. Because the curve is fitted *locally*, it follows scour, fill and vegetation effects that a global curve averages out, but it extrapolates poorly if the stage in the gap is outside the range seen in the window.

#### `rating_loess` — LOWESS curve with power-law extension

A non-parametric alternative. With $h_0$ from the single power-law fit, put $x = \ln(h - h_0)$ and $y = \ln Q$ for the gaugings and fit a **locally weighted linear regression** at 120 grid points over the gauged range. At grid point $x_0$ the weights are tricube,

$$w_i = \bigl(1 - (|x_i - x_0|/d_k)^3\bigr)_+^3,$$

with $d_k$ the distance to the $k$-th nearest gauging, $k = \max(\lfloor 0.5\,n\rfloor, 8)$. The fitted curve is interpolated between grid points. Outside the gauged range it is **extended linearly in log-log space** with the slope of the curve's end sections, which is the local power-law exponent. It follows non-power-law shapes (compound channels) with no assumed form.

### 9.4 Year-by-year rating (`rating_yearly`)

In rivers where the channel changes every year (for example in monsoonal alluvial rivers), a separate curve is fitted for each **hydrological year**, which starts in `start_month` (default January). Each curve is $Q = C\,(h - e)^n$ (written with the coefficient $C$ and the zero-flow stage $e$). Two fitting modes:

- **Shared (default):** $C$ and $n$ (and, with two segments, $b_2$ and the break stage) are fitted on all years together; only $e$ differs between years. One parameter per year means fewer gaugings are needed (half of `min_n`, at least 3) and the high-flow shape is not determined by one year's few floods. With `segments = 2` the break is a single stage shared by all years (typically a fixed feature such as bank-full level); the information criterion for one against two segments is reported ($\mathrm{BIC}_2 \le \mathrm{BIC}_1 - 6$ counts as supported).
- **Free:** $C$, $e$ and $n$ are fitted separately for each year, which requires at least `min_n` = 8 gaugings covering at least `min_span` = 30 % of the whole gauged stage range, and an exponent in $[0.8, 4.5]$. A year that fails these tests has *no own curve*. With `segments = 2` a year's break is kept only if it lowers BIC by at least 6.

**Years without their own curve borrow:** the `nearest` fitted year (the earlier one on a tie), the `previous` fitted year (a curve stays in force until a new one is available), or `interpolate`, which blends $\ln Q$ between the fitted years before and after, weighted by the distance in years. Every year's fit reports its number of gaugings, standard deviation of percent deviation $(Q_g - Q_c)/Q_c$ and bias, so that weak years can be identified.

### 9.5 Manual rating (`rating_manual`)

The **Rating curve** page of the app lets you set the curve by hand: a list of segments $Q = C\,(h - e)^n$, each applying from its own `h_from` stage up to the next segment's. $Q = 0$ at or below $e$. `rating_manual` evaluates this curve on the stage record. It is only as good as the curve you set; compare it with the gaugings before relying on it. Needs a manual rating to be set.

### 9.6 Inverse ratings (R2): stage from discharge

For a missing **stage** record with discharge present, the rating fitted as stage-to-discharge on the gaugings is **inverted analytically**:

$$h = h_0 + \exp\!\left(\frac{\ln Q - \ln a}{b}\right)\quad\text{(single segment)},$$

and for two segments the inverse is applied piecewise, with the break discharge $Q_b = a\,(h_b - h_0)^{b_1}$:

$$h = h_0 + \begin{cases}\exp\bigl((\ln Q - \ln a)/b_1\bigr) & \ln Q \le \ln Q_b\\[2pt] (h_b - h_0)\,\exp\bigl((\ln Q - \ln Q_b)/b_2\bigr) & \ln Q > \ln Q_b.\end{cases}$$

Steps with missing or non-positive discharge stay empty. The methods are `rating_inv_power`, `rating_inv_segmented`, `rating_inv_shift` (two segments with detected shifts) and `rating_inv_manual` (numerical inversion of the manual curve over a monotone stage grid of 6,000 points). Hysteresis is not inverted.

### 9.7 Extrapolation flags

For every prediction GapLens can report whether the stage is **above the highest gauging** or **below the lowest** (`above_highest_gauging`, `below_lowest_gauging`). A rating is least trustworthy beyond the highest gauging, and floods are where rating errors matter most, so the *extrapolation* metric group (Chapter 11) scores the quality of the extension separately.

**References.** Herschy, R. W. (1995), *Streamflow Measurement*, 2nd ed., Spon. Le Coz, J. et al. (2014), J. Hydrol. 509, 573–587 (BaRatin). Jones, B. E. (1916), Eng. News 76. Petersen-Øverleir, A. (2006), J. Hydrol. 329, 413–426. Cleveland, W. S. (1979), J. Am. Stat. Assoc. 74, 829–836 (LOWESS). Schwarz, G. (1978), Ann. Stat. 6, 461–464 (BIC).
