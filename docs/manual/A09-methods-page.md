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
