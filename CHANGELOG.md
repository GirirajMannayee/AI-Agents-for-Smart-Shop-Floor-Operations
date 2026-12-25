# Changelog

## 1.0.0 (2026-12-25)

First release for the repository. Changes from the earlier working package:

- **Rework rule corrected.** The earlier program used `reworku >= .05`, so rework succeeded in 5% of cases instead of the stated 95%. The program now uses `reworku >= REWORK_SUCCESS` (0.95). Only the escaped-defect results changed (8,647 of 230,400 job records).
- **Machine use.** `busy_utilisation_pct` was replaced by `busy_share_of_batch_time_pct`, because the earlier column divided the time of the whole batch by the 480 min shift.
- **Parameters.** All 56 parameters are read from `code/plant_parameters.csv`.
- **Added.** Sensitivity analysis, confirmation of an improved maintenance setting with new seeds, robustness tests and a reproduction check.
