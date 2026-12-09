# Contributing to GapLens

Use the repository issue tracker for reproducible bug reports and feature requests. Include the GapLens version, relevant configuration, expected and actual results, and a small synthetic or redistributable example. For browser issues, include browser and runtime versions. Use synthetic or public records when reporting problems with restricted station data.

Open a pull request against the version you tested. Describe the scientific behavior affected, run the tests in the README, and note any changes to method availability or output interpretation. For a Python change that affects the browser, rebuild `gaplens.zip` from the source tree with `build_zip.ps1`. The same script refreshes `src/gaplens/static/` (the copy of `index.html` and `import.js` that `python -m gaplens.webapp` serves), so run it after editing either file. Maintainer review covers both numerical behavior and usability. Support is provided through the issue tracker as maintainer time permits.
