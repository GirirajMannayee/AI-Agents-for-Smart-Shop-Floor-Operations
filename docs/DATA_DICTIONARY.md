# Data dictionary

All data are synthetic simulation outputs. Read `config_id` as text, so that leading zeros are kept (`pd.read_csv(..., dtype={"config_id": str})`).

## data/run_level_results.csv

2,304 rows, 39 columns

| Column | Meaning |
|---|---|
| `replication` | Replication number (block of common random numbers) |
| `seed` | Random seed, 20261224 + replication |
| `config_id` | Five digits in the order HD, PM, QI, EM, MC; read as text |
| `health_dispatch` | 1 = health-aware dispatch active |
| `preventive_maintenance` | 1 = preventive maintenance active |
| `quality_inspection` | 1 = final inspection and rework active |
| `energy_management` | 1 = energy standby active |
| `material_coordination` | 1 = route selection active |
| `jobs_released` | Jobs per batch |
| `jobs_completed_by_shift` | Jobs completed within 480 min |
| `throughput_jobs_per_shift` | Same as jobs completed by the end of the shift |
| `makespan_min` | Completion time of the last job (min) |
| `mean_tardiness_min` | Mean delay after the due date (min) |
| `total_tardiness_min` | Sum of delays (min) |
| `process_defects` | Defective jobs before inspection |
| `process_defect_rate_pct` | Defective jobs before inspection (%) |
| `escaped_defects` | Jobs still defective after inspection and rework |
| `escaped_defect_rate_pct` | Jobs still defective after inspection and rework (%) |
| `failures` | Failure events in the batch |
| `preventive_actions` | Preventive services in the batch |
| `downtime_all_min` | Service and repair time, all machines, whole batch (min) |
| `downtime_within_shift_min` | Service and repair time within 480 min (min) |
| `availability_pct` | Share of shift time without downtime (%) |
| `utilisation_pct` | Processing, set-up and quality time within the shift (%) |
| `energy_processing_kwh` | Energy in the state processing (kWh) |
| `energy_setup_kwh` | Energy in the state setup (kWh) |
| `energy_idle_kwh` | Energy in the state idle (kWh) |
| `energy_maintenance_kwh` | Energy in the state maintenance (kWh) |
| `energy_repair_kwh` | Energy in the state repair (kWh) |
| `energy_inspection_kwh` | Energy in the state inspection (kWh) |
| `energy_rework_kwh` | Energy in the state rework (kWh) |
| `energy_transport_kwh` | Energy in the state transport (kWh) |
| `energy_startup_kwh` | Energy in the state startup (kWh) |
| `total_energy_kwh` | Batch energy (kWh) |
| `energy_per_released_job_kwh` | Batch energy per job (kWh) |
| `total_transport_wait_min` | Waiting time for the AGV, sum over 200 transfers (min) |
| `total_buffer_wait_min` | Part of queue time labelled as buffer waiting (min); no effect on the schedule |
| `total_setup_min` | Set-up time, all machines (min) |
| `mean_health_end` | Mean machine health at the end |

## data/job_level_outcomes.csv.gz

230,400 rows, 11 columns

| Column | Meaning |
|---|---|
| `replication` | Replication number (block of common random numbers) |
| `seed` | Random seed, 20261224 + replication |
| `config_id` | Five digits in the order HD, PM, QI, EM, MC; read as text |
| `job_id` | Job 1 to 100 |
| `release_time` | Release of the job (min) |
| `completion_time_min` | Completion of the job (min) |
| `process_defect` | 1 = defect generated in at least one operation |
| `escaped_defect` | 1 = still defective after inspection and rework (stage 3 only) |
| `due_date_min` | Due date (min) |
| `completed_by_shift` | 1 = completed within 480 min |
| `tardiness_min` | Delay after the due date (min) |

## data/machine_level_metrics.csv

13,824 rows, 16 columns

| Column | Meaning |
|---|---|
| `replication` | Replication number (block of common random numbers) |
| `seed` | Random seed, 20261224 + replication |
| `config_id` | Five digits in the order HD, PM, QI, EM, MC; read as text |
| `machine_id` | Machine 1 to 6 |
| `stage` | Production stage 1 to 3 |
| `health_final` | Machine health at the end |
| `last_available_min` | End of the last operation of the machine (min) |
| `processing_min` | Processing time (min) |
| `setup_min` | Set-up time (min) |
| `quality_time_min` | Inspection and rework time (min) |
| `waiting_min` | Idle time before operations (min) |
| `preventive_min` | Service time (min) |
| `repair_min` | Repair time (min) |
| `downtime_within_shift_min` | Service and repair time within 480 min (min) |
| `availability_pct` | Share of shift time without downtime (%) |
| `busy_share_of_batch_time_pct` | Processing, set-up and quality time as a share of the makespan (%) |

## data/downtime_intervals.csv.gz

20,833 rows, 9 columns

| Column | Meaning |
|---|---|
| `replication` | Replication number (block of common random numbers) |
| `config_id` | Five digits in the order HD, PM, QI, EM, MC; read as text |
| `machine_id` | Machine 1 to 6 |
| `stage` | Production stage 1 to 3 |
| `job_id` | Job 1 to 100 |
| `downtime_type` | preventive or failure_repair |
| `start_min` | Start (min) |
| `end_min` | End (min) |
| `duration_min` | Duration (min) |

## data/events/job_operation_events_stage3.csv.xz (stages 1 and 2 have the same columns)

230,400 rows, 49 columns

| Column | Meaning |
|---|---|
| `replication` | Replication number (block of common random numbers) |
| `seed` | Random seed, 20261224 + replication |
| `config_id` | Five digits in the order HD, PM, QI, EM, MC; read as text |
| `health_dispatch` | 1 = health-aware dispatch active |
| `preventive_maintenance` | 1 = preventive maintenance active |
| `quality_inspection` | 1 = final inspection and rework active |
| `energy_management` | 1 = energy standby active |
| `material_coordination` | 1 = route selection active |
| `job_id` | Job 1 to 100 |
| `stage` | Production stage 1 to 3 |
| `machine_id` | Machine 1 to 6 |
| `family` | Product family 0 to 3 |
| `release_time` | Release of the job (min) |
| `stage_arrival_time` | Arrival at the stage (min) |
| `buffer_wait_min` | Buffer waiting label (min) |
| `machine_previous_available` | Time at which the machine became free (min) |
| `machine_idle_gap_min` | Idle gap before the operation (min) |
| `wake_up_min` | Wake-up time after standby (min) |
| `maintenance_min` | Service time before the operation (min) |
| `maintenance_start` | Start of service (min) |
| `maintenance_end` | End of service (min) |
| `failure` | 1 = failure before the operation |
| `failure_probability` | Failure probability of the operation |
| `repair_min` | Repair time (min) |
| `repair_start` | Start of repair (min) |
| `repair_end` | End of repair (min) |
| `setup_min` | Set-up time (min) |
| `setup_start` | Start of set-up (min) |
| `setup_end` | End of set-up (min) |
| `processing_min` | Processing time (min) |
| `process_start` | Start of processing (min) |
| `process_end` | End of processing (min) |
| `health_before` | Health before wear of the operation |
| `health_after` | Health after the operation |
| `defect_probability` | Defect probability of the operation |
| `defect_generated` | 1 = defect in this operation |
| `job_defect_so_far` | 1 = job already defective |
| `inspection_min` | Inspection time (min) |
| `rework_min` | Rework time (min) |
| `escaped_defect` | 1 = still defective after inspection and rework (stage 3 only) |
| `transport_wait_min` | Waiting time for the AGV (min) |
| `transport_min` | Travel time (min) |
| `transport_start` | Start of transport (min) |
| `transport_end` | End of transport (min) |
| `agv_id` | AGV of the link (0 = no transport) |
| `route_id` | 1 = route A, 2 = route B, 0 = no transport |
| `operation_completion` | End of the operation including inspection and rework (min) |
| `processing_energy_kwh` | Processing energy (kWh) |
| `setup_energy_kwh` | Set-up energy (kWh) |

## results/

| File | Content |
|---|---|
| `factorial_main_effects.csv` | Effect, 95% CI, unadjusted and Holm-adjusted *p*-value of each policy on 16 outcomes |
| `factorial_two_factor_interactions.csv` | Difference in differences for ten pairs and seven outcomes |
| `baseline_vs_all_policies.csv` | Paired comparison of 00000 and 11111 with *t* and bootstrap intervals |
| `configuration_summary.csv` | Mean and standard deviation for 32 configurations |
| `sensitivity_sweeps.csv` | Main effects for changed release interval, buffer limit, health weight, standby delay and maintenance setting (`pm`: threshold, service time) |
| `maintenance_setting_confirmation.csv` | Differences from the baseline for five maintenance settings, reference and new seeds |
| `robustness_tests.csv` | *t*-test, Wilcoxon, sign-flip and bootstrap results for 12 effects |
