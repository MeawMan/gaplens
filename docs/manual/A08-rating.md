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
