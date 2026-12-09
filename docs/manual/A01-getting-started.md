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
