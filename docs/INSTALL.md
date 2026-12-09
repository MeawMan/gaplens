# GapLens installation guide

Version 2.1.1. GapLens can be used in the browser or as a Python package. Your data are processed on your own computer in both cases.

## Contents

1. [Requirements](#1-requirements)
2. [Install the Python package](#2-install-the-python-package)
3. [Start the app](#3-start-the-app)
4. [Optional libraries](#4-optional-libraries)
5. [Browser version without installing Python packages](#5-browser-version-without-installing-python-packages)
6. [Verify the installation](#6-verify-the-installation)
7. [Troubleshooting](#7-troubleshooting)
8. [Update or remove](#8-update-or-remove)

## 1. Requirements

- Python 3.10 or later, from [python.org](https://www.python.org/downloads/) or your package manager. On Windows, tick **Add python.exe to PATH** in the installer.
- A modern browser (Chrome, Edge, Firefox or Safari).
- About 500 MB of disk space for the scientific packages. The browser version needs only the browser and about 60 MB of cached downloads.

Check your Python version:

```sh
python --version
```

On macOS and Linux the command may be `python3`.

## 2. Install the Python package

Get the code and open a terminal in the GapLens folder (the folder that contains `pyproject.toml`):

```sh
git clone https://github.com/MeawMan/gaplens.git
cd gaplens
```

Without Git, use **Code → Download ZIP** on the repository page, unpack it and open the terminal in the unpacked folder.

Create and activate a virtual environment. This keeps GapLens and its dependencies separate from other projects.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS or Linux**

```sh
python3 -m venv .venv
source .venv/bin/activate
```

Install GapLens:

```sh
python -m pip install .
```

This installs `numpy`, `pandas`, `scipy`, `scikit-learn` and `statsmodels` as dependencies.

## 3. Start the app

```sh
python -m gaplens.webapp
```

A browser tab opens at <http://127.0.0.1:8765/>. The server listens on your own computer only. Press `Ctrl+C` in the terminal to stop it.

Options:

| Option | Effect |
|---|---|
| `--port 9000` | use another port |
| `--no-browser` | do not open a browser tab |

To use GapLens from Python code instead, see chapter A10 of the [manual](MANUAL.md#a10-the-python-package).

## 4. Optional libraries

Some methods need libraries that are not installed by default. Install them all at once:

```sh
python -m pip install ".[full]"
```

| Library | Enables |
|---|---|
| `xgboost`, `lightgbm` | gradient-boosting methods |
| `utide` | `tide_utide` |
| `pastas` | `gw_pastas` |
| `joblib` | parallel comparisons |

Methods whose library is missing are listed in the app as unavailable, with the reason.

## 5. Browser version without installing Python packages

This version runs Python inside the browser (Pyodide) and needs no Python installation on Windows.

**Windows:** double-click `start_local.bat`. A browser tab opens at <http://localhost:8000/>.

**macOS or Linux:** run `python3 serve.py`, then open <http://localhost:8000/>.

The first start downloads about 60 MB and takes about a minute; a progress card in the lower-right corner shows what is loading. Later starts use the browser cache. An internet connection is needed on first load, because the runtime is fetched from `cdn.jsdelivr.net`.

Do not open `index.html` by double-clicking it: a browser does not start the Python worker from a file.

The browser version runs on a single thread and is limited by browser memory for very large files. It also loads `xgboost`, `lightgbm`, `utide` and `pastas` on the first start, which makes that download larger.

## 6. Verify the installation

```sh
python -m unittest discover -s tests
```

All tests should report `OK`. To reproduce the worked example:

```sh
python examples/validate_usgs.py
```

## 7. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `python` is not recognised | Python is not on the PATH. Reinstall with **Add python.exe to PATH** ticked, or use `py` (Windows) or `python3` (macOS, Linux). |
| `Activate.ps1 cannot be loaded` on Windows | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again. |
| The page opens but nothing computes (browser version) | The page was opened from a file. Use `start_local.bat` or `python3 serve.py`. |
| The browser version stays on "loading" | No access to `cdn.jsdelivr.net`. Check your connection or firewall, or use the Python package. |
| Port already in use | Start with `python -m gaplens.webapp --port 9000`. |
| A method is listed as unavailable | Install the optional libraries (section 4), or use the Python package. |

## 8. Update or remove

To update, run `git pull` in the GapLens folder (or download the new ZIP) and run `python -m pip install .` again. To remove GapLens:

```sh
python -m pip uninstall gaplens
```
