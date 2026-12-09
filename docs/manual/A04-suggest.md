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
