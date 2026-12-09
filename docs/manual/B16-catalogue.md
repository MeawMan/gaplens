## Appendix A. Method catalogue

82 methods are catalogued. **78** use only the core libraries (NumPy, pandas, SciPy, scikit-learn and statsmodels) and **4** need an optional library: `xgboost`, `lightgbm`, `utide` and `pastas`. The browser version loads the optional libraries on its first start; the Python package installs them with `pip install ".[full]"`.

| Family | Chapter | Methods |
|---|---|---|
| Temporal | 2 | locf, linear, pchip, akima, spline, moving_mean, moving_median, climatology_mean, climatology_median, harmonic_regression, stl_interp |
| Time series | 3 | arima_kalman, state_space_uc, ssa, gp_local, dynreg_arma |
| Multi-station | 4 | nearest_neighbor, idw, normal_ratio, linear_regression, linear_regression_resid, kriging, em_mvn, pca_iterative, matrix_completion, mice, analog_knn, lagged_regression |
| Machine learning | 5 | random_forest, extra_trees, hist_gradient_boosting, xgboost, lightgbm, svr, mlp |
| Rainfall | 6 | rain_two_step, rain_simolo, rain_quantile_mapping, rain_local_scaling, rain_regression_merge, rain_weather_generator |
| Temperature | 6 | temp_neighbor_elevation, temp_diurnal_anomaly |
| Streamflow | 7 | flow_dar, flow_move, flow_fdc_transfer, flow_lagged_routing, flow_recession, flow_seasonal_percentile, flow_gr4j, flow_gr4j_errcorr |
| Water level | 7 | wl_slope_interpolation |
| Sediment | 8 | sed_rating, sed_rating_smear, sed_rating_seasonal, sed_rating_limb, sed_turbidity, sed_turbidity_discharge, sed_wrtds, sed_gbm |
| Rating curves | 9 | rating_power, rating_segmented, rating_shift_power, rating_shift_segmented, rating_shift_hysteresis, rating_local_pairs, rating_loess, rating_yearly, rating_manual, rating_inv_power, rating_inv_segmented, rating_inv_shift, rating_inv_manual |
| Tide | 10 | tide_harmonic, tide_harmonic_ar, tide_harmonic_nonodal, tide_harmonic_river, tide_utide |
| Groundwater | 10 | gw_exp_response, gw_distributed_lag, gw_seasonal_ar, gw_pastas |

**Optional libraries:** `xgboost`, `lightgbm` (§5), `tide_utide` (UTide, §10.2) and `gw_pastas` (Pastas, §10.3). A method whose library is missing is listed as unavailable, with the reason.

## Appendix B. Gap types

| Code | Name | Typical cause | Section |
|---|---|---|---|
| G1 | isolated points | single missed readings | 13.2 |
| G2 | short runs | brief outages up to 10 days | 13.2 |
| G3 | long blocks | instrument failure, access problems | 13.2 |
| G4 | seasonal windows | station closed in a season every year | 13.2 |
| G5 | leading and trailing gaps | station opened late or closed early | 13.2 |
| G6 | monotone dropout | stations drop out one after another | 13.2 |
| G7 | network outage | communication or power failure across the network | 13.2 |
| G8 | isolated station | one poorly maintained station | 13.2 |
| G9 | thin overlap | donor series exists but overlaps too briefly to calibrate | 13.2 |
| G10 | extreme-linked missingness | instrument fails in the storm | 13.2 |
| G11 | clipped and flat-lined values | sensor limit or stuck sensor | 13.1 |
| G12 | sentinel-coded gaps | −999 and similar placeholders | 13.1 |
| G13 | accumulated totals | observer misses days and reports the total | 13.2 |
| G14 | QC removal | extreme values deleted by quality control | 13.2 |
| G15 | irregular sparse sampling | grab samples (sediment, quality) | 13.2 |

Rating-curve classes R1, R2 and R5 are described in §9.

## Appendix C. Notation

| Symbol | Meaning |
|---|---|
| $y_t$, $x_t$ | value of the target and of a driver or donor at step $t$ |
| $\mathcal O$, $\mathcal M$ | observed and missing steps |
| $\hat y_t$ | filled value |
| $c$ | log-transform offset ([§1.2](#12-transformation)) |
| $s$ | steps per day |
| $o_i$, $s_i$ | hidden truth and filled value in a hold-out test |
| $\mathrm{BIC}$ | Bayesian information criterion, $n\ln(\mathrm{SSE}/n) + k\ln n$ |
| $\mathrm{AR}(1)$ | first-order autoregression with coefficient $\phi$ |
