## 5. Machine-learning methods

Seven regression learners share a single feature pipeline. Five use scikit-learn; `xgboost` and `lightgbm` use the libraries of those names, which the browser version loads on its first start and the Python package installs with `pip install ".[full]"`.

### 5.1 Common pipeline

For every time step a **feature vector** is built and a regressor is trained on the observed steps of the target, then applied to the missing steps.

**Donor features.** Up to six donor series (usable donors with $r \ge 0$ and at least 30 overlapping steps; **gridded products are included as predictors here**), each linearly interpolated and, if still incomplete, filled with its mean. For each donor, three values are used: the **previous**, **current** and **next** step ($\text{lags} = (-1, 0, 1)$), so the learner can use the donor's trend through the gap.

**Calendar features.** $\sin$ and $\cos$ of the day of year, and of the hour of day for sub-daily data (see [§1.7](#17-shared-helpers)).

**Gap-edge features** (`use_edges = True`). For a missing step: the last observed target value before the gap, the next observed value after it, and $\ln(1 + d)$ for the distances $d$ in steps to each. These let the model blend towards the gap edges, which matters for short gaps. Because real training rows have no gap, the pipeline **simulates** one: around each observed training value a gap of random length is hidden (geometric distribution with parameter $0.08$, clipped to 1–120 steps, with a random split left and right) and the nearest observed values outside it are used as the edge features. Missing edge values (at the record ends) are replaced by the series mean and a large distance.

**Training.** At most 6,000 training rows (2,500 for SVR) are used, chosen at random with a fixed seed; the other methods' observed values never change. For SVR and the neural network the features are standardised. The target follows the usual transform (log for flow and sediment). There is **no uncertainty estimate**.

> **Caution.** Tree ensembles predict averages of training values, so they **cannot extrapolate** beyond the range seen in training and they compress extremes. Their errors on high flows or heavy rain are usually larger than the global RMSE suggests; read the `extremes` metric group (Chapter 11).

### 5.2 `random_forest` — random forest

An average of $B = 100$ regression trees, each grown on a bootstrap sample with random feature subsets (Breiman, 2001), with at least 3 samples per leaf:

$$\hat y(\mathbf{f}) = \frac{1}{B}\sum_{b=1}^{B} T_b(\mathbf{f}).$$

### 5.3 `extra_trees` — extremely randomised trees

As above, but split thresholds are drawn at random rather than optimised (Geurts, Ernst and Wehenkel, 2006), and trees use the whole sample. Lower variance and slightly smoother output than the random forest, at similar cost.

### 5.4 `hist_gradient_boosting` — gradient boosting (scikit-learn)

Histogram-based gradient boosting (Friedman, 2001): 200 boosting rounds with learning rate 0.06. Each round fits a tree to the negative gradient of the squared-error loss, so that

$$F_m(\mathbf{f}) = F_{m-1}(\mathbf{f}) + \nu\,h_m(\mathbf{f}),\qquad \nu = 0.06.$$

### 5.5 `xgboost`, `lightgbm` — gradient boosting libraries

The same pipeline with XGBoost (300 rounds, learning rate 0.05, depth 5, subsample 0.8) or LightGBM (300 rounds, learning rate 0.05, 31 leaves, subsample 0.8). Listed as unavailable when the package is not installed.

### 5.6 `svr` — support-vector regression

$\varepsilon$-insensitive support-vector regression with a radial-basis kernel, $C = 3$, $\varepsilon = 0.05$ and `gamma = "scale"` on standardised features:

$$\hat y(\mathbf{f}) = \sum_i (\alpha_i - \alpha_i^*)\,\exp\!\bigl(-\gamma\lVert \mathbf{f} - \mathbf{f}_i\rVert^2\bigr) + b.$$

Smooth and robust to outliers in the training target; limited to 2,500 training rows because training scales poorly.

### 5.7 `mlp` — feed-forward neural network

A multilayer perceptron with two hidden layers of 64 and 32 units, trained on standardised features with early stopping (up to 300 iterations). Suitable when the relationship to the donors is smooth and non-linear; can overfit small samples.

**References.** Breiman, L. (2001), Mach. Learn. 45, 5–32. Geurts, P., Ernst, D. and Wehenkel, L. (2006), Mach. Learn. 63, 3–42. Friedman, J. H. (2001), Ann. Stat. 29(5), 1189–1232. Smola, A. J. and Schölkopf, B. (2004), Stat. Comput. 14, 199–222.
