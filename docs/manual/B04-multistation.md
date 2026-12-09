## 4. Multi-station and multivariate methods

These methods borrow information from other series: neighbouring stations ("donors"), and in some cases the full cross-correlation structure of a station network. Unless stated, a **donor** is a usable donor as defined in [§1.5](#15-requirements-applicability) (at least 30 overlapping observed steps and $r \ge 0.2$ with the target). Gridded products are excluded from donor sets; where a method copies or averages neighbours (nearest neighbour, IDW, normal ratio, kriging), covariates such as a driver, surrogate or rainfall forcing are also excluded, because a stage or a rainfall series is not a stand-in for a discharge series.

### 4.0 Shared definitions

**Distance.** If station coordinates are supplied, $d_j$ is the Euclidean distance (km) from the target to donor $j$ in the $(x_{\mathrm{km}}, y_{\mathrm{km}})$ plane. If not, a *correlation distance* is used,

$$d_j = 100\sqrt{2\,(1 - r_j)},$$

where $r_j$ is the correlation over the overlap. This is a proxy with no physical unit; it orders donors but should not be read as kilometres.

**Scaling to the target's level.** Donor $j$ is put on the target's scale using statistics over the overlap (steps where both are observed). For non-negative quantities (flow, rainfall) the *ratio* of means is used, otherwise the *difference* (`adjust = "auto"`):

$$\text{ratio: } \tilde x_{j,t} = x_{j,t}\,\frac{\bar y}{\bar x_j},\qquad \text{difference: } \tilde x_{j,t} = x_{j,t} + (\bar y - \bar x_j).$$

The first is appropriate when a wetter gauge or larger catchment differs by a factor; the second when stations differ by an offset (temperature, water level). These simple methods set `transform = "none"`, so they act on the raw scale.

### 4.1 `nearest_neighbor` — nearest-neighbour substitution

Donors are sorted by distance. Each missing value is replaced by the scaled value of the nearest donor that has an observation at that step; if the nearest donor is also missing, the next nearest is used, and so on:

$$\hat y_t = \tilde x_{j^*(t),\,t},\qquad j^*(t) = \arg\min\{\,d_j : x_{j,t}\ \text{observed}\,\}.$$

Timing and shape are the donor's, so it reproduces events well when the donor is close and highly correlated. It copies the donor's measurement errors, and when the donor is far away it replaces a pattern with a different one.

### 4.2 `idw` — inverse-distance weighting

A weighted average of the scaled values of the (at most six) nearest donors that are observed at each step:

$$\hat y_t = \frac{\sum_{j \in A_t} w_j\,\tilde x_{j,t}}{\sum_{j \in A_t} w_j},\qquad w_j = d_j^{-p},\ p = 2,$$

with $A_t$ the donors observed at time $t$. Weights are static (they depend on distance only, not on how well each donor correlates with the target). Averaging reduces noise, but it also smooths: for rainfall it produces many small non-zero values and underestimates extremes.

### 4.3 `normal_ratio` — normal-ratio method

The method of the U.S. National Weather Service (Paulhus and Kohler, 1952) as used for rainfall: ratio-scaled values of the $k$ donors most correlated with the target ($k = 5$), averaged over those observed at each step,

$$\hat y_t = \frac{\sum_{j \in A_t} w_j\,\dfrac{\bar y}{\bar x_j}\,x_{j,t}}{\sum_{j \in A_t} w_j},\qquad w_j = 1\ \text{(equal)}\ \text{or}\ r_j^{2}.$$

Here the means $\bar y$ and $\bar x_j$ are taken over each series' own full record (not only the overlap). Needs non-negative data; a donor mean near zero is guarded by a minimum of $10^{-9}$.

### 4.4 `linear_regression` and `linear_regression_resid` — regression on donors

At each missing step, up to `max_donors` = 3 of the donors **observed at that step** are taken, in descending order of correlation. An ordinary-least-squares model is fitted on the steps where the target and all those donors are observed,

$$y_t = \beta_0 + \sum_{j \in S} \beta_j\,x_{j,t} + \varepsilon_t,$$

and the estimate is $\hat\beta_0 + \sum_j \hat\beta_j x_{j,t}$. If fewer than `min_pairs` = 30 complete steps exist, the last donor is dropped and the fit repeated; if no subset has 30, the step is left empty. Fits are cached per donor combination. Working on the log scale (the default for flow) makes this a power law in the original units.

The **`_resid` variant** adds a randomly drawn residual from the fitted model to each estimate,

$$\hat y_t = \hat\beta_0 + \sum_j \hat\beta_j x_{j,t} + \varepsilon^{*}_t,\qquad \varepsilon^{*}_t \sim \text{empirical residual distribution},$$

so that the filled series has about the right variance rather than the reduced variance of a regression mean. This is better for distributional metrics but worse for point-wise error (RMSE), because the added noise is not correlated with the truth. Draws use the seeded random generator, so results are reproducible.

### 4.5 `kriging` — ordinary kriging of standardised values

Spatial interpolation at each time step (no temporal modelling). Needs coordinates for the target and at least two donors.

1. Standardise each series: $z = (y - \bar y)/s$.
2. Estimate an exponential variogram on the correlation scale. For each pair of stations at distance $h$ the empirical semivariance is taken as $1 - r$, with $r$ the correlation of the standardised series. The model

$$\gamma(h) = c_0 + (1 - c_0)\bigl(1 - e^{-h/a}\bigr)$$

is fitted by least squares with the nugget $c_0 \in [0, 0.9]$ and range parameter $a \in [1, 10^4]$ km. If the fit fails, $c_0 = 0.1$ and $a$ = median pair distance.
3. At each missing time, with the available donors $j \in A_t$, solve the ordinary-kriging system

$$\begin{pmatrix}\boldsymbol\Gamma & \mathbf{1}\\ \mathbf{1}^\top & 0\end{pmatrix}\begin{pmatrix}\mathbf{w}\\ \mu\end{pmatrix} = \begin{pmatrix}\boldsymbol\gamma_0\\ 1\end{pmatrix},\qquad \Gamma_{ij} = \gamma(h_{ij}),\ \gamma_{0,j} = \gamma(h_{0j}),$$

with $\Gamma_{ii} = 0$, and set $\hat z_t = \sum_{j} w_j z_{j,t}$ (weights sum to one).
4. Back-transform: $\hat y_t = s\,\hat z_t + \bar y$.

Kriging accounts for the redundancy between clustered donors and for the spatial correlation range. It returns no variance estimate here. It is best for network outages that leave several stations at a time (G7 variants) and isolated stations (G8) when coordinates are reliable.

### 4.6 `em_mvn` — expectation–maximisation, multivariate normal

Treats the target and up to six donors as a joint multivariate normal vector $\mathbf{x}_t \sim N(\boldsymbol\mu, \boldsymbol\Sigma)$ and estimates $\boldsymbol\mu$ and $\boldsymbol\Sigma$ by EM from all available data (Little and Rubin, 2002), including the steps with partial observation.

For a row with observed part $o$ and missing part $m$:

*E-step.*
$$E[\mathbf{x}_m \mid \mathbf{x}_o] = \boldsymbol\mu_m + \boldsymbol\Sigma_{mo}\boldsymbol\Sigma_{oo}^{-1}(\mathbf{x}_o - \boldsymbol\mu_o),\qquad \mathrm{Cov}[\mathbf{x}_m \mid \mathbf{x}_o] = \boldsymbol\Sigma_{mm} - \boldsymbol\Sigma_{mo}\boldsymbol\Sigma_{oo}^{-1}\boldsymbol\Sigma_{om}.$$

*M-step.* $\boldsymbol\mu$ is the mean of the completed rows and $\boldsymbol\Sigma$ the mean of $\tilde{\mathbf{x}}\tilde{\mathbf{x}}^\top$ plus the summed conditional covariances, minus $\boldsymbol\mu\boldsymbol\mu^\top$, with a small ridge ($10^{-6}$) for numerical stability.

Iteration stops after 60 iterations or when the change in $(\boldsymbol\mu, \boldsymbol\Sigma)$ falls below $10^{-5}$ times the largest covariance. The fill is the conditional mean of the target given the donors observed on that row. Rows are grouped by missingness pattern for speed. Exact when the data really are jointly Gaussian; for skewed variables work on the log scale (the default for flow) and expect poorer behaviour for rainfall, where zeros make the Gaussian assumption poor.

### 4.7 `pca_iterative` — iterative PCA (EOF) filling

The target and up to ten donors form a matrix $\mathbf{Z}$ of standardised columns. Starting with zeros (the mean) at the missing entries:

1. Compute the SVD $\mathbf{X} = \mathbf{U}\mathbf{S}\mathbf{V}^\top$.
2. Keep the $k$ leading components that explain at least 85 % of the variance ($k$ is capped at half the number of series).
3. Reconstruct $\mathbf{R} = \mathbf{U}_k \mathbf{S}_k \mathbf{V}_k^\top$.
4. Replace the missing entries of $\mathbf{X}$ with those of $\mathbf{R}$; keep observed ones.
5. Repeat until the root-mean-square change at the missing entries is below $10^{-5}$ (at most 200 iterations).

The result is rescaled to the target's units. Uses donors with any correlation (`min_corr = 0`). Efficient when several stations share a few common modes of variation, as in network outages (G6, G7).

### 4.8 `matrix_completion` — low-rank soft-impute

Soft-impute (Mazumder, Hastie and Tibshirani, 2010): like iterative PCA but with **soft thresholding** of the singular values instead of a hard rank cut. With $\lambda = 0.05\,\sigma_1(\mathbf{X}_0)$ ($\mathbf{X}_0$ the zero-filled standardised matrix):

$$\mathbf{R} = \mathbf{U}\,\max(\mathbf{S} - \lambda,\,0)\,\mathbf{V}^\top,$$

the missing entries are updated from $\mathbf{R}$, and the loop repeats until the relative change is below $10^{-5}$ (at most 300 iterations). The shrinkage biases the reconstruction slightly towards low-rank structure but stabilises the fill when the matrix is mostly missing.

### 4.9 `mice` — multiple imputation by chained equations

Uses scikit-learn's `IterativeImputer` (van Buuren and Groothuis-Oudshoorn, 2011): each variable with missing values is regressed on all the others in turn, cycling for `max_iter` = 10 rounds. The variables are the target, up to six donors, and the two seasonal terms $\sin(2\pi\,\mathrm{doy}/365.25)$ and $\cos(2\pi\,\mathrm{doy}/365.25)$. Each conditional model is a Bayesian ridge regression.

With the default $m = 1$ the imputation is deterministic (posterior mean). With $m > 1$, posterior sampling is switched on, $m$ imputations are drawn with different seeds, the point estimate is their mean, and the interval is the 2.5 % to 97.5 % range of the draws. In the comparison step the default $m = 1$ is used, so the method returns point values.

### 4.10 `analog_knn` — analog days

For each missing step, find the $k = 5$ observed steps whose **donor values and season** are most similar, and average the target values observed on those steps with inverse-distance weights:

$$\hat y_t = \frac{\sum_{i \in N_k(t)} \dfrac{y_i}{\lVert \mathbf{f}_t - \mathbf{f}_i\rVert}}{\sum_{i \in N_k(t)} \dfrac{1}{\lVert \mathbf{f}_t - \mathbf{f}_i\rVert}},\qquad \mathbf{f}_t = \bigl(\tilde{x}_{1,t},\dots,\tilde{x}_{J,t},\ \omega\sin\theta_t,\ \omega\cos\theta_t\bigr).$$

The donor values $\tilde x$ are linearly interpolated and standardised, $\theta_t = 2\pi\,\mathrm{doy}/365.25$ and $\omega$ = `season_weight` = 0.5. Because it returns *observed* values of the target, it cannot produce a value outside the range already seen, which preserves the marginal distribution but caps extremes at the largest values in the sample. Needs three years of record.

**References.** Paulhus, J. L. H. and Kohler, M. A. (1952), Mon. Weather Rev. 80(8), 129–133. Little, R. J. A. and Rubin, D. B. (2002), *Statistical Analysis with Missing Data*, 2nd ed., Wiley. Mazumder, R., Hastie, T. and Tibshirani, R. (2010), J. Mach. Learn. Res. 11, 2287–2322. van Buuren, S. and Groothuis-Oudshoorn, K. (2011), J. Stat. Softw. 45(3). Cressie, N. (1993), *Statistics for Spatial Data*, Wiley.
