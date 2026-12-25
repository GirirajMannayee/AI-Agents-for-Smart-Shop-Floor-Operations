"""Tests five maintenance settings with the reference seeds and with 72 new seeds."""
import os, sys, pandas as pd
import simulate_shopfloor_factorial as S, analysis as A
OUT = ["throughput_jobs_per_shift", "makespan_min", "mean_tardiness_min", "escaped_defect_rate_pct", "failures", "downtime_all_min", "total_energy_kwh"]
def run(bits, reps, th=None, du=None):
    old = S.PM_THRESHOLD, S.PM_DURATION
    if th is not None: S.PM_THRESHOLD, S.PM_DURATION = th, du
    c = {"config_id": bits, **dict(zip(A.FAC, map(int, bits)))}; d = pd.DataFrame([S.simulate_v2(c, r, S.make_exogenous(r-1))[0] for r in reps]); S.PM_THRESHOLD, S.PM_DURATION = old; return d
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "results_new"; os.makedirs(out, exist_ok=True); R = []
    for tag, reps in (("1-72 (reference seeds)", range(1, 73)), ("1001-1072 (new seeds)", range(1001, 1073))):
        b = run("00000", reps)
        for th, du in ((.74, 10.), (.81, 4.), (.88, 4.), (.81, 2.), (.88, 2.)):
            for c in ("11111", "01111", "01011"):
                d = run(c, reps, th, du)
                for y in OUT: m, lo, hi, p, _ = A.one(d[y].values-b[y].values); R.append((tag, th, du, c, y, b[y].mean(), d[y].mean(), m, lo, hi, p))
    pd.DataFrame(R, columns="replications health_threshold service_min config_id outcome baseline_mean new_mean difference CI95_low CI95_high p_raw".split()).to_csv(f"{out}/maintenance_setting_confirmation.csv", index=False)
    print("saved in", out)
