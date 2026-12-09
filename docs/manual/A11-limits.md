## A11. Limits and troubleshooting

### A11.1 Limits of the browser version

- The methods that need `xgboost`, `lightgbm`, `utide` or `pastas` load those libraries on the first start, which adds to the download. If a library cannot be loaded, its method is listed as unavailable with the reason. The Python package uses the libraries you install with `pip install ".[full]"`.
- Everything runs on one thread. A long comparison keeps the browser busy; the progress bar still updates.
- Heavy methods (random forest, MICE, state-space models) are slower than in desktop Python.
- Very large files are limited by browser memory.
- The first start downloads about 60 MB and needs an internet connection (packages come from `cdn.jsdelivr.net`); later starts use the cache.

### A11.2 What the results can and cannot show

- Observed values are **never changed**; filled values are estimates.
- The **mechanism diagnosis** can show that missingness relates to observed information. It cannot prove that it does *not* relate to the missing values themselves.
- **Hold-out scores** describe performance on hidden *observed* values. They estimate performance on real gaps; they do not guarantee it, especially for gaps in another season or flow regime.
- No method recovers information that is not in the data. For long gaps a filled series mostly states typical behaviour.

### A11.3 Troubleshooting

| Symptom | Cause and remedy |
|---|---|
| The page appears but buttons do nothing, or the progress card never finishes | You opened `index.html` directly. Use `start_local.bat` or `python3 serve.py` and open <http://localhost:8000/>. |
| "Starting GapLens" stays for a long time on first run | The browser is downloading about 60 MB. It needs an internet connection the first time. |
| The page is blank or old content shows after an update | Hard-refresh with Ctrl+F5 to clear the cache. |
| A method is missing from the Suggest table | It cannot run on this data or in this build; see **n methods cannot run on this data** at the foot of Suggest for the reason. |
| A method fails in Compare | It is listed under **Methods that failed** with its error; the other methods are unaffected. |
| Comparison is slow | Name fewer methods, lower **Repetitions**, or use the Python package. |
| Gaps coded as `-999` or `0` are not treated as missing | Run **Diagnose**; it detects such codes (G12) and reports them under the findings. |
| **Fill with the best methods** is disabled | No method had a usable score for the current use case. Choose another use case or read **Time and failures**. |
| **Apply to the stage series** says to choose a stage series | Select the stage column in **Stage series in the loaded data** at the top of the Rating curve page. |
| Calibration takes a long time | Lower **Runs**, choose a simpler scheme such as `split_sample`, or use the Python package. |
| Download does nothing | Allow downloads for the page in your browser. The file is built in the browser and saved locally. |

For bugs and questions, see [CONTRIBUTING.md](../CONTRIBUTING.md). To cite GapLens, use [CITATION.cff](../CITATION.cff).
