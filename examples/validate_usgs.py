"""Reproduce the independent holdout checks for the bundled USGS record."""

from pathlib import Path

import pandas as pd

from gaplens.realcheck import run_record


def main():
    dataset = Path(__file__).with_name("usgs_01646500_2020.csv")
    record = pd.read_csv(dataset, index_col="date", parse_dates=["date"])
    methods = ["linear", "locf", "pchip", "spline"]
    summary = []
    for seed in (1, 7, 42):
        run, candidates = run_record(
            record, "discharge_cfs", "streamflow", seed=seed,
            design="ladder", ladder=(1, 7, 30), reps=3, methods=methods,
        )
        for candidate in candidates:
            summary.append({
                **candidate,
                "selected": candidate["method"] == run["pick"],
                "lowest_rmse_with_90pct_coverage": candidate["method"] == run["best_in_hindsight"],
                "hidden_observations": run["hidden_n"],
            })
    print(pd.DataFrame(summary).to_csv(index=False, float_format="%.6f", lineterminator="\n"), end="")


if __name__ == "__main__":
    main()
