## About this manual

GapLens diagnoses the gaps in hydroclimate records (rainfall, streamflow, temperature, tide, groundwater, sediment), tests how well each filling method works **on your own data**, and exports the filled record with every filled value flagged. It also validates a simulation against an observation, calibrates simple models and edits rating curves.

This manual has two parts.

- **Part I, Using GapLens** (chapters A1–A11) describes every screen, field, button and output of the browser app and the Python package.
- **Part II, Methods reference** (chapters 1–15 and Appendices A–C) documents every method, equation, metric and test **as implemented in the code**.

![The five steps and the other tools](img/figures/workflow.png)

*Figure 0.1. The five-step workflow and the independent tools of the sidebar.*

Where a screen shows a number, a chapter of Part II defines how it is computed; the cross-references are links.

## Conventions

- **Bold** names a button, field or menu item exactly as the app labels it.
- `Monospace` names a method, a file column, a command or a Python object.
- The screenshots use the built-in synthetic examples, whose true values are known, unless a caption says otherwise.
- Observed values are **never changed**. A filled value is an estimate.

# Part I. Using GapLens

## A1. Getting started

### A1.1 What runs where

GapLens exists in two forms that share one interface and one code base.

![Browser version and Python package](img/figures/architecture.png)

*Figure A1.1. The browser version runs Python inside the page; the Python package serves the same page locally.*

| | Browser version | Python package |
|---|---|---|
| Start with | `start_local.bat` (Windows) or `python3 serve.py` | `python -m gaplens.webapp` or the Python API |
| Python runs | in the page, through Pyodide (WebAssembly) | on your machine |
| First start | downloads about 60 MB (Python and scientific packages), then cached | nothing to download |
| Optional libraries | `xgboost`, `lightgbm`, `utide` and `pastas` are loaded on first start | installed with `pip install ".[full]"` |
| Data leave your computer | never | never |

Installation steps for each platform are in the [installation guide](INSTALL.md).

### A1.2 Starting the browser version

On Windows, double-click `start_local.bat`; on Mac or Linux run `python3 serve.py` in the GapLens folder. A tab opens at <http://localhost:8000/>.

> Do not open `index.html` by double-clicking it. A browser does not start the Python worker from a file, so the page loads but cannot compute.

A progress card in the lower-right corner shows what is loading. When it disappears the app is ready.

![The app after it has started](img/manual/app-start.png)

*Figure A1.2. The start screen: the sidebar on the left, the Data step on the right.*

### A1.3 Starting the Python version

```sh
python -m pip install .
python -m gaplens.webapp
```

The page opens at <http://127.0.0.1:8765/>. `--port` changes the port and `--no-browser` suppresses opening a tab. The routes and screens are identical to the browser version; the difference is that Python on your computer computes the results, using all processor cores for comparisons when `joblib` is installed. The four methods that need `xgboost`, `lightgbm`, `utide` or `pastas` run once those libraries are installed (`pip install ".[full]"`).

### A1.4 The layout

![The sidebar](img/manual/nav-sidebar.png)

*Figure A1.3. The sidebar.*

The sidebar has three parts.

| Part | Items | Purpose |
|---|---|---|
| **Workflow** | 1 Data, 2 Diagnose, 3 Suggest, 4 Compare, 5 Fill | the gap-filling path; run the steps in order |
| **Other tools** | Validate two series, Rating curve, Methods | independent tools that use the loaded data |
| Theme | **Light / dark theme** | switches the colour scheme; the choice is remembered |

Pages that need a loaded record show a **Go to Data** button until one is loaded.

![Dark theme](img/manual/dark-theme.png)

*Figure A1.4. The dark theme.*

### A1.5 The record bar

Once data are loaded, a bar across the top of every page shows the target series.

![The record bar](img/manual/record-bar.png)

*Figure A1.5. The record bar before filling.*

| Element | Meaning |
|---|---|
| name | the file name |
| target | the series chosen to fill |
| span | first and last date |
| statistics | percent missing, number of gaps and the longest gap |
| availability strip | the whole record in one line: blue where observed, hatched where missing |
| key | observed, missing and, after filling, filled |

After **Fill**, filled steps appear in orange in the strip.

![The record bar after filling](img/manual/record-bar-filled.png)

*Figure A1.6. The record bar after filling: orange marks filled steps.*

### A1.6 Typical session

1. **Data**: load a file or an example; choose the target and the kind of variable.
2. **Diagnose**: read the gap types and the mechanism verdict.
3. **Suggest**: read the ranked shortlist and select candidate methods.
4. **Compare**: run the hold-out test; read the ranking for your use case.
5. **Fill**: fill with the best methods in a cascade; download the table and the report.

## A2. Step 1: Data

The **Data** page loads a table and says which series to fill. Everything later depends on the choices made here.

### A2.1 File format

GapLens reads **one date column, then one column per series**. Accepted files are CSV, TXT, TSV and Excel (`.xlsx`, `.xlsm`, `.xls`).

![The drop zone and the example loader](img/manual/data-load.png)

*Figure A2.1. The two ways to load data: a file, or a built-in example.*

![What the file should look like](img/manual/data-file-format.png)

*Figure A2.2. Expanding **What the file should look like** shows a minimal file.*

```csv
date,R01,R02,R03
2001-01-01,3.2,2.8,3.0
2001-01-02,,1.9,2.2
2001-01-03,-999,0.0,0.4
```

| Rule | Detail |
|---|---|
| Missing values | an empty cell, `NaN`, or a code such as `-999` or `0`; the diagnosis finds such codes (gap type G12) |
| Target and helpers | the series to fill is the **target**; the other columns are neighbouring stations, gridded products or drivers |
| Excel and hydrometric downloads | title rows, HIGH/LOW rows, a separate time column and serial-number columns are handled; irregular readings within a day become daily means |
| Time step | detected from the dates (daily, hourly, weekly and so on) and shown after loading |

A small real record is in `examples/usgs_01646500_2020.csv`: daily mean discharge of the Potomac River at Little Falls, 2020.

### A2.2 Dropping or choosing a file

Drop a file on the box, or click the box (or press Enter or Space while it has focus) to open a file chooser. While the file is read, a message shows the file name. A file that cannot be read produces a red message with the reason.

### A2.3 Built-in examples

Seven synthetic records have **known true values**, so a fill can be checked against the truth. Choose one in **Example** and click **Load example**; a one-line description appears under the list.

| Example | Content |
|---|---|
| `rainfall_network` | daily rainfall at six stations; the target has short runs and two long blocks, and a gridded product is attached |
| `streamflow_gauges` | daily discharge at four gauges; the target has short runs, long blocks and gaps next to floods; areal rainfall is attached |
| `temperature_network` | daily mean temperature at five stations with different elevations |
| `tide_hourly` | hourly tide gauge record for one year with a 12-day and a 40-day outage and river discharge as a covariate |
| `groundwater_logger` | daily groundwater head with logger failures; rainfall is attached |
| `sediment_samples` | weekly suspended-sediment samples with continuous discharge and turbidity |
| `rating_curve` | daily discharge from stage through a changing rating, with gaugings and a long outage |

An example loads its own recommended settings (target, kind of variable, optional inputs). Loading a new file or example clears every earlier result.

### A2.4 The loaded record

![A loaded file](img/manual/data-loaded.png)

*Figure A2.3. After loading: the summary tiles and the series table.*

Four tiles show the number of **time steps**, the **time step**, the **start** and the **end**. Warnings raised while reading the file appear as notes under the tiles.

### A2.5 The series table

![The series table](img/manual/data-series-table.png)

*Figure A2.4. One row per series.*

| Column | Meaning |
|---|---|
| **Series** | the column name |
| **Missing** | percent missing, with a bar |
| **Min**, **Max** | smallest and largest observed value; check them for impossible values |
| **Looks like** | the variable type guessed from the name, or from the values when the name gives no clue |
| **Gridded product** | tick for a satellite or reanalysis series. It is averaged with other products and is not used as a gauge donor |
| **Leave out** | tick to ignore the series completely |

Series that are not marked as driver, surrogate, rainfall forcing or gridded product are used as **neighbouring stations**.

### A2.6 Choosing the target

![Target and kind of variable](img/manual/data-target.png)

*Figure A2.5. The target and the kind of variable.*

**Series to fill (target)** is the column whose gaps will be filled.

**Kind of variable** selects which methods apply, which transformation and bounds are used, and which metrics matter. The default **auto** uses the detected type, shown under the field. Change it only if the guess is wrong.

| Kind | Typical use | Consequence |
|---|---|---|
| `auto` | | use the detected type |
| `rainfall` | gauge or areal rainfall | non-negative; wet-day behaviour matters; linear interpolation is discouraged |
| `temperature` | air or water temperature | seasonal; elevation lapse-rate methods apply |
| `streamflow` | discharge | log-transformed; rating, recession and rainfall-runoff methods apply |
| `stage` | water level of a river or lake | stage-specific defaults and metrics |
| `groundwater` | well head | slow; rainfall response methods apply |
| `tide` | tidal water level | harmonic analysis applies; **Latitude** helps |
| `sediment` | suspended sediment concentration | log–log rating on discharge or turbidity |
| `salinity` | conductivity or salinity | salinity-specific defaults and metrics |
| `generic` | anything else | only the general-purpose methods |

The previews below show how the choice changes the optional inputs that are offered.

![Target preview for a streamflow record](img/manual/data-target-streamflow.png)

*Figure A2.6. A streamflow target.*

![Target preview for a tide record](img/manual/data-target-tide.png)

*Figure A2.7. A tide target.*

![Target preview for a sediment record](img/manual/data-target-sediment.png)

*Figure A2.8. A sediment target.*

### A2.7 Optional inputs

Open **Optional inputs: driver, surrogate, rainfall, evaporation, latitude, gaugings, stations**. The section opens by itself when the loaded example uses any of them.

![Optional inputs](img/manual/data-optional.png)

*Figure A2.9. The optional inputs of the rainfall example.*

| Field | Used for |
|---|---|
| **Driver series** | a covariate that explains the target: stage for a rating curve, discharge for sediment or tide, rainfall for groundwater, the river for a tide |
| **Surrogate series** | a continuously measured proxy, for example turbidity for suspended sediment |
| **Rainfall forcing** | rainfall that drives the rainfall–runoff methods and the GR4J and linear-reservoir models |
| **Evaporation** | potential evaporation for GR4J; when none is given, a default seasonal curve is used |
| **Latitude in degrees** | the `tide_utide` method, which selects constituents by latitude |
| **Gaugings table** | a file with `date`, `stage`, `discharge` and optionally `u_rel` for rating-curve methods and the **Rating curve** page |
| **Station table** | a file with `station`, `x_km`, `y_km` and optionally `elevation_m` and `area_km2` for distance-, elevation- and area-based methods |

![Optional inputs for a streamflow record](img/manual/data-optional-streamflow.png)

*Figure A2.10. The optional inputs of the streamflow example: rainfall is the forcing.*

After a gaugings or station file is read, a message states the number of rows. These files are cleared when you load a new data file.

### A2.8 Previewing the target

![Target preview chart](img/manual/data-preview.png)

*Figure A2.11. The target series; hatched bands mark gaps.*

The **Target series** chart follows the chosen target; hover to read values and look for outliers, steps or flat segments. Then click **Diagnose the gaps**.

## A3. Step 2: Diagnose

**Diagnose the gaps** reads the pattern of missing values and reports what kind of gaps they are and why they may have occurred. It changes nothing in the data.

![Mechanism decision](img/figures/mechanism-verdict.png)

*Figure A3.1. The mechanism verdict combines four tests, checked in this order ([Chapter 13](#13-gap-diagnosis-and-mechanism-tests)).*

### A3.1 Gap types found

![Summary of the diagnosis](img/manual/diag-summary.png)

*Figure A3.2. Gap types, totals and the mechanism verdict.*

The heading lists the **gap types** found as chips (G1–G15); hover a chip to read its name. The catalogue of types is in [Appendix B](#appendix-b-gap-types) and in the gallery below.

![The fifteen gap types](img/figures/gap-types.png)

*Figure A3.3. The fifteen gap types.*

Four tiles give the **missing** percentage of the target, the number of **gaps (runs)**, the **longest gap** in days and the **time step**.

### A3.2 The mechanism verdict

The **Mechanism** paragraph states whether the gaps look

- **MCAR**, missing completely at random: no dependence found;
- **MAR**, missing at random: related to the season or to other observed series;
- **MNAR**, missing not at random: related to the missing value itself, such as a gauge that fails during floods.

![The mechanism section](img/manual/diag-mechanism.png)

*Figure A3.4. The mechanism section.*

> This can never be proven from the data. GapLens reports what the tests allow and flags a *suspicion* of MNAR when the values beside gaps are extreme. Treat it as a warning flag, not as a conclusion.

Expand **Tests behind the mechanism verdict** to see each test with its statistic and value.

### A3.3 Findings

![Findings table](img/manual/diag-findings.png)

*Figure A3.5. One row per gap type.*

| Column | Meaning |
|---|---|
| **Type** | the code and name of the gap type |
| **Series** | the series in which it was found; the target is highlighted; up to eight are listed, then "+n more" |
| **Strength** | a bar from 0 to 100 %: how clearly the pattern is present |
| **Evidence** | the measurement behind the finding; when several series have the type, expand "n series" for each one |

Network-wide types (G6 monotone dropout, G7 network outage) are found from the group of stations, not from the target alone.

![Findings for the streamflow example](img/manual/diag-findings-streamflow.png)

*Figure A3.6. Streamflow findings, including gaps linked to floods (G10).*

### A3.4 Series and gaps, gap lengths and the monthly heatmap

![Series and gaps](img/manual/diag-series.png)

*Figure A3.7. The target with gaps hatched.*

- **Series and gaps** is the target chart; hatched bands are gaps.
- **Gap lengths** is a histogram of gap lengths in length classes: the number of gaps and the missing steps in each class.
- **When the data are missing** is a heatmap of missing share by year and month; a month that is dark in every year points to seasonal gaps, and one dark year points to a lost year.

![Tide series with its gaps](img/manual/diag-series-tide.png)

*Figure A3.8. An hourly tide record with a 12-day and a 40-day outage.*

### A3.5 All series

![All series](img/manual/diag-allseries.png)

*Figure A3.9. The gap statistics of every loaded series.*

| Column | Meaning |
|---|---|
| **Series** | column name |
| **Missing steps**, **Missing** | count and percent |
| **Gaps** | number of runs of missing values |
| **Longest (days)** | longest run, in days |
| **Median gap (steps)** | median run length in steps |

Compare the target with the others: a donor whose gaps coincide with the target's cannot fill them.

When done, click **Suggest methods**.

## A4. Step 3: Suggest

**Suggest methods** ranks every applicable method for the gap types, gap lengths, available neighbours and variable of your record. The score is **advice before testing**, not a result: the next step tests the methods on your data.

![The suggestion score](img/figures/suggestion-score.png)

*Figure A4.1. The score is a transparent sum of terms ([Chapter 14](#14-method-suggestion-score)).*

![The Suggest page](img/manual/sugg-page.png)

*Figure A4.2. The ranked table with the selection buttons.*

### A4.1 Warnings

Notes at the top warn about methods to avoid. For rainfall, for example, linear interpolation is not recommended because it invents drizzle and distorts wet-day frequency.

### A4.2 Selecting methods

| Button | Action |
|---|---|
| **Select top 3** | ticks the three highest-ranked rows |
| **Select top 8** | ticks the eight highest-ranked rows |
| **Select all listed** | ticks every listed row |
| tick boxes | add or remove single methods; the top five are ticked at first |
| **Compare selected on my data** | takes the ticked methods to the Compare step |

### A4.3 The table

![A method card](img/manual/sugg-card.png)

*Figure A4.3. One row: rank, method, family, score and the reasons.*

| Column | Meaning |
|---|---|
| tick box | include in the comparison |
| **#** | rank by score |
| **Method** | the registry name and its descriptive name |
| **Family** | for example `temporal`, `multistation`, `ml`, `rating` |
| **Score** | the score and a bar relative to the best score |
| **Why** | reasons in plain text; entries in a different colour are warnings (for example a method that extrapolates poorly) |

### A4.4 Methods that cannot run

![Methods that cannot run](img/manual/sugg-unavailable.png)

*Figure A4.4. **n methods cannot run on this data** lists each method with the reason (the first rows are shown).*

Typical reasons: no usable donor (fewer than 30 overlapping steps or correlation below 0.2), no driver or gaugings supplied, too few observations, or a missing optional library (`xgboost`, `lightgbm`, `utide`, `pastas`).

The suggestion order is a starting point. The **Compare** step replaces the defaults with results on your own record.

## A5. Step 4: Compare

**Compare** is the test that matters. GapLens hides known observed values in your record, fills them with each selected method, and scores the result against what was hidden. **Real gaps are never scored**, because their true values are unknown.

![Hold-out designs](img/figures/holdout-designs.png)

*Figure A5.1. The four hold-out designs on one record: blue is kept, orange is hidden for the test, grey is a real gap.*

### A5.1 Settings

![Compare settings](img/manual/comp-config.png)

*Figure A5.2. The comparison settings.*

| Field | Default | Range | Meaning |
|---|---|---|---|
| **Methods** | the methods ticked in Suggest | comma-separated names | which methods to test; **empty** means every applicable method of low or medium cost; methods of high cost run only when named |
| **Repetitions** | 4 | 1–30 | how many times the hiding-and-filling test is repeated with different random placements; more repetitions narrow the uncertainty bands but take longer |
| **Share hidden** | 0.10 | 0.02–0.40 | fraction of the observed values hidden in each repetition |
| **Design** | auto | auto, ladder, match, mnar_upper, sample | how the hidden blocks are chosen |

**Designs.**

| Design | What is hidden | Use it when |
|---|---|---|
| `auto` | `sample` if fewer than 30 % of the steps are observed and the median observed run is at most two steps, otherwise `ladder` | you have no reason to choose |
| `ladder` | blocks of 1, 3, 7, 30 and 90 steps, shared equally | ordinary series; shows how methods degrade with gap length |
| `match` | blocks with the lengths of **your real interior gaps** | you want the test to resemble your gaps |
| `mnar_upper` | the ladder, with block positions drawn preferentially at high values | the mechanism check suspects gaps during floods or surges |
| `sample` | single observed values (25 % of them) | sparse, isolated observations (G15) |

Details and the placement rules are in [§12.2](#122-hold-out-designs).

Click **Run comparison**. A progress bar shows the runs completed, the current method and the elapsed time. The button is disabled while the job runs.

### A5.2 Ranking

![Ranking](img/manual/comp-ranking.png)

*Figure A5.3. The ranking for the `balanced` use case.*

The heading shows the **hold-out design** actually used.

**Use case.** The same test results can be ranked for different purposes. Changing the **Use case** list re-ranks instantly; nothing is recomputed.

| Use case | Emphasises |
|---|---|
| `balanced` | all groups, roughly equally |
| `flood_frequency` | extremes and distribution |
| `water_balance` | volume and pointwise error |
| `drought` | occurrence, spells, extremes, distribution |
| `climate_trend` | trend and temporal behaviour |
| `model_calibration` | efficiency and hydrological signatures |
| `sediment_load` | load and volume |
| `tidal` | tidal and constituent metrics |
| `rating_use` | extrapolation, pointwise and volume error |

The exact weights are in [§12.4](#124-ranking).

![The ranking pipeline](img/figures/ranking-pipeline.png)

*Figure A5.4. How the ranking is computed.*

![Ranking for flood frequency](img/manual/comp-ranking-flood.png)

*Figure A5.5. The same results ranked for `flood_frequency`: methods that reproduce extremes rise.*

**Best for this use case** lists the top methods as green chips. If no method has a usable score, a message says so; try another use case or read the failures table.

**Download HTML report** saves a self-contained report of the diagnosis, suggestions, comparison and settings (see [section A6.4](#a64-downloads)).

**The rank table.** Each cell is the mean rank (1 is best) of the method within a metric group; darker shading means a better rank. The last column, **weighted**, is the weighted mean for the use case. **fill_share** is the share of hidden values that the method filled by itself (1 means all). A method that leaves some values empty, such as a spline limited to short gaps or a rating curve where the stage is missing, is scored with linear interpolation on the rest, as it would be in a fill cascade. **Check `fill_share` before comparing errors**: a method with a low fill share is judged mostly by its fallback.

![Ranking for the tide example](img/manual/comp-ranking-tide.png)

*Figure A5.6. Ranking for the tide example under the `tidal` use case: tidal and constituent groups appear.*

The metric groups are defined in [Chapter 11](#11-metrics).

### A5.3 Error by method

![Error by method](img/manual/comp-error.png)

*Figure A5.7. RMSE with 95 % bootstrap intervals.*

Bars show the RMSE of each method; the orange whiskers are the 95 % bootstrap interval over repetitions. Lower is better. If two intervals overlap strongly, the data do not separate those methods; with few repetitions the whiskers are wide or absent.

### A5.4 Metrics

![Metrics table](img/manual/comp-metrics.png)

*Figure A5.8. The full metrics table, one row per method.*

Every metric of every selected group, averaged over repetitions. Read the columns that matter for your use: for example `extremes` for floods, `volume` for water balance.

![Metrics for the tide example](img/manual/comp-metrics-tide.png)

*Figure A5.9. Tidal metrics.*

### A5.5 RMSE by gap length

![RMSE by gap length](img/manual/comp-bylength.png)

*Figure A5.10. How each method degrades with gap length.*

A table of RMSE for each length class of the hidden blocks (steps). It shows, for example, that linear interpolation is excellent for single missing steps and poor for 90-step blocks, where a seasonal or multi-station method takes over.

### A5.6 Time and failures

![Time and failures](img/manual/comp-timing.png)

*Figure A5.11. Run time per method and failed methods.*

The table lists the seconds each method needed. **Methods that failed** (if any) lists each failure with its error; a failing method does not stop the comparison.

### A5.7 Moving on

**Fill with the best methods** takes the best methods for the current use case, followed by `linear` as a last resort, to the Fill step. It is disabled when there is no best method.

### A5.8 Honest limits

- The test uses your **observed** values, so it says how a method performs where data exist. It cannot prove performance inside a long gap in a different season or flow regime.
- A design that does not resemble your real gaps favours the wrong method. Use `match`, and `mnar_upper` when the mechanism check suggests MNAR.
- Differences smaller than the bootstrap interval are not meaningful.

See [§12.6](#126-limits-of-the-hold-out-test).

## A6. Step 5: Fill

![The fill cascade](img/figures/fill-cascade.png)

*Figure A6.1. Each method fills only what the earlier ones left empty.*

### A6.1 Settings

![Fill settings](img/manual/fill-config.png)

*Figure A6.2. The cascade of methods.*

**Methods in order** is a comma-separated list. The first method fills every gap it can; the next fills what is left; and so on. It is pre-filled with the best methods from the comparison followed by `linear` as a last resort. Without a comparison it starts with the three top-ranked suggestions. Edit it freely; at least one method is required.

Observed values are **never changed**. Every method runs inside the common wrapper of [Chapter 1](#1-how-every-method-runs): transformation, back-transformation, clipping at zero for non-negative variables, and requirement checks.

![The method wrapper](img/figures/method-wrapper.png)

*Figure A6.3. What happens around every method.*

Click **Fill**.

### A6.2 Result

![Fill result](img/manual/fill-result.png)

*Figure A6.4. The result of a fill.*

| Element | Meaning |
|---|---|
| **steps filled** | number of missing steps that received a value |
| **still missing** | steps no method could fill (for example leading gaps beyond the reach of every method) |
| **methods used** | the number of methods that filled at least one step |
| chips | the number of steps each method filled |
| notes | messages from methods, for example a rating extrapolation beyond the highest gauging |
| truth check | for the built-in examples only: RMSE and mean error of the filled steps against the known truth, and the number of steps |
| chart | observed (blue), filled (orange) and, where a method returns one, the interval band around it; hatched bands mark the original gaps |

### A6.3 Reading the filled series

The filled series is an **estimate**. For a long gap it is mainly a statement about typical behaviour. Report the uncertainty bands and the hold-out scores with any quantity computed from it, and keep the flag column.

### A6.4 Downloads

**Download filled table (CSV)** saves a table with these columns:

| Column | Meaning |
|---|---|
| `date` | the time stamp |
| `value` | the observed or filled value |
| `flag` | `observed`, `filled` or `missing` |
| `method` | the method that produced a filled value |
| `lo`, `hi` | lower and upper bound of the method's interval for filled values |

**Download HTML report** (after a comparison) saves one self-contained page with the observed series with the fill, the gap diagnosis, the suggestions before testing, the comparison (ranking, selected metrics, RMSE by gap length, RMSE with 95 % interval, failed methods), the filled series by method, the versions of Python, pandas and numpy, and the settings needed to repeat the analysis.

The report is built in the browser; allow downloads for the page if nothing happens.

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

## A8. Rating curve

Open **Rating curve** in the sidebar. The page fits a stage–discharge curve to gaugings, lets you adjust it by hand against the gaugings, tests whether the rating moves from year to year, and uses the result to fill or convert a record. The methods are in [Chapter 9](#9-rating-curve-methods).

![Forms of rating curve](img/figures/rating-forms.png)

*Figure A8.1. A single power law, two continuous segments, and a moving zero-flow stage.*

### A8.1 Gaugings

![The gaugings card](img/manual/rate-gaugings.png)

*Figure A8.2. The gaugings card.*

| Field | Meaning |
|---|---|
| **Gaugings file** | a CSV or Excel file with columns `date`, `stage`, `discharge` and optionally `u_rel`, the relative uncertainty of each gauging. The *rating curve* and *sediment samples* examples include gaugings. After reading, the number of rows is shown |
| **Stage series in the loaded data (to apply the curve)** | the stage column of the loaded record to which the curve is applied |
| **automatic fit: two segments** | start from a two-segment curve instead of one power law |
| **detect shifts** | let the automatic fit move the zero-flow stage $e$ in time |
| **Fit and open the editor** | fits the curve, then opens the editor and the year-by-year card |

At least eight usable gaugings are needed; rows with non-finite values or discharge $\le 0$ are dropped.

### A8.2 The editor

The curve has one to three segments of the form

$$Q = C\,(h - e)^{n},$$

with $C$ the coefficient, $e$ the stage of zero flow and $n$ the exponent. The heading names the kind of automatic fit used as the starting point and the number of gaugings.

![The whole editor](img/manual/rate-editor.png)

*Figure A8.3. The editor with the automatic single-segment fit: controls and parameters on the left, plot and residuals on the right, statistics and equation below.*

| Control | Action |
|---|---|
| **Start from the automatic fit** | discards your edits and restores the automatic curve |
| **Add segment** | adds a segment (up to three) with a break at the median stage of the gaugings in the top segment |
| **Remove top segment** | removes the highest segment (disabled with one segment) |
| **keep the curve continuous at the breaks (upper C computed)** | when ticked, $C$ of each upper segment is computed so the curve has no jump at the break, and its $C$ boxes are locked |
| **Fit C, e, n to these segments** | least-squares fit in log space to the gaugings of the chosen period, keeping the current breaks |
| **Find the best breaks** | searches the break stages for the number of segments now shown and reports which number of segments the data support |
| **How the segments and breaks are set** | an explanation of the controls |

**Each segment** has a **From stage h** box (the break stage; "lowest" for the first segment) and the three parameters **C (coefficient)**, **e (stage of zero flow)** and **n (exponent)**. Every parameter has a number box *and* a slider; the sliders move the curve while you watch the plot. $C$ is moved on a logarithmic scale.

![Editing a two-segment curve](img/manual/rate-editor-two.png)

*Figure A8.4. A two-segment curve with its break, parameters, statistics and equation.*

#### Fit C, e, n

For each trial $e$ the relation $\ln Q = \ln C + n\ln(h-e)$ is a straight line, so $C$ and $n$ follow in closed form and $e$ is searched. An anchored (continuous) upper segment must pass through the end of the segment below. The exponent must lie between 0.8 and 4.5, otherwise the fit is rejected as not physical. Each segment needs at least four gaugings in the chosen period.

If a segment's exponent is at its limit, a warning says that the break is probably not real.

#### Find the best breaks

![Find the best breaks](img/manual/rate-findbreaks.png)

*Figure A8.5. The result of the break search with the BIC of each number of segments (here the data support one segment).*

Candidate breaks lie between the 12th and 92nd percentile of the gauged stages, with at least six gaugings per segment. The Bayesian information criterion

$$\mathrm{BIC} = n \ln\frac{\mathrm{SSE}}{n} + p\ln n$$

is computed for one, two and three segments, with $p = 3$ per segment plus one per break, minus one per break when the curve is continuous. The **fewest segments whose BIC is within 6 of the lowest** are recommended: each extra segment claims a change of hydraulic control, so only strong evidence (a BIC drop of 6 or more, Kass and Raftery, 1995) adds one. The message states whether to add or remove a segment and press **Find the best breaks** again.

### A8.3 The period of the gaugings

**Gaugings from** and **to** restrict the statistics and the fit to a period. Gaugings outside it are drawn hollow. Use it to build the curve for the present state of the channel.

### A8.4 The plot

![The rating plot](img/manual/rate-plot.png)

*Figure A8.6. Stage against discharge, linear axes.*

| Element | Meaning |
|---|---|
| circles | gaugings, coloured from the first year (blue) to the last (brown); the colour bar names the years |
| solid black line | the manual curve inside the gauged range |
| dashed black line | the curve **above the highest gauging**, which is extrapolated |
| dotted horizontal line | the highest gauging |
| dashed grey line | the automatic fit, for reference |
| dashed orange horizontal line | a break stage |

Hover a circle to read the date, stage, gauged discharge, curve discharge and error.

The **linear axes** and **log-log (straight segments)** options switch the view. On log-log axes each power-law segment is a straight line and the vertical axis is $h-e$ of the first segment.

![Log-log view](img/manual/rate-loglog.png)

*Figure A8.7. The log-log view makes the segments straight.*

### A8.5 Residuals and statistics

![Residuals](img/manual/rate-residuals.png)

*Figure A8.8. Percent deviation of each gauging from the curve, against stage.*

The residual plot shows $100\,(Q_{\text{gauged}} - Q_{\text{curve}})/Q_{\text{curve}}$ against stage, with the $\pm5\,\%$ and $\pm10\,\%$ bands shaded. A good curve scatters evenly around zero; a curved pattern means a segment or a break is missing.

![Statistics and equation](img/manual/rate-stats.png)

*Figure A8.9. Statistics and the equation.*

| Tile | Meaning |
|---|---|
| **gaugings used** | gaugings in the chosen period |
| **mean deviation** | mean of the percent deviations |
| **standard error** | root mean square of the deviations with $3$ parameters per segment removed from the degrees of freedom |
| **within ±5 %**, **within ±10 %** | share of gaugings close to the curve |

Below the tiles the equation is written out, with the break stage of each segment.

### A8.6 Using the curve

| Control | Action |
|---|---|
| **use this curve as the method rating_manual in Compare and Fill** | makes the curve a method called `rating_manual`; tick it before **Compare** or **Fill** |
| **Fill discharge gaps with this curve** | ticks the option, sets the Fill cascade to `rating_manual` and opens **Fill** (needs the discharge record loaded) |
| **Apply to the stage series** | converts the stage series chosen above to discharge and charts it against the automatic fit; a note gives the percentage of the stage record above the highest gauging, which is extrapolated |
| **Download rating table (CSV)** | a table of stage and discharge in regular steps up to 15 % above the highest stage, with a column marking extrapolated rows and the equation as a comment |
| **Copy equation** | copies the equation text to the clipboard |

![Applying a curve to the stage series](img/manual/rate-apply.png)

*Figure A8.10. The stage series converted to discharge, manual curve against the automatic fit.*

### A8.7 Year by year

Alluvial channels scour and silt, so the rating moves from year to year; many agencies set a new curve every hydrological year. The **Year by year** card fits one curve per year with enough gaugings; other years borrow one.

![Forms of the year-by-year rating](img/manual/rate-yearly.png)

*Figure A8.11. The year-by-year card, with the curves, the fixed-stage chart and the table.*

| Field | Options | Meaning |
|---|---|---|
| **Year starts in** | January to December | the first month of the year; April is the BWDB hydrological year, January the calendar year |
| **Curve for each year** | *shared shape, own e each year* (recommended); *own C, e and n each year* | with the shared shape, $C$ and $n$ are fitted on all years and only $e$ differs; this needs fewer gaugings and keeps the flood part of the curve from one year's few high gaugings. With own curves each year needs gaugings over at least 30 % of the gauged stage range |
| **Segments per curve** | 1 (one power law); 2 (break found from the gaugings) | two segments add a continuous second segment above a break, for a change of control such as the river leaving its banks |
| **Gaugings needed for a year's own curve** | 4–60, default 8 | the minimum number of gaugings |
| **Years without their own curve use** | the nearest year's curve; the previous year's curve (in force until a new one); a blend of the years before and after | the borrowing rule; the blend interpolates $\ln Q$ between the fitted years before and after, weighted by distance in years, and on a tie the nearest rule takes the earlier year |

Click **Fit a curve for each year**.

The result shows three tiles (years with their own curve, years borrowing a curve, and the discharge range at a fixed stage across the years), two charts and a table.

| Element | Meaning |
|---|---|
| **Curves by year** | every year's curve with the gaugings, coloured by year |
| **Discharge at a fixed stage** | the discharge each year's curve gives at the median gauged stage; filled markers are own curves, hollow ones are borrowed. A steady trend means the channel is changing; a jump points to a scour or siltation event |
| table | per year: gaugings, stage range, $C$, $e$, $n$, break stage $h$, standard error (%) and bias (%), and whether the curve is the year's own or borrowed |
| **Open in editor** | loads that year's curve into the editor above |

**Test 1 against 2 segments on the record** hides parts of the discharge record and refills them, with three repetitions, once with one segment and once with two. It reports the RMSE and NSE of each; two segments count as better only if they lower the RMSE by at least 3 %, otherwise the simpler curve is kept. It needs the discharge record loaded with the stage as the driver.

The final controls are **use the year-by-year curves as the method rating_yearly in Compare and Fill**, **Fill discharge gaps year by year** (sets the Fill cascade to `rating_yearly` and opens **Fill**) and **Apply to the stage series**, which charts the year-by-year discharge against one curve for all years.

## A9. The Methods page

Open **Methods** in the sidebar. It shows the catalogue behind the suggestions: what each method is for and where it stops working. It needs no loaded data.

![The method catalogue](img/manual/methods-catalogue.png)

*Figure A9.1. The filterable catalogue.*

### A9.1 Filtering

Type in **Filter** to keep only the rows that contain the text in the method name, its description, its family, its variables or its best-for gap types. Examples: `rain`, `tide`, `kriging`, `G3`. The counter shows how many of the methods match.

### A9.2 Columns

| Column | Meaning |
|---|---|
| `id` | the name used in **Methods** fields of Compare and Fill and in Python |
| `name` | the descriptive name |
| `family` | temporal, timeseries, multistation, ml, rainfall, temperature, streamflow, sediment, rating, tidal, groundwater and so on |
| `variables` | the kinds of variable the method applies to |
| `best_for` | the gap types (G1–G15) and tidal or other codes the method is built for |
| `cost` | low, medium or high; methods of high cost run in Compare only when named |
| `library` | the package a method needs beyond the core set (blank if none) |
| `limits` | the main limitation, in a sentence |

The catalogue lists 82 methods: 78 that use only the core libraries and 4 that need an optional library (`xgboost`, `lightgbm`, `utide` or `pastas`). Every equation and assumption is in Part II; Appendix A lists the methods by chapter.

### A9.3 Gap types

![The gap types table](img/manual/methods-gaptypes.png)

*Figure A9.2. The gap-type codes.*

Below the catalogue, **Gap types** lists the codes G1–G15 with their names. The version of GapLens is shown at the foot.

## A10. The Python package

The same code is available as a Python package (Python 3.10 or later). The interface of the browser app is a thin layer over the functions below.

![The Python workflow](img/figures/workflow.png)

*Figure A10.1. Each step of the workflow is one function.*

### A10.1 Installation and the local app

```sh
python -m pip install .
python -m unittest discover -s tests
python -m gaplens.webapp
```

The last line serves the app at <http://127.0.0.1:8765/> (`--port` changes the port, `--no-browser` suppresses opening a tab). Extras: `pip install ".[full]"` adds the optional libraries; see the [installation guide](INSTALL.md).

### A10.2 Gap filling

```python
from gaplens.samples import sample
from gaplens.service import build_task, run_profile, run_suggest, run_compare, run_fill

s = sample("rainfall_network")
df, settings = s["df"], s["settings"]

series, others, ctx = build_task(df, **settings)             # step 1: choose target and variable
prof = run_profile(df, ctx, others)                          # step 2: diagnosis
sg   = run_suggest(prof, series, others, ctx)                # step 3: ranked advice
res  = run_compare(series, others, ctx, methods=sg.top(3))   # step 4: hold-out comparison
out  = run_fill(series, others, ctx, methods=res.best(n=3))  # step 5: filled table

print(res.best(n=3))
print(out.head())      # columns: value, flag, method, lo, hi
```

| Function | Arguments that matter | Returns |
|---|---|---|
| `read_table(path)` | `date_col`, `dayfirst` | a data frame and an info dictionary |
| `build_task(df, target=, variable=)` | `driver`, `surrogate`, `precip`, `pet`, `product`, `latitude`, `exclude`, `stations`, `gaugings`, `areas`, `seed` | the target series, the other series and the context |
| `run_profile(df, ctx, others)` | | the diagnosis (gap types, mechanism, statistics) |
| `run_suggest(prof, series, others, ctx)` | `include_slow` | the ranked methods with reasons; `.top(n)` returns names |
| `run_compare(series, others, ctx)` | `methods`, `n_rep` (4), `frac` (0.10), `design`, `seed`, `exclude_cost` | the comparison; `.best(n=)` returns the best methods for the preset |
| `run_fill(series, others, ctx, methods)` | `params`, `intervals` | a data frame with `value`, `flag`, `method`, `lo`, `hi` |

For your own file:

```python
from gaplens.service import read_table, build_task
df, info = read_table("my_data.csv")
series, others, ctx = build_task(df, target="Q", variable="streamflow", precip="P")
```

`examples/validate_usgs.py` shows an independent outer hold-out on a real record.

### A10.3 Validation and calibration

```python
from gaplens import calval

al   = calval.align(obs, sim)                       # lag, unit factor, datum offset
rep  = calval.validate(obs, sim)                    # metrics, intervals, ratings
print(rep.summary())
tab  = calval.compare_corrections(obs, sim)         # cross-validated corrections; 'recommended' column
model = calval.gr4j_model()
out  = calval.run_calval(model, {"P": rain, "E": pet}, obs, scheme="differential")
print(out.summary())
```

The qualitative thresholds are held in `calval.THRESHOLDS` and can be edited. To calibrate your own function use `calval.custom_model(fn, names, bounds, log=())`, where `fn(theta, forcing)` returns an array the length of the record.

### A10.4 The flag column

`flag` is `observed`, `filled` or `missing` for every step. **Always keep it** when a filled series is used downstream; computing a statistic from `value` alone hides which part of it is estimated.

## A11. Limits and troubleshooting

### A11.1 Limits of the browser version

- The methods that need `xgboost`, `lightgbm`, `utide` or `pastas` load those libraries on the first start, which adds to the download. If a library cannot be loaded, its method is listed as unavailable with the reason. The Python package uses the libraries you install with `pip install ".[full]"`.
- Everything runs on one thread. A long comparison keeps the browser busy; the progress bar still updates.
- Heavy methods (random forest, MICE, state-space models) are slower than in desktop Python.
- Very large files are limited by browser memory.
- The first start downloads about 60 MB and needs an internet connection (packages come from `cdn.jsdelivr.net`); later starts use the cache.

### A11.2 What the results can and cannot show

- Observed values are **never changed**; filled values are estimates.
- The **mechanism diagnosis** can show that missingness relates to observed information. It cannot prove that it does *not* relate to the missing values themselves.
- **Hold-out scores** describe performance on hidden *observed* values. They estimate performance on real gaps; they do not guarantee it, especially for gaps in another season or flow regime.
- No method recovers information that is not in the data. For long gaps a filled series mostly states typical behaviour.

### A11.3 Troubleshooting

| Symptom | Cause and remedy |
|---|---|
| The page appears but buttons do nothing, or the progress card never finishes | You opened `index.html` directly. Use `start_local.bat` or `python3 serve.py` and open <http://localhost:8000/>. |
| "Starting GapLens" stays for a long time on first run | The browser is downloading about 60 MB. It needs an internet connection the first time. |
| The page is blank or old content shows after an update | Hard-refresh with Ctrl+F5 to clear the cache. |
| A method is missing from the Suggest table | It cannot run on this data or in this build; see **n methods cannot run on this data** at the foot of Suggest for the reason. |
| A method fails in Compare | It is listed under **Methods that failed** with its error; the other methods are unaffected. |
| Comparison is slow | Name fewer methods, lower **Repetitions**, or use the Python package. |
| Gaps coded as `-999` or `0` are not treated as missing | Run **Diagnose**; it detects such codes (G12) and reports them under the findings. |
| **Fill with the best methods** is disabled | No method had a usable score for the current use case. Choose another use case or read **Time and failures**. |
| **Apply to the stage series** says to choose a stage series | Select the stage column in **Stage series in the loaded data** at the top of the Rating curve page. |
| Calibration takes a long time | Lower **Runs**, choose a simpler scheme such as `split_sample`, or use the Python package. |
| Download does nothing | Allow downloads for the page in your browser. The file is built in the browser and saved locally. |

For bugs and questions, see [CONTRIBUTING.md](../CONTRIBUTING.md). To cite GapLens, use [CITATION.cff](../CITATION.cff).

# Part II. Methods reference

This reference documents every method, equation, test and metric in GapLens, as **implemented in the code** (`src/gaplens/`). Where an implementation departs from the textbook form — a log transform, a fallback, a safeguard — the departure is stated. Part I explains how to *use* the tool; this part explains what it *computes*.

## How to read this part

- **Chapter 1** describes what happens to every method before and after it runs (transformation, bounds, uncertainty, requirement checks). It applies to all later chapters.
- **Chapters 2–10** describe the methods by family. Each entry gives the idea, the equations, the assumptions, the parameters, and when it fails.
- **Chapters 11–15** describe how GapLens measures, compares, recommends and validates: metrics, hold-out designs and ranking, gap-type and mechanism diagnosis, the suggestion score, and validation, calibration and corrections.
- **Appendices** list the method catalogue, the gap types G1–G15 and the notation.

## Scope and limits

- Observed values are **never changed**. Methods only fill missing steps.
- No method recovers information that is not in the data. A filled value is an estimate; for long gaps it is mainly a statement about typical behaviour. Report the uncertainty bands and the hold-out scores with any filled series.
- The **mechanism diagnosis** can show that missingness is related to observed information; it cannot prove that it is *not* related to the missing values themselves (MNAR).
- Hold-out scores describe how methods performed on **hidden observed values** of your series. They are an estimate of performance on real gaps, not a guarantee.

## Notation

See Appendix C. Time is indexed by $t$, the target series is $y_t$, donors or drivers are $x_t$, and hats denote estimates.

---

## 1. How every method runs

All gap-filling methods share one wrapper (`gaplens.methods.base`). Understanding it explains behaviour common to every method below.

### 1.1 Contract

A method is a function `fn(series, others, ctx, **params)`. It receives the target series with `NaN` at the gaps, a table of other series (neighbouring stations, gridded products, drivers) on the same time index, and a context object (variable type, target name, station coordinates, catchment areas, seed). It returns the series with the gaps it can fill, optionally with a lower and an upper bound. **Positions a method cannot fill stay `NaN`**, so the next method in a fill cascade can handle them.

> **Observed values are never changed.** After every method, the wrapper restores the original value at every observed step: $\hat y_t = y_t$ if $y_t$ is observed.

### 1.2 Transformation

Streamflow, sediment and discharge are strongly skewed, so for these variables GapLens works on a logarithmic scale by default (`transform = "auto"`):

$$z = \ln\bigl(\max(y,0) + c\bigr), \qquad c = 0.01\,\bar y_{+}$$

where $\bar y_{+}$ is the mean of the strictly positive observed values (or $10^{-3}$ if there are none). The offset $c$ keeps zero values finite. Results are mapped back with

$$y = \max\bigl(e^{z} - c,\;0\bigr).$$

The same transform is applied to the other series passed to the method. Rainfall, temperature, tide and groundwater are not transformed by default. A method can switch the transform off if it handles its own scale (the sediment and rating-curve methods do). A `transform` parameter (`log`, `sqrt` or `none`) overrides the default. For $\sqrt{\ }$ the transform is $z=\sqrt{\max(y,0)}$ and the inverse is $z^2$.

> **Consequence.** A method that is linear in $z$ is a *geometric* (multiplicative) estimator in $y$. Back-transforming the mean of $z$ gives roughly the median of $y$, not its mean, which can bias totals low. The sediment rating methods correct for this explicitly (see [Chapter 8](#8-sediment-concentration-methods)).

### 1.3 Physical bounds

For rainfall, streamflow, sediment and discharge the output is clipped at zero (or at a user-supplied `lower`); an `upper` bound can also be set. Bounds are applied to the estimate and to its interval.

### 1.4 Uncertainty bounds

Methods flagged *uncertainty* return a lower and upper bound, usually

$$\hat y_t \pm 1.96\,\hat\sigma_t.$$

The meaning of $\hat\sigma_t$ differs by method (a Kalman smoother variance, a residual standard deviation, a Gaussian-process predictive deviation, an ensemble spread) and is stated in each entry. These are **not** all calibrated prediction intervals. The comparison step (Chapter 12) evaluates interval coverage where it can.

### 1.5 Requirements (applicability)

Before a method runs, GapLens checks its declared requirements. A method that fails is reported as *not applicable* with the reason, and is skipped.

| Requirement | Test |
|---|---|
| `series` | at least 10 observed values |
| `years>=k` | observed span (including the last step) at least $k$ years |
| `donor` / `neighbors` | at least one *usable donor*: another series (not a gridded product) with at least 30 overlapping observed steps, non-zero variance in the overlap, and Pearson correlation $r \ge 0.2$ with the target |
| `neighbors>=2` | at least two usable donors |
| `stations`, `stations>=2` | as above, excluding products and covariates |
| `coords` | coordinates for the target and all donors |
| `areas` | catchment areas for the target and donors |
| `product` | a gridded or reanalysis series flagged as a product |
| `forcing` | a rainfall series to drive a model |
| `elevation` | station elevations |
| `gaugings` | a stage-discharge gauging table |
| `manual_rating` | a rating set in the Rating-curve editor |
| `driver`, `surrogate`, `pair` | a stage/discharge driver, a surrogate (such as turbidity), or a paired series |

A method is also skipped if it is not designed for the variable (for example a tidal method on rainfall) or if its status is `unavailable` (its optional library is not installed).

### 1.6 Time step

Many methods adapt to the time step. GapLens estimates the number of steps per day, $s = 1\,\mathrm{day} / \mathrm{median}(\Delta t)$: $s = 1$ for daily data, $s = 24$ for hourly data. "Sub-daily" below means $s > 1.5$.

### 1.7 Shared helpers

- **Calendar features**: $\sin(2\pi\,\mathrm{doy}/365.25)$ and $\cos(2\pi\,\mathrm{doy}/365.25)$, where doy is the day of year plus hour/24; for sub-daily data also $\sin(2\pi h/24)$ and $\cos(2\pi h/24)$ with $h$ the hour of day.
- **Gap edges**: for every step, the previous and next observed values and the distances to them in steps. Used by methods that blend towards the gap ends.
- **Fourier design matrix** (used by harmonic regression, ARIMA and the state-space model): columns $1$, optionally $t$ (years since the start), and for $k = 1,\dots,K_y$

$$\sin\!\Bigl(\tfrac{2\pi k\,\mathrm{doy}}{365.25}\Bigr),\quad \cos\!\Bigl(\tfrac{2\pi k\,\mathrm{doy}}{365.25}\Bigr),$$

and for sub-daily data, for $k = 1,\dots,K_d$, $\sin(2\pi k h/24)$ and $\cos(2\pi k h/24)$. Defaults are $K_y = 3$ and $K_d = 2$.

## 2. Temporal methods (the series alone)

These methods use only the target series. They need no neighbours, so they are always available, but they cannot recover information that is absent from the record itself. Notation: $t_a$ and $t_b$ are the nearest observed times before and after a gap, $y_a$ and $y_b$ the values there.

![Several methods on one gap](img/figures/methods-on-gap.png)

*Figure 2.1. Six methods fill the same six-day gap of the temperature example, whose true values are known. Interpolation follows the straight path between the gap edges; the seasonal and neighbour methods add information from outside the gap.*

### 2.1 `locf` — last or next value carried

Forward-fill from the last observation, then back-fill the leading edge:

$$\hat y_t = y_a \quad (\text{or } y_b \text{ if no earlier value exists}).$$

An optional `limit` bounds how many steps are carried. Suitable only for isolated points (G1) or for variables that change slowly and step-wise (a reservoir level). It flattens variability and biases variance low in longer gaps.

### 2.2 `linear` — linear interpolation

Time-weighted linear interpolation between the two nearest observations:

$$\hat y_t = y_a + (y_b - y_a)\,\frac{t - t_a}{t_b - t_a}.$$

Before the first and after the last observation the nearest value is carried. An optional `max_gap` limits the number of steps filled. Linear interpolation is hard to beat for isolated points and very short runs of smooth variables (temperature, water level) and is the default last resort in a cascade. **It is not recommended for rainfall**: it invents light drizzle across dry spells and destroys wet-day frequency. Over long gaps it produces a featureless straight line and underestimates variance.

### 2.3 `pchip` — monotone cubic interpolation

Piecewise cubic Hermite interpolation (Fritsch and Carlson, 1980) through the observed points. Slopes at the knots are chosen so that the interpolant is monotone between observations and never overshoots them. Outside the observed range the nearest value is carried. Better than a plain cubic spline across a gap with a one-sided trend because it cannot overshoot; like all interpolants it fills only what lies between two observations.

### 2.4 `akima` — Akima interpolation (gaps up to 7 days)

Akima (1970) piecewise cubic interpolation, whose local slope is estimated from neighbouring points only, which reduces the wiggling of a global spline. **Gaps longer than `max_gap_days` (default 7 days) are left empty** for the next method, because Akima and spline curves are not bounded by the gap end points and can swing far outside the plausible range over long gaps. Fewer than four observed values: linear interpolation is used.

### 2.5 `spline` — cubic spline (gaps up to 7 days)

Natural cubic spline through the observed points ($S''=0$ at both ends of the record), no extrapolation outside the record (the nearest value is carried). As for Akima, gaps longer than `max_gap_days` (default 7 days) are left for the next method. The recorded USGS example in `examples/` shows the practical effect: a spline limited to short gaps fills fewer values than linear interpolation, so its error must be read together with its coverage (`fill_share`).

### 2.6 `moving_mean`, `moving_median` — moving-window fill

A centred window of $w = \max\bigl(3,\ \mathrm{round}(d \cdot s)\bigr)$ steps, where $d$ is `window_days` (default 7) and $s$ the steps per day. Each missing value is replaced by the mean (or median) of the available values in the window:

$$\hat y_t = \operatorname{mean}\{\,y_u : |u - t| \le w/2,\ y_u\ \text{available}\}.$$

If gaps remain (a gap wider than the window), the window is doubled and the pass repeated, up to eight times, with earlier estimates counting as values in later passes. A final forward/back-fill clears any leftover. Smooths strongly; the median variant is robust to isolated spikes.

### 2.7 `climatology_mean`, `climatology_median` — seasonal climatology

For daily data the climatological value for each day of the year ($d \in 1,\dots,365$; day 366 is merged with 365) is the mean (or median) of the observed values on that day over all years,

$$\bar y_d = \operatorname{mean}\{\,y_t : \mathrm{doy}(t) = d\,\},$$

circularly smoothed over `smooth_days` (default 7) so that the seasonal cycle wraps at the year end. For sub-daily data the key is day of year *and* hour. Missing values are replaced by $\bar y_{d(t)}$ and any remaining holes are linearly interpolated. Requires at least three years. This is the sensible choice for long blocks (G3), seasonal windows (G4) and leading/trailing gaps (G5) when nothing better is available, but it reproduces **no weather**: it returns the typical value for the season, so extremes, wet spells and floods are not recovered and the variance of the filled stretch is far too small.

### 2.8 `harmonic_regression` — Fourier regression

Ordinary least squares of the observed values on the Fourier design matrix of [§1.7](#17-shared-helpers):

$$y_t = \beta_0 + \beta_1 t_{\mathrm{yr}} + \sum_{k=1}^{K_y}\bigl[a_k \sin(2\pi k\,\mathrm{doy}/365.25) + b_k \cos(2\pi k\,\mathrm{doy}/365.25)\bigr] + \varepsilon_t,$$

with $K_y = 3$ and a linear trend by default (and $K_d = 2$ diurnal harmonics for sub-daily data). Missing values are filled with the fitted value $\hat y_t = \mathbf{x}_t^{\top}\hat{\boldsymbol\beta}$. The returned bounds are $\hat y_t \pm 1.96\,\hat\sigma$ where $\hat\sigma$ is the **residual standard deviation over the observed steps**. This is a constant band, not a prediction interval that widens with uncertainty in $\hat{\boldsymbol\beta}$. Requires two years. Like the climatology it carries no weather.

### 2.9 `stl_interp` — seasonal-trend decomposition

Alternates STL decomposition (Cleveland et al., 1990) with residual interpolation:

1. Start from a linearly interpolated series $w$.
2. Fit STL to $w$, giving trend $T$ and seasonal $S$; set $C = T + S$.
3. Compute the residual $r_t = y_t - C_t$ at observed steps; linearly interpolate $r$ across the gaps.
4. Set the gaps of $w$ to $C_t + \tilde r_t$; repeat three times.

The seasonal period is 365 for daily data longer than two years, the number of steps per day for sub-daily data, and $\max(7, n/4)$ otherwise. An optional `tau` damps the interpolated residual with $\exp(-d/\tau)$, with $d$ the distance to the nearest observation. Needs two years. Good for long gaps in strongly seasonal records, where it keeps both the seasonal shape and the local anomaly near the gap ends; far from the ends the estimate relaxes to trend plus season.

**References.** Akima, H. (1970), J. ACM 17(4), 589–602. Fritsch, F. N. and Carlson, R. E. (1980), SIAM J. Numer. Anal. 17(2), 238–246. Cleveland, R. B. et al. (1990), J. Official Stat. 6(1), 3–73.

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

## 11. Metrics

The comparison step ([Chapter 12](#12-hold-out-comparison-and-ranking)) scores every method by hiding observed values, filling them, and comparing the filled values $s_i$ with the hidden truth $o_i$. Metrics come in **groups**. A metric is named `group.metric` (for example `pointwise.rmse`).

**Scope.** *Hidden-scope* groups judge only the hidden steps (the filled values). *Full-scope* groups judge the whole record after filling, with the truth record as reference, so they measure what filling does to statistics of the series (trend, persistence, signatures). Pairs with a non-finite truth or fill are never scored.

**Direction.** For ranking, each metric is turned into a **loss** (smaller is better):

| Direction | Meaning | Loss |
|---|---|---|
| `min` | smaller is better | $x$ |
| `zero` | signed error, best at 0 | $\lvert x\rvert$ |
| `one` | ratio, best at 1 | $\lvert x - 1\rvert$ |
| `max` | larger is better | $-x$ |

Metrics with no direction are reported but not ranked. Below, $n$ is the number of scored steps, $\bar o$ the mean of the truth, and $\sigma_o$ its standard deviation.

### 11.1 Hidden-scope groups

**`pointwise`**

$$\mathrm{RMSE} = \sqrt{\tfrac1n\sum(s_i - o_i)^2},\quad \mathrm{MAE} = \tfrac1n\sum|s_i - o_i|,\quad \mathrm{bias} = \tfrac1n\sum(s_i - o_i),$$

$$\mathrm{PBIAS} = 100\,\frac{\sum(s_i - o_i)}{\sum o_i},\quad \mathrm{NRMSE} = \frac{\mathrm{RMSE}}{\max o - \min o},$$

$$\max\text{-error} = \max|s_i - o_i|.$$

**`efficiency`**

$$\mathrm{NSE} = 1 - \frac{\sum(s_i - o_i)^2}{\sum(o_i - \bar o)^2}\qquad(\text{Nash and Sutcliffe, 1970}).$$

The **Kling–Gupta efficiency** combines correlation $r$, a variability ratio $\alpha$ and a bias ratio $\beta$:

$$\mathrm{KGE} = 1 - \sqrt{(r-1)^2 + (\alpha-1)^2 + (\beta-1)^2},\quad \beta = \frac{\bar s}{\bar o},$$

with $\alpha = \sigma_s/\sigma_o$ in the original form (Gupta et al., 2009; `kge`, `kge_r`, `kge_alpha`, `kge_beta`) and $\alpha = (\sigma_s/\bar s)/(\sigma_o/\bar o)$, the ratio of coefficients of variation, in the 2012 form (`kge2012`, `kge2012_gamma`; Kling et al., 2012). The **non-parametric KGE** (`npkge`; Pool et al., 2018) uses Spearman's $\rho$ for $r$ and replaces $\alpha$ by $1 - \tfrac12\sum_k |\hat f^s_k - \hat f^o_k|$, the difference of the normalised, sorted values (flow-duration curves). Willmott's index of agreement,

$$d = 1 - \frac{\sum(s_i - o_i)^2}{\sum\bigl(|s_i - \bar o| + |o_i - \bar o|\bigr)^2},$$

and **log-NSE** (`log_nse`), the NSE of $\ln(x + \epsilon)$ with $\epsilon = 0.01\,\bar o$, which weights low values, complete the group. Log-NSE is undefined if any value is negative.

**`correlation`**: Pearson, Spearman and Kendall coefficients between $s$ and $o$ (need at least four pairs with non-constant values).

**`distribution`**: the Kolmogorov–Smirnov statistic `ks`; the **quantile errors** $\bigl(Q_p(s) - Q_p(o)\bigr)/\sigma_o$ at $p = 0.05, 0.25, 0.5, 0.75, 0.95, 0.99$; the flow-duration-curve volume biases (percent, on values sorted in decreasing order) `fhv` (top 2 %), `fmv` (the 20–70 % exceedance segment) and `flv` (the lowest 30 %); the variance ratio $\sigma^2_s/\sigma^2_o$; and the difference of skewness. A good filling method keeps the distribution, not just the mean.

**`extremes`**: the peak error $(\max s - \max o)/|\max o|$ and the minimum error. When the hidden values form contiguous blocks, for each block of at least two steps with a positive peak: the relative **block peak error** $(\max s_b - \max o_b)/\max o_b$, its absolute value, and the **peak timing error** (absolute difference of the step index of the block maxima), averaged over blocks. If a high-flow threshold exists (default: the 95 % quantile of the truth), the error in the number of steps exceeding it.

**`volume`**: total volume error $100\,(\sum s - \sum o)/|\sum o|$ (`total_err_pct`).

**`occurrence`** *(rainfall only)*: with wet-day threshold $\theta$ (default 0.1 mm), a contingency table of hits $H$, misses $M$, false alarms $F$ and correct negatives $N$ gives the probability of detection $H/(H+M)$, false-alarm ratio $F/(H+F)$, critical success index $H/(H+M+F)$ and the Heidke skill score

$$\mathrm{HSS} = \frac{2(HN - MF)}{(H+M)(M+N) + (H+F)(F+N)},$$

together with the error of wet-day frequency and of mean wet-day amount.

**`probabilistic`**: for methods that return an interval $[lo, hi]$ ([§1.4](#14-uncertainty-bounds)): the **coverage** (share of hidden truths inside the interval; compare with the nominal level) and the mean interval width. Added automatically when the method returns an interval.

**`extrapolation`**: needs a driver (stage, discharge). With the driver range $[h_{\min}, h_{\max}]$ covered by the calibration data (the gaugings if supplied, else the observed pairs), steps outside the range are "outside". Reports the share outside and, for inside and outside separately, RMSE and PBIAS (at least three steps each). Reveals rating-curve extrapolation errors that an overall RMSE would hide.

**`load`** *(sediment)*: the mass load per step is $L = k\,C\,Q$ with $k = 0.0864\,\Delta t$ (t/day for $C$ in mg/L and $Q$ in m³/s, $\Delta t$ the step in days). Reports the total load error in percent and the RMSE of load.

**`tidal`** *(tide)*: on hidden blocks that span at least 1.1 tidal cycles (12.42 h), peaks of the truth are located (prominence at least 5 % of the block range, spaced at least half a cycle) and the filled series is searched within ±0.25 cycle for its own extremum. Reports the mean absolute and signed error of **high-water and low-water height**, the mean absolute timing error in hours, and the error of the **daily tidal range** (peak-to-peak over 24.84 h windows).

### 11.2 Full-scope groups

These compare the whole record after filling with the truth record and need enough data.

**`temporal`**: the variance ratio of the whole record, and the error of the autocorrelation at lags 1, 2, 3 and 7 steps, $\hat\rho_k(\text{filled}) - \hat\rho_k(\text{truth})$. Interpolation tends to raise autocorrelation and lower variance.

**`trend`** (needs at least six years): the Sen slope difference of annual means, the Mann–Kendall $\tau$ difference, and the annual variance ratio. The **Sen slope** is the median of $(y_j - y_i)/(j - i)$ over all pairs (Sen, 1968). These show whether filling manufactures or hides a trend.

**`signatures`** (streamflow and similar; needs at least 100 values): difference of the **baseflow index** from the Lyne–Hollick filter (Lyne and Hollick, 1979; $\alpha = 0.925$, three passes), the relative difference of the **Richards–Baker flashiness**, $\sum|Q_t - Q_{t-1}|/\sum Q_t$ (Baker et al., 2004), and the difference of the flow-duration-curve mid-slope, $\ln Q_{33} - \ln Q_{66}$.

**`spells`** *(rainfall)*: the error of mean wet-spell and dry-spell length and of wet-day frequency over the whole record.

**`constituents`** *(tide; needs 15 days)*: M2, S2, N2, K1 and O1 are fitted by least squares to the truth and to the filled record; reports the amplitude and phase errors (degrees, wrapped to ±180°). Shows whether the filled record keeps the tide.

### 11.3 Default groups by variable

| Variable | Groups |
|---|---|
| rainfall | pointwise, efficiency, correlation, distribution, extremes, volume, occurrence, spells, temporal, trend |
| streamflow | pointwise, efficiency, correlation, distribution, extremes, volume, temporal, trend, signatures |
| all others | pointwise, efficiency, correlation, distribution, extremes, volume, temporal, trend |

Added automatically: `extrapolation` when a driver is set, `load` for sediment with a driver, `tidal` and `constituents` for tide. `occurrence` and `spells` are removed for variables other than rainfall.

**References.** Nash, J. E. and Sutcliffe, J. V. (1970), J. Hydrol. 10, 282–290. Gupta, H. V. et al. (2009), J. Hydrol. 377, 80–91. Kling, H., Fuchs, M. and Paulin, M. (2012), J. Hydrol. 424–425, 264–277. Pool, S., Vis, M. and Seibert, J. (2018), Hydrol. Sci. J. 63, 1941–1953. Willmott, C. J. (1981), Phys. Geogr. 2, 184–194. Sen, P. K. (1968), J. Am. Stat. Assoc. 63, 1379–1389. Lyne, V. and Hollick, M. (1979), Hydrology and Water Resources Symposium. Baker, D. B. et al. (2004), J. Am. Water Resour. Assoc. 40, 503–522. Heidke, P. (1926), Geogr. Ann. 8, 301–349.

## 12. Hold-out comparison and ranking

No method is best everywhere. The **Compare** step tests every applicable method on **your own data**: observed values are hidden, each method fills them, and the filled values are scored against the truth that is still known ([Chapter 11](#11-metrics)). Real gaps are never scored, because their truth is unknown.

### 12.1 Which methods run

Each method's requirement checks ([§1.5](#15-requirements-applicability)) are applied first. When no methods are named, every applicable method of cost *low* or *medium* runs; methods of cost *high* run only when named. A method whose requirements are not met (no usable donor, too few observations, missing driver or gaugings, an optional library that is not installed) is **skipped**, and the reason is listed. A method that fails during a test is recorded as an error and does not stop the comparison.

### 12.2 Hold-out designs

A repetition hides a set of blocks of observed values. Several repetitions with different random placements (default 5 in the library, 4 in the app) give bootstrap intervals. Blocks are separated by a margin of one free step.

| Design | What is hidden | Used when |
|---|---|---|
| `ladder` | blocks of 1, 3, 7, 30 and 90 steps; about 10 % of the observed values in total, shared equally among the lengths | default for ordinary series |
| `match` | blocks drawn at random from the **lengths of your real interior gaps**, until 10 % of the observed values are hidden | to test on the gap lengths you actually have |
| `mnar_upper` | the ladder, but block positions are drawn with probability $\propto e^{8\,p}$, where $p$ is the highest percentile rank in the block | to test missingness that favours high values (MNAR; the placement is an *assumed* mechanism) |
| `sample` | **single observed values**: 25 % of the observed samples (at least 3, always leaving at least 8) | sparse, isolated observations (G15) |
| `auto` | `sample` if fewer than 30 % of the steps are observed and the median observed run is at most 2 steps; otherwise `ladder` | default |

Long blocks are placed first because they are hardest to fit. Leading and trailing gaps are excluded when taking real gap lengths, since they cannot be reproduced inside the record. Hidden blocks are scored **per length class** as well as overall, so the table shows how each method degrades with gap length.

### 12.3 Methods that leave values empty

A method may leave some hidden values unfilled (for example a rating curve where the driver is missing, or a spline limited to short gaps). Those values are scored as they would be in a **fill cascade**, by linear interpolation of the filled series (with the variable's transform and bounds). The share of hidden values the method filled by itself is reported as `fill.share` and as `fill_share` in the ranking. A method with a low fill share is judged mostly by the fallback, so read its score with care.

### 12.4 Ranking

For one preset, the ranking proceeds in three steps from the table of mean metrics (method × metric).

1. **Losses.** Each ranked metric is converted to a loss (§11, *Direction*).
2. **Rank within each metric.** Methods are ranked by loss, 1 = best, ties averaged (NaN values stay unranked).
3. **Group rank.** The ranks of the metrics inside a group are averaged. The **weighted rank** of a method is

$$R_m = \frac{\sum_{g} w_g\,\bar r_{m,g}}{\sum_{g:\,\bar r_{m,g}\ \text{finite}} w_g},$$

where $\bar r_{m,g}$ is the mean rank of method $m$ in group $g$ and $w_g$ is the preset weight of group $g$ (groups not in the preset are ignored). A smaller $R_m$ is better. Rank-based aggregation avoids mixing metrics with different units and is robust to a single outlying value, but it ignores **how much** better one method is than another; look at the metric tables for that.

#### Use-case presets

Weights of the metric groups (groups absent from a preset get weight 0):

| Preset | Weights |
|---|---|
| `balanced` | pointwise 1, efficiency 1, correlation 0.5, distribution 1, extremes 1, volume 1, occurrence 1, spells 0.5, temporal 0.5, trend 0.5, signatures 0.5, extrapolation 0.5, load 1, tidal 1, constituents 0.5 |
| `flood_frequency` | extremes 3, distribution 2, efficiency 1, pointwise 0.5 |
| `water_balance` | volume 3, pointwise 2, efficiency 1, distribution 0.5 |
| `drought` | occurrence 2, spells 2, extremes 2, distribution 2, volume 1 |
| `climate_trend` | trend 3, temporal 2, distribution 1, pointwise 1 |
| `model_calibration` | efficiency 3, signatures 2, distribution 1, volume 1, temporal 1 |
| `sediment_load` | load 3, volume 2, pointwise 1, distribution 1, efficiency 1, extrapolation 1 |
| `tidal` | tidal 3, constituents 2, pointwise 2, extremes 1, temporal 1, efficiency 1 |
| `rating_use` | extrapolation 2, pointwise 2, volume 2, efficiency 1, distribution 1, extremes 1 |

Different uses of a record reward different qualities: a method that minimises RMSE (smooth, mean-like) is a poor choice for flood frequency, which needs realistic extremes. Changing the preset re-ranks the **same** test results; nothing is recomputed.

### 12.5 Uncertainty of the ranking

For a chosen metric, the **bootstrap interval** of a method's mean over the repetitions is computed by resampling the repetition values with replacement (500 resamples) and taking the 2.5 and 97.5 % quantiles. With few repetitions the interval is wide or degenerate; when intervals of two methods overlap, the data do not support a clear difference between them. The number of repetitions is the main control on this.

### 12.6 Limits of the hold-out test

- The test is only as representative as the hidden blocks. A design that does not resemble the real gaps (for example hiding random blocks when the real gaps are all at flood peaks) will favour the wrong method. Use `match`, and `mnar_upper` if the mechanism check suggests MNAR.
- A hold-out test can only hide values that exist. Methods are never tested on stretches that are already missing.
- Scores are estimates from a limited number of hidden values; differences smaller than the bootstrap interval are not meaningful.

**References.** Moritz, S. and Bartz-Beielstein, T. (2017), R Journal 9(1), 207–218 (hold-out evaluation of imputation). Efron, B. and Tibshirani, R. (1993), *An Introduction to the Bootstrap*, Chapman & Hall.

## 13. Gap diagnosis and mechanism tests

The **Profile** step classifies the gaps into 15 types (G1–G15) with evidence, and probes the **missingness mechanism**. The thresholds below are the defaults of `ProfileConfig`; they were tuned on the benchmark of 22 synthetic cases whose true gap types are known (§13.5).

### 13.1 Preparation

1. **Regularise.** Duplicate timestamps are dropped (first kept), the index is sorted, and the series is reindexed on a regular grid at the median time step. The share of irregular steps is recorded.
2. **Sentinels (G12).** Codes such as −999, −9999, 9999 or ±1e30 are detected and replaced by missing. A value $v$ occurring at least twice is treated as a sentinel if it is in the list of common codes **and** lies outside the range of the remaining data by 25 % of that range (or is negative where negative values are impossible: rainfall, streamflow, sediment, discharge), **or** is far outside the interquartile range (beyond 8 IQR), a round number, isolated (its count at least three times that of values within 10 % of it) and frequent enough ($\ge 3$ and $\ge 0.1$ % of values).
3. **Clipping and stuck values (G11).** Clipping: the maximum (and, except for rainfall and non-negative variables, the minimum) occurs in at least 0.5 % of values, at least 5 times, and at least 5 times as often as the mean count of the next five distinct values. Flat-lining: runs of identical values (non-zero for rainfall, excluding the clipped ceiling) lasting at least 5 days (at least 3 steps).

### 13.2 Gap-type tests

A **run** is a maximal sequence of consecutive missing steps. Runs at the start (*lead*) or end (*trail*) of the record are separate from *interior* runs. A run is **single** (one step), **short** (up to 10 days) or **long** (more than 10 days).

| Code | Name | Test (default thresholds) |
|---|---|---|
| **G1** | isolated points | at least 60 % of interior missing steps are single-step runs (or at least 20 %, if the short-run test fails); at least 3 runs |
| **G2** | short runs | short runs hold at least 15 % of interior missing steps and number at least 3 |
| **G3** | long blocks | long runs hold at least 25 % of interior missing steps, or any run is at least 30 days. In sparse series: sample spacings above $\max(5\times\text{median spacing}, 10\ \text{d})$ |
| **G4** | seasonal windows | the same calendar window is missing in several years (below) |
| **G5** | leading/trailing gaps | a lead or trail gap of at least 2 % of the record (for one series, or for every series) |
| **G6** | monotone dropout | the same, when some but not all series stop early while others continue |
| **G7** | network outage | interior gaps of at least 5 steps with the same start and end (tolerance $\max(1, 5\,\%\text{ of length})$) in at least half the series (at least 2); not if the events recur at the same time of year |
| **G8** | isolated station | one series holds at least 90 % of all missing values while every other has at most 1 % missing (needs $\ge 3$ series; the station at least 1 % missing) |
| **G9** | thin overlap | a gap of at least 10 days could use a donor observed during $\ge 90$ % of the gap, but the best such donor overlaps the series for fewer than 180 days |
| **G10** | extreme-linked missingness | edge or neighbour test below ($\lvert z\rvert \ge 3$) |
| **G11** | clipped / flat-lined values | §13.1 |
| **G12** | sentinel-coded gaps | §13.1 |
| **G13** | accumulated totals | below (rainfall and other additive variables only) |
| **G14** | QC removal | the values are indistinguishable from G10; a hit on either is reported as G10 |
| **G15** | irregular sparse sampling | fewer than 30 % of steps observed and the median observed run at most 2 steps |

#### G4: permutation test for a recurring window

Leading and trailing gaps are ignored. For each calendar day (365) and year, the day is "missing" if more than half its steps are missing, giving a day × year table. The statistic is

$$T = \max_{\text{windows } W}\ \min_{d\in W}\ \bigl(\text{number of years in which day } d \text{ is missing}\bigr),$$

taken over circular windows of at least 15 consecutive days, i.e. the largest number of years in which **every** day of some 15-day window is missing. A recurring window is reported when $T \ge 3$ and the permutation $p$-value is at most 0.01. The null distribution is built by **shifting each year's pattern by a random circular offset** (199 permutations), which keeps the run lengths and destroys the common calendar position; $p = (1 + \#\{T^* \ge T\})/(1 + 199)$. The reported window is the stretch around the best window in which at least $\max(3, \lceil T/2\rceil)$ years are missing. Needs at least four years.

#### G13: accumulated totals

Two tests, for rainfall and other additive variables.

1. **Alone.** After each interior gap, take the next reading. Over at least 15 gaps, compare the proportion of wet readings ($\ge 0.1$ mm) with the overall wet fraction $p_0$ by a one-sided binomial test, and the wet amounts after gaps with the overall wet amounts by a one-sided Mann–Whitney test. G13 requires both $p < 0.001$ (frequency) and $p < 0.01$ (amount): after a gap the reading is wet more often *and* larger than usual, as if it held the total of the missing days.
2. **With neighbours.** Pooled over all series (at least 40 gaps), regress the square-root of the reading after a gap on the square-root of the neighbour mean at that step and on the **sum of the square-roots of the neighbour means over the gap days**:

$$\sqrt{x_{e}} = \beta_0 + \beta_1\sqrt{\bar n_{e}} + \beta_2\sum_{t\in\text{gap}}\sqrt{\bar n_t} + \varepsilon.$$

G13 is reported if $\beta_2 > 0.05$ and its one-sided $t$-test has $p < 0.001$. Square-roots stabilise the skewed rainfall distribution.

#### G10 (and G14): missingness next to extremes

Each value is converted to its **seasonal percentile rank** (rank within its calendar month), so the seasonal cycle does not matter. Under random missingness the rank is uniform on $[0, 1]$ with mean 0.5 and variance $1/12$.

- **Edge test.** For each interior gap, take the mean rank of the values just before and just after (just before only, if the series was flagged G13). With $m$ gaps (at least 5) and mean $\bar q$ of these,

$$z = \frac{\bar q - 0.5}{\sqrt{1/12}\,/\sqrt{m}}.$$

$\lvert z\rvert \ge 3$ reports unusually high or low values beside the gaps.
- **Neighbour test.** The mean rank of the *other* series on the steps where this one is missing; the effective sample size is the number of gap runs (not steps), because gaps are long. Same threshold.

Series with a seasonal window (G4) are skipped, because a recurring window is expected to coincide with a season.

> These tests can **suggest** MNAR. They cannot prove it: missingness that depends on the unobserved value itself leaves no direct trace in the data.

### 13.3 Mechanism diagnosis

Rubin's (1976) taxonomy: **MCAR** (missing completely at random), **MAR** (missingness depends on observed information) and **MNAR** (missingness depends on the missing values). GapLens runs these probes (informational; none proves a mechanism):

- **Gap starts by month** (chi-square). With at least 12 interior gaps, the number of gap starts per month is compared with the number expected from the month lengths. $p < 0.01$ indicates seasonal missingness.
- **MAR classifier.** Logistic regression of the missing indicator on (a) season (sine and cosine of the annual cycle and its first harmonic) and (b) season plus the other series (up to 6, standardised, missing filled with 0), using the cross-validated **area under the ROC curve** (AUC) over five **blocked** (contiguous) folds. AUC 0.5 means no predictability; $\text{AUC}_{\text{season}} \ge 0.65$ indicates seasonal dependence; $\text{AUC}_{\text{season+series}} - \text{AUC}_{\text{season}} \ge 0.08$ indicates dependence on the other series.
- **Little's (1988) MCAR test** with the EM estimate of a multivariate normal (§4.6). For missingness patterns with at least 10 rows,

$$d^2 = \sum_{j}n_j\,(\bar x_{j} - \hat\mu_{j})^{\top}\hat\Sigma_{j}^{-1}(\bar x_{j} - \hat\mu_{j}),\qquad \mathrm{df} = \sum_j p_j - p,$$

compared with $\chi^2_{\mathrm{df}}$ ($p_j$ observed variables in pattern $j$, $p$ the total). Rainfall is square-rooted first. This test assumes serially independent normal data, so serial correlation inflates $d^2$; it is shown for information and does **not** enter the verdict.

**Verdict.** In this order: (1) if G10 was found, "MNAR suspect"; (2) else if the month test, the seasonal AUC, the dependence on other series or a G4 finding applies, "MAR-compatible" with the reason (season, values of other series); (3) else "MCAR-compatible: no dependence ... was found". The verdict is a **diagnosis of what the observed data can show**.

### 13.4 Donors

For every ordered pair of series, GapLens tabulates the number of days with both observed, the correlation $r$ over those days (needs $\ge 30$ days, non-constant), and the share of the target's missing steps in which the donor *is* observed. A donor is **usable** if the overlap is at least 30 days and $r \ge 0.2$ (the `usable_donors` requirement of §1.5). The decorrelation time (the lag at which the autocorrelation first drops below $1/e$ of its lag-0 value, computed on the linearly interpolated series, at most 400 steps) is recorded for each series and compared with the length of each gap.

### 13.5 Validation against known gap types

`diagnosis.py` scores the profiler on 22 synthetic cases built from a known basin by imposing known gap types. A gap type can imply another one legitimately (a 90-day seasonal window is also a long block; a network outage leaves long blocks in every station), so such extra detections count as **explained**; G10 and G14 count as one group. The results are reported as recall of the true gap types, the number of unexplained extra detections per case, and the number of exact cases. Defaults are tuned on these cases, so the numbers describe the benchmark, not an independent test.

**References.** Rubin, D. B. (1976), Biometrika 63, 581–592. Little, R. J. A. (1988), J. Am. Stat. Assoc. 83, 1198–1202. Little, R. J. A. and Rubin, D. B. (2019), *Statistical Analysis with Missing Data*, 3rd ed., Wiley. Good, P. (2005), *Permutation, Parametric and Bootstrap Tests of Hypotheses*, Springer.

## 14. Method suggestion score

Before any test is run, the **Suggest** step gives a ranked shortlist with reasons and warnings. It is a **transparent sum of terms** — not a fitted model — built from design defaults in the literature and from the gap types found. It is a starting point; the hold-out comparison ([Chapter 12](#12-hold-out-comparison-and-ranking)) replaces these defaults with results on your own data.

### 14.1 Inputs

The score uses the profile ([Chapter 13](#13-gap-diagnosis-and-mechanism-tests)): the gap-type codes found for the target series (including network-wide findings), the share of missing steps in **long** gaps ($>$ 10 days), the number of usable donors and how many of them are **observed during most of the gaps** (more than half the gap steps), the span and number of observations, and, if a driver is set, the share of gap steps in which the driver is recorded.

A method is **not available** (and listed with the reason) if its requirement checks fail ([§1.5](#15-requirements-applicability)).

### 14.2 The terms

For each available method the score $S = \sum$ of:

1. **Applicability matrix.** Each method belongs to a family (interpolation, climatology or harmonic regression, time-series model, neighbour-station method, multivariate imputation, hydrological relation, process model, reanalysis or satellite product, machine learning). The matrix gives its default suitability for the variable: *good* = 3, *fair* = 2, *limited* = 1, *poor* = 0; a not-applicable cell counts as 1 and is labelled "not a standard choice".

| Family | Rain | Temp | Flow | Stage | Tide | GW | Sed |
|---|---|---|---|---|---|---|---|
| interpolation | 0 | 3 | 2 | 2 | 0 | 3 | 0 |
| climatology/harmonic | 0 | 2 | 1 | 1 | 3 | 2 | 0 |
| time-series model | 0 | 3 | 3 | 3 | 3 | 3 | 1 |
| neighbour station | 3 | 3 | 3 | 2 | 2 | 1 | 1 |
| multivariate | 2 | 3 | 2 | 2 | 1 | 1 | 1 |
| hydrological relation | – | – | 3 | 2 | – | – | 3 |
| process model | – | – | – | – | 3 | 3 | – |
| reanalysis/product | 3 | 3 | 2 | – | – | 1 | – |
| machine learning | 2 | 3 | 3 | 3 | 2 | 2 | 3 |

2. **Gap-type match.** $+0.7$ for each of the method's declared gap types (`best_for`) found in the series, at most two ($+1.4$).
3. **Gap length.** Interpolation: $-1.5$ if more than half the missing steps are in long gaps; $+0.8$ if fewer than 15 % are. Climatology-type methods: $+0.5$ if most missing steps are in long gaps. Time-series models whose memory fades (arima_kalman, state_space_uc, gp_local, tide_harmonic_ar): $-0.5$ for mostly long gaps.
4. **Donors.** For methods that need neighbours: $+0.4$ if at least one donor is observed during the gaps, $-1.5$ otherwise; an additional $-1.0$ for regression-type methods when G9 (thin overlap) was found. Methods that need a gridded product: $+0.8$ if G3, G4 or G7 was found.
5. **Variable-specific rules.** Examples: for rainfall, smooth methods get $-0.5$ and a warning about wet-day frequency; two-step and SIMOLO methods $+0.8$ with two or more donors; for streamflow, donor-transfer methods $+0.6$, rainfall–runoff models $+0.4$, rating methods $+1.6$ if stage exists in at least 80 % of the gaps (otherwise $+0.2$ and a warning); for tide, tidal methods $+1.0$, climatological and time-series methods without tidal terms are penalised ($-2.0$ and $-1.5$); for sediment, rating methods $+0.5$ with the un-corrected rating $-0.8$, smearing $+0.4$, turbidity $+0.8$, and the data-hungry methods $-1.0$ if fewer than 60 samples; for groundwater, rainfall-driven models $+0.6$.
6. **Empirical prior.** If the benchmark prior file exists, a score adjustment per variable and method, fitted on held-out benchmark cases, is added; a note says in how many synthetic cases the method was in the better third. Without it the score uses the literature defaults only.
7. **General.** Machine-learning methods get a warning that they cannot extrapolate. $-0.3$ for high computational cost. $+0.2$ for methods that return uncertainty bands.

### 14.3 Global warnings

Independent of the ranking, the step warns when: gaps sit next to extremes (G10 or G14: masked tests will be optimistic); values are clipped (G11: peaks are censored); sentinel codes were converted (G12); totals accumulate (G13: the volume may be double counted); samples are sparse (G15); the whole network is out at once with no donors during the gaps (G7); no donor has enough overlap and correlation; or linear interpolation would be applied to rainfall gaps.

### 14.4 What the score is not

The score ranks plausibility *a priori*. It has no probabilistic meaning, the weights are expert defaults, and two methods whose scores differ by a few tenths cannot be separated by it. Use it to decide **which methods to include** in the hold-out comparison, and let the comparison decide.

## 15. Validation, calibration and corrections

The **Validate two series** page and the **Calibrate a built-in model** page use the module `gaplens.calval`. This chapter documents what it computes. It is independent of gap filling: it compares an *observation* with a *simulation* (a model, a satellite product, a second gauge, a rating curve) that you supply.

![Calibration and validation periods of each scheme](img/figures/calval-schemes.png)

*Figure 15.1. The periods used by each cross-validation scheme on a ten-year daily record.*

### 15.1 Alignment

`align()` puts the two series on one regular time axis and looks for three common mistakes.

**Common step.** The common step is the *coarser* of the two median steps. The finer series is resampled to it, by the **mean** (levels, rates) or the **sum** (volumes, totals), as chosen with *Aggregation* on the page. A note records that this happened.

**Time lag.** The cross-correlation
$$r(k) = \operatorname{corr}\big(o_t,\; s_{t+k}\big)$$
is computed for $k = -k_{\max},\dots,k_{\max}$ (positive $k$: the simulation is later). The default $k_{\max}$ is the smaller of $\max(3, 2\,\text{steps per day})$, 72 steps and one tenth of the paired values. A lag $k \neq 0$ is reported when $r(k) - r(0) > 0.02$. The note adds a hint when the shift is a whole number of hours on sub-daily data (a possible time-zone or daylight-saving error) or one day on daily data (a possible day-boundary difference between 09:00 readings and midnight totals). The lag is removed from the simulation only if *Remove a detected lag* is ticked.

**Unit factor.** After any lag correction, the regression slope $b$ of $o$ on $s$ and the median ratio $o/s$ (over $s > 0$) are compared with a table of common factors (×1000, ×0.001, ×86.4, ×0.3048 ft to m, ×0.0283168 ft³/s to m³/s, ×25.4 inch to mm, ×24, ×3600, ×100 and their inverses). A factor is reported only if the correlation is above 0.8, the slope is within 25 % of the factor and the median ratio within 6 %. The median ratio is used as well because noise in the simulation attenuates the slope.

**Datum offset.** If no unit factor fits, the slope is within 0.08 of 1, the correlation is above 0.9 and the intercept exceeds a quarter of the standard deviation of the observations, a constant offset $\overline{o - s}$ is reported (a datum or zero-level mistake).

Fewer than 20 paired values: no check is made.

### 15.2 Validation report

`validate()` scores the pairs on the steps where both series are present. The table has one row per metric with the value, the lower and upper bound of a **block-bootstrap** interval, and a qualitative rating.

**Metrics.** The core set is NSE, KGE, modified KGE (`kge2012`), PBIAS, RSR, RMSE, MAE, bias, Pearson correlation, log-NSE and the non-parametric KGE (`npkge`); definitions are in [Chapter 11](#11-metrics). RSR is $\mathrm{RMSE}/\sigma_o$. The metric groups of the variable's own set are added to the full table (*All metrics*).

**Moving-block bootstrap.** The pairs are resampled in contiguous blocks, which keeps the serial correlation of the errors. The block length is the decorrelation length of the error series $o - s$, the first lag at which its autocorrelation falls below $1/e$, limited to between 5 steps and one tenth of the record. 200 resamples are drawn (seed 0) and the 5 % and 95 % quantiles of each metric are reported (a 90 % interval). Fewer than 30 pairs give no interval.

**Ratings.** The thresholds are held in the dictionary `THRESHOLDS` and can be edited in Python.

| Measure | Rule | very good | good | satisfactory | otherwise |
|---|---|---|---|---|---|
| NSE (2015) | higher is better | $> 0.80$ | $> 0.70$ | $> 0.50$ | unsatisfactory |
| PBIAS (2015) | $\lvert\text{PBIAS}\rvert$ | $< 5$ | $< 10$ | $< 15$ | unsatisfactory |
| RSR (2015) | lower is better | $\le 0.45$ | $\le 0.55$ | $\le 0.70$ | unsatisfactory |
| NSE (2007) | higher is better | $> 0.75$ | $> 0.65$ | $> 0.50$ | unsatisfactory |
| PBIAS (2007) | $\lvert\text{PBIAS}\rvert$ | $< 10$ | $< 15$ | $< 25$ | unsatisfactory |
| RSR (2007) | lower is better | $\le 0.50$ | $\le 0.60$ | $\le 0.70$ | unsatisfactory |

The classes are those of Moriasi et al. (2007; 2015) for streamflow. **KGE** has no standard classes; the bands used (good $> 0.75$, fair $> 0.50$, poor $> -0.41$, below that "worse than the mean of the observations") are indicative only. The value $-0.41$ is the KGE of a simulation equal to the mean of the observations (Knoben et al., 2019).

**Automatic notes.** The report adds a note when the volume ($\beta$ of the KGE) is more than 20 % off, when the correlation exceeds 0.9 while NSE is below 0.5 (right shape, wrong scale or timing: try a linear correction or a lag), and when NSE or KGE is below the mean-of-observations benchmark.

### 15.3 Calibration and validation schemes

`make_splits()` produces pairs of boolean masks. *Warm-up* steps at the start of the record are excluded from both.

| Scheme | Splits | Purpose |
|---|---|---|
| `split_sample` | calibrate on the first half, validate on the second | the classical split-sample test (Klemeš, 1986) |
| `split_sample_swap` | the split-sample test in both directions | removes the dependence on which half is used first |
| `differential` | calibrate on the driest half of the years (by annual mean), validate on the wettest, and the reverse; needs at least four years | tests transfer between climatic conditions |
| `blocked_kfold` | $k = 5$ contiguous blocks, each validated once, the rest calibrates | uses all data; contiguous blocks respect serial correlation |
| `rolling_origin` | four origins starting at 40 % of the record; each calibrates on everything before and validates on the next block | time-series cross-validation; never uses the future |
| `leave_one_year_out` | each calendar year (more than 10 steps) validated once | year-to-year robustness |

### 15.4 Corrections

A correction is learned on calibration pairs and applied to any simulated series. Six are available.

| Name | Form | Parameters |
|---|---|---|
| `none` | $s$ | none |
| `bias_scale` | $\hat o = k\,s$ | $k = \sum o / \sum s$ |
| `bias_shift` | $\hat o = s + d$ | $d = \overline{o - s}$ |
| `linear` | $\hat o = a + b\,s$ | ordinary least squares |
| `power` | $\hat o = a\,s^{b}$ | log-log regression on $o, s > 0$, with $a = \exp(\hat\alpha + \tfrac12\hat\sigma^2)$ |
| `quantile_map` | empirical quantile mapping on 100 quantiles between 0.005 and 0.995 | $\hat o = F_o^{-1}(F_s(s))$ |

The $\tfrac12\hat\sigma^2$ in the power correction is the lognormal back-transformation term, which removes the downward bias of an exponentiated log regression. Beyond the calibration range the quantile map applies the constant ratio of the extreme quantiles, so it never extrapolates a flat line. A correction with fewer than ten pairs is the identity.

**Choosing a correction.** `compare_corrections()` cross-validates every correction with the chosen scheme (default `blocked_kfold`) and reports the mean and the spread of the validation metrics. The row marked *recommended* is the simplest correction within one standard error (Breiman et al., 1984) of the best KGE, with the order *none, bias scale, bias shift, linear, power, quantile map*. This prevents a flexible correction from replacing a scale factor for a gain that cross-validation cannot distinguish from noise. The standard error of folds of a long record is very small, so a *tolerance* in KGE units sets a minimum margin; the band is the larger of the two.

### 15.5 Built-in models

![Rating forms and the moving zero-flow stage](img/figures/rating-forms.png)

*Figure 15.2. Parameters of the rating model: the exponent $n$, the coefficient $C$ and the stage of zero flow $e$.*

| Model | Equation | Parameters (search range) | Input |
|---|---|---|---|
| power-law rating | $Q = a\,(h - h_0)^b$ | $a$ (0.001–10 000, log scale), $b$ (0.5–4), $h_0$ (below the lowest stage) | stage |
| linear reservoir | $S_t = S_{t-1} + cP_t,\; q_t = S_t/K,\; S_t \leftarrow S_t - q_t,\; Q_t = \text{scale}\cdot q_t$ | $K$ (1–300 steps), $c$ (0.01–1.5), scale (0.001–10 000) | rainfall |
| GR4J | Perrin et al. (2003) rainfall–runoff model with a volume scale, so the output is in m³/s | $x_1$ (20–1500), $x_2$ ($-4$ to 4), $x_3$ (10–400), $x_4$ (0.6–4), scale (0.01–1000) | rainfall and evaporation |

Parameters marked *log scale* are searched on a $\log_{10}$ axis. For the power-law rating $h_0$ is bounded above by the lowest stage minus a small amount, so the base of the curve is below the observed stages.

### 15.6 Objective functions and optimisers

**Objectives.** `nse`, `kge`, `kge2012`, `log_nse`, `npkge` (maximised), `rmse`, `mae` (minimised) and `nse_logmix`,
$$J = \tfrac12\,\mathrm{NSE} + \tfrac12\,\mathrm{NSE}_{\ln},$$
which balances high and low flows. A run that fails, or returns a non-finite value, receives a very poor score instead of stopping the search.

**Optimisers.** All three work within the bounds and stop after about *Runs* model evaluations (default 1200).

- **Differential evolution** (`de`), the default: a population of 8–15 candidates per parameter dimension that recombine and mutate; robust and needs no starting point.
- **Shuffled complex evolution** (`sce`, SCE-UA; Duan et al., 1992): complexes of $2n+1$ points evolve by reflecting the worst point through the centroid (with contraction and random replacement) and are shuffled between rounds.
- **Latin hypercube + simplex** (`lhs`): 70 % of the runs sample the space with a Latin hypercube; the best point starts a Nelder–Mead simplex with the remaining runs.

**Equifinality.** Every evaluation is recorded. The best 5 % of them (at least five) are the *behavioural set*. For each parameter the **spread** is
$$\text{spread}_j = \frac{q_{0.9}(\theta_j) - q_{0.1}(\theta_j)}{\theta_j^{\max} - \theta_j^{\min}},$$
computed on the search axis (log for log-scaled parameters). A spread near 1 means almost any value of that parameter fits about as well: the parameter is poorly identified.

### 15.7 The whole cycle and its warnings

`run_calval()` calibrates on the calibration period of each split, scores the result on both periods, and adds warnings:

| Condition | Warning |
|---|---|
| KGE falls by more than 0.2 from calibration to validation | the parameters do not transfer to this period |
| $\lvert\text{PBIAS}\rvert > 25\ \%$ on validation | the validation volume is far off |
| the spread of any parameter exceeds 0.5 | many parameter sets fit almost equally well; the single best set is not reliable |

A final fit on all steps after the warm-up gives the reported parameters, the simulated series and the final metrics with their intervals.

**What this does not show.** Validation on a period of your own record does not prove that a model is correct, only that it is not over-fitted to the periods used. A high score with a wide equifinality spread means the *predictions* are stable while the *parameters* are not; do not interpret the parameters physically.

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
