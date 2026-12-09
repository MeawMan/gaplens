## About this manual

GapLens diagnoses the gaps in hydroclimate records (rainfall, streamflow, temperature, tide, groundwater, sediment), tests how well each filling method works **on your own data**, and exports the filled record with every filled value flagged. It also validates a simulation against an observation, calibrates simple models and edits rating curves.

This manual has two parts.

- **Part I, Using GapLens** (chapters A1–A11) describes every screen, field, button and output of the browser app and the Python package.
- **Part II, Methods reference** (chapters 1–15 and Appendices A–C) documents every method, equation, metric and test **as implemented in the code**.

![The five steps and the other tools](img/figures/workflow.png)

*Figure 0.1. The five-step workflow and the independent tools of the sidebar.*

Where a screen shows a number, a chapter of Part II defines how it is computed; the cross-references are links.

## Conventions

- **Bold** names a button, field or menu item exactly as the app labels it.
- `Monospace` names a method, a file column, a command or a Python object.
- The screenshots use the built-in synthetic examples, whose true values are known, unless a caption says otherwise.
- Observed values are **never changed**. A filled value is an estimate.
