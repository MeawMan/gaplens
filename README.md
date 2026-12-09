# GapLens

Version 2.1.1 · [MIT licence](LICENSE) · [How to cite](CITATION.cff)

GapLens diagnoses gaps in hydroclimate records, tests gap-filling methods on your own data, and exports the filled record with every estimated value flagged. It covers rainfall, temperature, streamflow, river stage, tide, groundwater and sediment, and offers 82 methods.

The workflow has five steps:

1. **Data**: load a file or a built-in example.
2. **Diagnose**: classify the gaps (types G1–G15) and probe whether the missingness is random.
3. **Suggest**: a ranked shortlist of suitable methods, with reasons and warnings.
4. **Compare**: hide known values in your record, fill them with each method, and score the result.
5. **Fill**: export the filled series with the method, a flag and an uncertainty band for each estimated value.

Observed values are never changed.

## Installation

GapLens runs in two ways. Both give the same interface.

| | Browser version | Python package |
|---|---|---|
| Requires | a modern browser; Windows, macOS or Linux | Python 3.10 or later |
| Methods | all 82 (the optional libraries `xgboost`, `lightgbm`, `utide` and `pastas` are loaded on the first start) | all 82 (the four optional libraries need `pip install ".[full]"`) |
| Speed | single thread, slower for heavy methods | multi-core comparisons available |
| Data | processed on your computer | processed on your computer |

### Python package (recommended)

```sh
git clone https://github.com/MeawMan/gaplens.git
cd gaplens
python -m pip install .
python -m gaplens.webapp
```

The second command opens the app at <http://127.0.0.1:8765/>. For the optional libraries and parallel comparisons:

```sh
python -m pip install ".[full]"
```

Verify the installation:

```sh
python -m unittest discover -s tests
```

### Browser version

- **Windows:** double-click `start_local.bat`.
- **macOS or Linux:** run `python3 serve.py`, then open <http://localhost:8000/>.

The first start downloads about 60 MB (Python and scientific packages); later starts use the browser cache. Do not open `index.html` directly from the folder: a browser does not start the Python worker from a file.

Step-by-step instructions for each system, with troubleshooting, are in the [installation guide](docs/INSTALL.md).

## Documentation

| Document | Contents |
|---|---|
| [Manual](docs/MANUAL.md) · [PDF](docs/GapLens_Manual.pdf) | Part I: every screen, option and output with screenshots and diagrams, the Python package, troubleshooting. Part II: every method, equation, metric and test, with assumptions and references |
| [Installation guide](docs/INSTALL.md) | installation on Windows, macOS and Linux |
| [USGS example](examples/README.md) | a reproducible worked example with data provenance |

## Python example

```python
from gaplens.samples import sample
from gaplens.service import build_task, run_profile, run_suggest, run_compare, run_fill

s = sample("rainfall_network")
series, others, ctx = build_task(s["df"], **s["settings"])
prof = run_profile(s["df"], ctx, others)
sg = run_suggest(prof, series, others, ctx)
res = run_compare(series, others, ctx, methods=sg.top(3))
filled = run_fill(series, others, ctx, methods=res.best(n=3))
```

## Repository layout

| Path | Contents |
|---|---|
| `src/gaplens/` | the Python package |
| `tests/` | automated tests |
| `docs/` | manual (source chapters in `docs/manual/`, PDF build in `docs/build_pdf/`), installation guide |
| `examples/` | USGS Potomac River example |
| `paper/` | JOSS manuscript and bibliography |
| `index.html`, `bridge.js`, `worker.js`, `import.js`, `gaplens.zip` | the browser version (Pyodide); rebuild `gaplens.zip` with `build_zip.ps1` after changing the Python code |
| `start_local.bat`, `serve.ps1`, `serve.py` | local web servers for the browser version |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence and citation

GapLens is released under the [MIT licence](LICENSE). To cite it, use [CITATION.cff](CITATION.cff).
