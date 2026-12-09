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
