# Part II. Methods reference

This reference documents every method, equation, test and metric in GapLens, as **implemented in the code** (`src/gaplens/`). Where an implementation departs from the textbook form — a log transform, a fallback, a safeguard — the departure is stated. Part I explains how to *use* the tool; this part explains what it *computes*.

## How to read this part

- **Chapter 1** describes what happens to every method before and after it runs (transformation, bounds, uncertainty, requirement checks). It applies to all later chapters.
- **Chapters 2–10** describe the methods by family. Each entry gives the idea, the equations, the assumptions, the parameters, and when it fails.
- **Chapters 11–15** describe how GapLens measures, compares, recommends and validates: metrics, hold-out designs and ranking, gap-type and mechanism diagnosis, the suggestion score, and validation, calibration and corrections.
- **Appendices** list the method catalogue, the gap types G1–G15 and the notation.

## Scope and limits

- Observed values are **never changed**. Methods only fill missing steps.
- No method recovers information that is not in the data. A filled value is an estimate; for long gaps it is mainly a statement about typical behaviour. Report the uncertainty bands and the hold-out scores with any filled series.
- The **mechanism diagnosis** can show that missingness is related to observed information; it cannot prove that it is *not* related to the missing values themselves (MNAR).
- Hold-out scores describe how methods performed on **hidden observed values** of your series. They are an estimate of performance on real gaps, not a guarantee.

## Notation

See Appendix C. Time is indexed by $t$, the target series is $y_t$, donors or drivers are $x_t$, and hats denote estimates.

---

