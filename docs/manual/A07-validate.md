## A7. Validate two series and calibrate a model

Open **Validate two series** in the sidebar. The page has two cards: **Validate one series against another** and **Calibrate a built-in model**. Both use the loaded data, so load a file first (the page shows **Go to Data** otherwise). The equations are in [Chapter 15](#15-validation-calibration-and-corrections).

### A7.1 Validate one series against another

Use it to check a simulation, a satellite product or a second gauge against an observation.

![The validation form](img/manual/val-form.png)

*Figure A7.1. The validation form.*

| Field | Options | Meaning |
|---|---|---|
| **Observed** | any loaded series | the reference |
| **Simulated** | any loaded series | the series to judge |
| **Variable** | generic, streamflow, rainfall, temperature, sediment, groundwater, tide | selects the variable's own metric set in the full table |
| **If steps differ** | average, sum | how the finer series is aggregated to the coarser step: **average** for levels and rates, **sum** for volumes and totals |
| **Rating thresholds** | Moriasi 2015 (daily and monthly), Moriasi 2007 (monthly) | the classes behind the qualitative ratings ([§15.2](#152-validation-report)) |
| **Correction test** | blocked_kfold, split_sample_swap, rolling_origin, leave_one_year_out, differential | the cross-validation scheme used to test corrections ([§15.3](#153-calibration-and-validation-schemes)) |
| **remove a detected lag** | tick box | shift the simulation by the detected lag before scoring |

Click **Validate**.

#### Alignment

![Alignment notes](img/manual/val-alignment.png)

*Figure A7.2. Alignment notes and the correlation-by-lag curve.*

The **Alignment** card reports, in notes, a different step (and how the finer series was aggregated), a **time lag** (with a time-zone or day-boundary hint where it applies), a **unit factor** and a **datum offset**. When none is found a green note says so. Expand **Correlation by lag** to see the correlation against lag: a clear peak away from zero means a shift. See [§15.1](#151-alignment).

#### Validation

![Validation metrics](img/manual/val-metrics.png)

*Figure A7.3. Metrics with 5 % and 95 % block-bootstrap bounds and ratings.*

The **Validation** card names the source of the ratings. Notes above the table appear when the volume is off by more than 20 %, when the correlation is high but NSE is low, or when the simulation is worse than the mean of the observations.

| Column | Meaning |
|---|---|
| **Metric** | NSE, KGE, modified KGE, PBIAS, RSR, RMSE, MAE, bias, Pearson correlation, log-NSE, non-parametric KGE |
| **Value** | the metric on the paired values |
| **5 %**, **95 %** | bounds of the moving-block bootstrap interval |
| **Rating** | a coloured chip: green for *very good* or *good*, amber for *satisfactory* or *fair*, red otherwise |

**All metrics** expands to the complete table, including the groups of the chosen variable.

Only NSE, PBIAS, RSR and KGE are rated. KGE bands are indicative only: KGE has no standard classes.

#### Series and scatter

![Series and scatter](img/manual/val-series.png)

*Figure A7.4. Observed (blue) and simulated (orange) series, and the scatter plot.*

#### Which correction helps?

![Corrections](img/manual/val-corrections.png)

*Figure A7.5. Cross-validated skill of each correction.*

The table lists `none`, `bias_scale`, `bias_shift`, `linear`, `power` and `quantile_map` with their cross-validated NSE, KGE and RMSE and a note on the recommended one. **Higher NSE and KGE and lower RMSE are better.** A correction is worth applying only if it wins on periods it was not fitted to; the recommended row is the simplest correction within one standard error of the best ([§15.4](#154-corrections)).

### A7.2 Calibrate a built-in model

Fit the parameters of a power-law rating, a linear reservoir or GR4J to an observed series, with split-sample or cross-validation. The report shows calibration and validation scores side by side and warns about parameters that do not transfer and about many equally good parameter sets.

![The calibration form](img/manual/cal-form.png)

*Figure A7.6. The calibration form.*

| Field | Options | Meaning |
|---|---|---|
| **Model** | power-law rating (needs stage), linear reservoir (needs rainfall), GR4J (needs rainfall) | the model to fit ([§15.5](#155-built-in-models)) |
| **Observed** | any loaded series | what the model must reproduce (discharge) |
| **Input series (stage or rainfall)** | any loaded series | stage for the rating, rainfall for the reservoirs |
| **Evaporation (GR4J)** | any loaded series, or *default seasonal curve* | potential evaporation for GR4J |
| **Scheme** | split_sample_swap, split_sample, differential, blocked_kfold, rolling_origin | how the record is cut ([§15.3](#153-calibration-and-validation-schemes)) |
| **Objective** | kge, nse, nse_logmix, log_nse, rmse | what the optimiser improves ([§15.6](#156-objective-functions-and-optimisers)) |
| **Optimiser** | differential evolution, shuffled complex, Latin hypercube + simplex | the search method |
| **Runs** | 1200 (minimum 200, step 100) | the number of model evaluations per fit |
| **Warm-up steps** | 0 | steps at the start excluded from scoring, so a reservoir model can fill its stores |

Click **Calibrate and validate**. A message warns that this can take a minute or more.

![A calibration result](img/manual/cal-result.png)

*Figure A7.7. The result of a split-sample calibration of the rating model.*

| Section | Meaning |
|---|---|
| **Calibration and validation by split** | NSE, KGE and PBIAS for the calibration and the validation period of each split |
| warnings | KGE falls by more than 0.2 from calibration to validation; $\lvert\text{PBIAS}\rvert > 25\ \%$ on validation; many parameter sets fit almost equally well |
| **Parameters of each split** | the fitted parameters and an *equifinality* value, the largest spread among the parameters of that split |
| **Final fit on all data** | the parameters fitted on all steps after the warm-up, as chips |
| spread note | the width of the best 5 % of parameter sets as a share of the search range, per parameter; wide values mean the parameter is poorly identified |
| chart | observed and model |
| **Metrics of the final fit** | NSE, KGE, PBIAS, RSR and RMSE with bounds and ratings |

**How to read it.** A validation score close to the calibration score means the parameters transfer. A high score with a wide spread means the *predictions* are stable while the *parameters* are not; do not interpret such parameters physically. Figure A7.7 shows this: the first split validates with a KGE of 0.92, yet the final fit has an 81 % spread for `b`.
