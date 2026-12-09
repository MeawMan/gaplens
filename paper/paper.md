---
title: "GapLens: Diagnosing, comparing and filling gaps in hydroclimate records using hold-outs of observed data"
tags:
  - Python
  - hydrology
  - time series
  - missing data
  - gap filling
  - rating curves
authors:
  - name: Mahfujur Rahman Joy
    orcid: 0009-0003-4202-9776
    affiliation: "1, 2"
affiliations:
  - name: Center for Environmental and Geographic Information Services (CEGIS), Dhaka, Bangladesh
    index: 1
  - name: Institute of Water and Flood Management (IWFM), Bangladesh University of Engineering and Technology (BUET), Dhaka, Bangladesh
    index: 2
date: 9 December 2026
bibliography: paper.bib
---

# Summary

River gauges, rain gauges and tide and groundwater loggers stop recording during maintenance, communication failures and extreme events. Whoever fills these gaps chooses among many methods, from linear interpolation to rainfall–runoff models, and the choice can change estimates of flood peaks, water balances and trends. GapLens is research software that helps make this choice on the user's own record. It classifies the gaps, suggests suitable methods, hides values that were actually measured, refills them with each candidate method and scores the result against the hidden observations. It then fills the real gaps with a cascade of the best methods and exports the series with a flag, the method name and an uncertainty band for every estimated value. Observed values are never altered.

GapLens covers rainfall, temperature, streamflow, river stage, tide, groundwater level and suspended sediment. It provides 82 methods and runs either as a Python package or in a web browser, where the same Python code executes locally through Pyodide and no data leave the user's computer.

# Statement of need

Hydrologists and water-resources engineers routinely receive records whose outages differ greatly in length and cause. A one-day interruption can be bridged by interpolation; a three-month outage needs information from other stations, a rating curve or a model, and the neighbouring station may be missing the same event. An error averaged over a whole record does not show how a method treats floods or droughts, and the best method differs between a rainfall total, a flood peak and a low-flow statistic. Analysts therefore need an empirical comparison that is specific to their record and to the use of the filled series.

GapLens is built for that task. Its comparison reports errors by gap length and weights groups of metrics for a stated purpose, such as flood-frequency analysis, water balance, drought or tidal analysis. Because the true values inside a real outage are unknown, methods are never scored on real gaps. A comparison is evidence about performance under a stated masking design and is not a guarantee for the real outage, a limit the software states wherever results are shown.

The target users are analysts and researchers who fill hydroclimate records but do not want to write their own evaluation code, and teaching and review settings where the reasons for a choice must be shown. A manual of over 130 pages documents every screen, method, equation and metric.

# State of the field

General imputation tools supply many algorithms. imputeTS offers univariate time-series imputation in R [@moritz2017], mice implements multiple imputation by chained equations [@vanbuuren2011], scikit-learn provides regression estimators [@pedregosa2011], and Pastas models groundwater head series in Python [@collenteur2019]. GapLens uses established scientific libraries for its numerics and includes methods in this tradition.

None of these tools covers the whole workflow for hydroclimate records. They do not diagnose gap types, hide observed values in the user's own record to score each method by gap length, rank methods for a stated purpose, or flag which values of the exported series were estimated and by which method. Hydrological gap filling also depends on variable-specific methods that general packages lack, such as rainfall transfer from gridded products, flow-duration-curve transfer, GR4J rainfall–runoff simulation, harmonic tide analysis, and stage–discharge rating curves with retransformation bias correction [@duan1983]. Adding all this to a general imputation package would have changed its scope, so GapLens is a separate package that reuses existing libraries where they exist.

# Software design

Each method follows one contract: it receives the target series with `NaN` at the gaps, a table of neighbouring series and a context describing the variable, and returns estimates and optionally bounds. A shared wrapper transforms skewed variables to a logarithmic scale, clips to physical bounds, restores observed values and checks each method's declared requirements, so that methods are comparable and a method that cannot run is reported as such instead of failing silently. A method may fill only some gaps, which allows cascades in which a later method completes what an earlier one left empty.

The workflow has five steps. **Diagnose** classifies gaps into 15 types (for example short runs, long blocks, seasonal windows, network outages, clipped values, sentinel codes and accumulated totals), and probes whether missingness is completely at random, at random or not at random [@rubin1976] with tests that include Little's test [@little1988] and a check of whether values beside the gaps are extreme. The verdict is a diagnosis of what the observed data can show; it cannot prove a mechanism. **Suggest** produces a ranked shortlist from a transparent sum of terms (applicability to the variable, gap types, gap length, donor stations, variable-specific rules and an optional empirical prior), before any method is run. **Compare** repeatedly hides blocks of observed values using one of several designs (a ladder of block lengths, the lengths of the record's own gaps, placements that favour high values to probe not-at-random failure, or single samples), refills them with each method, and scores the results with metric groups covering pointwise error, efficiency, correlation, distribution, extremes, volume, spells, trend and, for tide, constituents. It ranks methods by the weighted mean of within-group ranks, reports block-bootstrap intervals, and scores a method that leaves some hidden values empty after a linear fallback while reporting the share it filled itself. **Fill** applies the chosen cascade and exports the series.

A validation module compares a simulation with an observation: it aligns the series and detects time lags, unit factors and datum offsets, reports metrics with block-bootstrap intervals and qualitative ratings [@moriasi2007; @gupta2009], cross-validates corrections, and calibrates built-in models (a power-law rating curve, a linear reservoir and GR4J) with several split schemes and optimisers, warning when parameters are poorly identified. A rating-curve editor fits up to three segments with BIC-based break selection, tests for year-to-year shifts and produces curves for filling discharge gaps.

In the browser, a worker runs the Python package through Pyodide. The first start downloads the runtime, the scientific packages and the optional libraries `xgboost`, `lightgbm`, `utide` and `pastas` (about 60 MB), after which files are processed locally. The browser version therefore offers the same 82 methods as the Python package. A test suite checks that the documentation matches the method registry, that comparison results are internally consistent and that the mechanism verdicts agree with synthetic records whose true gap types are known.

# Research impact statement

GapLens is released openly with a user guide and methods reference that give the equations, assumptions, parameters and references behind every implemented method. The repository includes a reproducible example on one year of approved daily mean discharge from USGS station 01646500 on the Potomac River. An independent outer hold-out of 56 observations per seed is reserved before diagnosis and ranking, and shortlisted methods are then scored on it. Across three fixed seeds, cubic spline covered 46.4% of the outer hold-out (26 of 56 values) and linear interpolation covered all of it, which shows why error and coverage must be read together. The script exports the selected method, coverage and error in cubic feet per second. One record establishes what the workflow measures for that record; claims about other regions, periods or regimes would need a wider study, which the software is designed to make easy to run.

# AI usage disclosure

OpenAI Codex (GPT-6.2) and Claude (Anthropic) assisted with drafting this manuscript, writing the user documentation and methods reference, reviewing code, and implementing and testing comparison, diagnostic and report fixes. The author reviewed and validated the AI-assisted output and is responsible for the design, the code and the final text.

# References
