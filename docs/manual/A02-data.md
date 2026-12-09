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
