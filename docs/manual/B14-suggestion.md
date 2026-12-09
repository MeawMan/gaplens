## 14. Method suggestion score

Before any test is run, the **Suggest** step gives a ranked shortlist with reasons and warnings. It is a **transparent sum of terms** — not a fitted model — built from design defaults in the literature and from the gap types found. It is a starting point; the hold-out comparison ([Chapter 12](#12-hold-out-comparison-and-ranking)) replaces these defaults with results on your own data.

### 14.1 Inputs

The score uses the profile ([Chapter 13](#13-gap-diagnosis-and-mechanism-tests)): the gap-type codes found for the target series (including network-wide findings), the share of missing steps in **long** gaps ($>$ 10 days), the number of usable donors and how many of them are **observed during most of the gaps** (more than half the gap steps), the span and number of observations, and, if a driver is set, the share of gap steps in which the driver is recorded.

A method is **not available** (and listed with the reason) if its requirement checks fail ([§1.5](#15-requirements-applicability)).

### 14.2 The terms

For each available method the score $S = \sum$ of:

1. **Applicability matrix.** Each method belongs to a family (interpolation, climatology or harmonic regression, time-series model, neighbour-station method, multivariate imputation, hydrological relation, process model, reanalysis or satellite product, machine learning). The matrix gives its default suitability for the variable: *good* = 3, *fair* = 2, *limited* = 1, *poor* = 0; a not-applicable cell counts as 1 and is labelled "not a standard choice".

| Family | Rain | Temp | Flow | Stage | Tide | GW | Sed |
|---|---|---|---|---|---|---|---|
| interpolation | 0 | 3 | 2 | 2 | 0 | 3 | 0 |
| climatology/harmonic | 0 | 2 | 1 | 1 | 3 | 2 | 0 |
| time-series model | 0 | 3 | 3 | 3 | 3 | 3 | 1 |
| neighbour station | 3 | 3 | 3 | 2 | 2 | 1 | 1 |
| multivariate | 2 | 3 | 2 | 2 | 1 | 1 | 1 |
| hydrological relation | – | – | 3 | 2 | – | – | 3 |
| process model | – | – | – | – | 3 | 3 | – |
| reanalysis/product | 3 | 3 | 2 | – | – | 1 | – |
| machine learning | 2 | 3 | 3 | 3 | 2 | 2 | 3 |

2. **Gap-type match.** $+0.7$ for each of the method's declared gap types (`best_for`) found in the series, at most two ($+1.4$).
3. **Gap length.** Interpolation: $-1.5$ if more than half the missing steps are in long gaps; $+0.8$ if fewer than 15 % are. Climatology-type methods: $+0.5$ if most missing steps are in long gaps. Time-series models whose memory fades (arima_kalman, state_space_uc, gp_local, tide_harmonic_ar): $-0.5$ for mostly long gaps.
4. **Donors.** For methods that need neighbours: $+0.4$ if at least one donor is observed during the gaps, $-1.5$ otherwise; an additional $-1.0$ for regression-type methods when G9 (thin overlap) was found. Methods that need a gridded product: $+0.8$ if G3, G4 or G7 was found.
5. **Variable-specific rules.** Examples: for rainfall, smooth methods get $-0.5$ and a warning about wet-day frequency; two-step and SIMOLO methods $+0.8$ with two or more donors; for streamflow, donor-transfer methods $+0.6$, rainfall–runoff models $+0.4$, rating methods $+1.6$ if stage exists in at least 80 % of the gaps (otherwise $+0.2$ and a warning); for tide, tidal methods $+1.0$, climatological and time-series methods without tidal terms are penalised ($-2.0$ and $-1.5$); for sediment, rating methods $+0.5$ with the un-corrected rating $-0.8$, smearing $+0.4$, turbidity $+0.8$, and the data-hungry methods $-1.0$ if fewer than 60 samples; for groundwater, rainfall-driven models $+0.6$.
6. **Empirical prior.** If the benchmark prior file exists, a score adjustment per variable and method, fitted on held-out benchmark cases, is added; a note says in how many synthetic cases the method was in the better third. Without it the score uses the literature defaults only.
7. **General.** Machine-learning methods get a warning that they cannot extrapolate. $-0.3$ for high computational cost. $+0.2$ for methods that return uncertainty bands.

### 14.3 Global warnings

Independent of the ranking, the step warns when: gaps sit next to extremes (G10 or G14: masked tests will be optimistic); values are clipped (G11: peaks are censored); sentinel codes were converted (G12); totals accumulate (G13: the volume may be double counted); samples are sparse (G15); the whole network is out at once with no donors during the gaps (G7); no donor has enough overlap and correlation; or linear interpolation would be applied to rainfall gaps.

### 14.4 What the score is not

The score ranks plausibility *a priori*. It has no probabilistic meaning, the weights are expert defaults, and two methods whose scores differ by a few tenths cannot be separated by it. Use it to decide **which methods to include** in the hold-out comparison, and let the comparison decide.
