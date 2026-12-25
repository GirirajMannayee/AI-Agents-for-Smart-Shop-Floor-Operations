# How to use plant data

1. Copy `code/plant_parameters.csv`, for example to `code/my_plant.csv`.
2. Replace the values in the column `value`. The column `typical_plant_source` names a likely source, such as the MES, the maintenance system (CMMS), a power meter or the AGV log.
3. Name the new file in the environment variable `PLANT_PARAMETERS` and run the program:

   | System | Command |
   |---|---|
   | Windows (cmd) | `set PLANT_PARAMETERS=my_plant.csv` |
   | Windows (PowerShell) | `$env:PLANT_PARAMETERS="my_plant.csv"` |
   | Linux, macOS | `export PLANT_PARAMETERS=my_plant.csv` |

   ```
   python simulate_shopfloor_factorial.py
   python analysis.py shopfloor_factorial_output/run_level_results.csv results_new
   ```
4. Compare the simulated baseline (configuration 00000) with plant records before the results are used for decisions. Supplementary Table S11 proposes acceptance criteria.

The line structure (three stages, two machines per stage, one AGV per link) is fixed in the program. The numbers of jobs, replications and product families can be changed in the parameter file.
