# AI agents for smart shop-floor operations: factorial simulation

Program, complete database, results, figures and tables for the study

> *AI Agents for Smart Shop-Floor Operations: A Factorial Discrete-Event Simulation of Component Effects and Operational Trade-offs*
> Giriraj Mannayee, School of Mechanical Engineering, Vellore Institute of Technology, Vellore, India

**All data are synthetic simulation outputs from a verified model. They are not plant measurements. Calibration with plant data is the next step.**

![Graphical abstract](figures/Graphical_Abstract.jpg)

## The study in brief

- Three-stage production line, two machines per stage, 100 jobs per batch, two automated guided vehicles
- Six rule-based agents; five policies are switched on or off
- Full 2^5 factorial design: 32 configurations × 72 replications with common random numbers = 2,304 runs

| Code | Policy | Selected main effect |
|---|---|---|
| HD | Health-aware dispatch | No significant effect on any main outcome |
| PM | Preventive maintenance | −1.20 failures per batch; +23.9 min downtime with a service of 10 min |
| QI | Quality inspection | −7.93 percentage points escaped defects; +9.3 min makespan |
| EM | Energy standby | −6.34 kWh per batch |
| MC | Material route selection | −8.02 kWh per batch; +1.08 jobs per shift |

With a health threshold of 0.81 and a service of 4 min, the line with all policies reduced failures, downtime, makespan, escaped defects and energy together. This was confirmed with 72 new seeds (`results/maintenance_setting_confirmation.csv`).

## Contents

| Folder | Content |
|---|---|
| `code/` | Simulation, statistics, sensitivity analysis, figures and the parameter file |
| `data/` | Run, job, machine and downtime records; `data/events/` holds all 691,200 operations (`.csv.xz`, read directly by pandas and R, or opened with 7-Zip) |
| `results/` | Main effects, interactions, comparisons, sensitivity and robustness results (CSV) |
| `excel/` | `Simulation_Results_Database.xlsx`, `Tables.xlsx` and `Figure_Source_Data.xlsx` |
| `figures/` | 10 main and 8 supplementary figures (600 dpi JPEG) and the graphical abstract |
| `tables/` | 16 tables as Word and CSV files |
| `docs/` | Data dictionary and instructions for plant data |

## Quick start

Python 3.11 or later is recommended (tested with 3.13).

```
pip install -r requirements.txt
cd code
python check_reproduction.py            # repeats all 2,304 runs and compares them with the data
python simulate_shopfloor_factorial.py  # writes the complete database to shopfloor_factorial_output/
python analysis.py                      # main effects, interactions, comparisons -> results_new/
python robustness_tests.py              # four statistical methods -> results_new/
python confirm_maintenance_setting.py   # maintenance settings, new seeds -> results_new/
python sensitivity.py                   # parameter sweeps, several minutes -> results_new/
python make_figures.py                  # all 18 figures and their source data -> figures/
```

Each simulation takes less than one minute on a normal computer. The programs never overwrite the published files in `data/` and `results/`.

## Use with plant data

All 56 parameters are in `code/plant_parameters.csv`. See [docs/HOW_TO_USE_PLANT_DATA.md](docs/HOW_TO_USE_PLANT_DATA.md).

## Notes for users

- `config_id` has five digits in the order HD, PM, QI, EM, MC. Read it as text (`00000` = baseline, `11111` = all policies).
- A buffer limit of two or more places does not change the schedule. `total_buffer_wait_min` only labels part of the queue time.
- See [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) for all columns and [CHANGELOG.md](CHANGELOG.md) for corrections to earlier versions.

## Generative AI statement

Claude (Anthropic) was used to check and correct the simulation program and to write the analysis and plotting code. The author is responsible for the content.

## Citation and licence

See [CITATION.cff](CITATION.cff) and [LICENSE](LICENSE).
