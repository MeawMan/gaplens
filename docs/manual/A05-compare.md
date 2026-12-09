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
