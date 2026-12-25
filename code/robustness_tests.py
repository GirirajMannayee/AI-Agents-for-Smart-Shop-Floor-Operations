"""t-test, Wilcoxon test, sign-flip test and bootstrap interval for twelve main effects."""
import os, sys, numpy as np, pandas as pd
from scipy import stats
import analysis as A
HD, PM, QI, EM, MC = A.FAC
E = [(QI, "escaped_defect_rate_pct"), (PM, "escaped_defect_rate_pct"), (PM, "failures"), (PM, "downtime_all_min"), (PM, "throughput_jobs_per_shift"), (QI, "makespan_min"),
     (EM, "total_energy_kwh"), (EM, "throughput_jobs_per_shift"), (MC, "total_energy_kwh"), (MC, "throughput_jobs_per_shift"), (HD, "total_energy_kwh"), (HD, "makespan_min")]
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "results_new"; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(5); R = []
    C = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "run_level_results.csv"), dtype={"config_id": str})
    for f, o in E:
        a = A.main_c(C, f, o).values; m = a.mean(); s = (rng.choice([-1, 1], (99999, 72))*a).mean(1); p = (1+(abs(s) >= abs(m)-1e-12).sum())/100000; b = np.percentile(a[rng.integers(0, 72, (20000, 72))].mean(1), [2.5, 97.5])
        R.append((f, o, m, stats.ttest_1samp(a, 0).pvalue, stats.wilcoxon(a).pvalue, p, b[0], b[1], stats.shapiro(a).pvalue))
    pd.DataFrame(R, columns=["factor", "outcome", "effect", "t_test_p", "wilcoxon_p", "sign_flip_p", "bootstrap_low", "bootstrap_high", "shapiro_p"]).to_csv(f"{out}/robustness_tests.csv", index=False); print("saved in", out)
