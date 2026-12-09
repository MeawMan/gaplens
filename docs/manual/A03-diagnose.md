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
