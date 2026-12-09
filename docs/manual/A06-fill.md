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
