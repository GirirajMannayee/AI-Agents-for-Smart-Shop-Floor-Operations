"""Statistics of the factorial study, computed from the run-level data."""
import itertools, numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
FAC = ["health_dispatch", "preventive_maintenance", "quality_inspection", "energy_management", "material_coordination"]
AB = dict(zip(FAC, ["HD", "PM", "QI", "EM", "MC"]))
OUT = ["throughput_jobs_per_shift", "makespan_min", "mean_tardiness_min", "process_defect_rate_pct", "escaped_defect_rate_pct", "failures",
       "preventive_actions", "downtime_all_min", "downtime_within_shift_min", "availability_pct", "utilisation_pct", "total_energy_kwh",
       "energy_per_released_job_kwh", "total_transport_wait_min", "total_buffer_wait_min", "mean_health_end"]
IOUT = ["throughput_jobs_per_shift", "makespan_min", "mean_tardiness_min", "total_energy_kwh", "escaped_defect_rate_pct", "failures", "downtime_all_min"]
BOUT = ["throughput_jobs_per_shift", "process_defect_rate_pct", "escaped_defect_rate_pct", "failures", "downtime_all_min", "availability_pct",
        "total_energy_kwh", "energy_per_released_job_kwh", "total_transport_wait_min", "total_buffer_wait_min", "makespan_min", "mean_tardiness_min"]
def one(a):
    a = np.asarray(a, float); n = len(a); m = a.mean(); s = a.std(ddof=1)
    if s < 1e-12: return m, m, m, (1. if abs(m) < 1e-12 else 0.), s
    h = stats.t.ppf(.975, n-1)*s/n**.5
    return m, m-h, m+h, stats.ttest_1samp(a, 0).pvalue, s
def cube(d, o):                                   # replication x 32 configurations
    return d.pivot(index="replication", columns="config_id", values=o)
def sign(cols, f): return np.array([1 if c[FAC.index(f)] == "1" else -1 for c in cols])
def main_c(d, f, o): q = cube(d, o); return (q*sign(q.columns, f)).sum(axis=1)/16
def int_c(d, a, b, o): q = cube(d, o); return (q*sign(q.columns, a)*sign(q.columns, b)).sum(axis=1)/8   # difference in differences
def main_effects(d, outs=OUT):
    R = []
    for o in outs:
        L = [(f, o)+one(main_c(d, f, o)) for f in FAC]; h = multipletests([x[5] for x in L], method="holm")[1]
        R += [x+(p,) for x, p in zip(L, h)]
    return pd.DataFrame(R, columns=["factor", "outcome", "effect_on_mean", "CI95_low", "CI95_high", "p_raw", "SD_rep_contrast", "p_holm"])
def interactions(d, outs=IOUT):
    R = []
    for o in outs:
        L = [(o, a, b)+one(int_c(d, a, b, o)) for a, b in itertools.combinations(FAC, 2)]; h = multipletests([x[6] for x in L], method="holm")[1]
        R += [x+(p,) for x, p in zip(L, h)]
    return pd.DataFrame(R, columns=["outcome", "factor_a", "factor_b", "interaction_estimate", "CI95_low", "CI95_high", "p_raw", "SD", "p_holm"])
def paired(d, a="00000", b="11111", outs=BOUT, seed=20261225, B=10000):
    rng = np.random.default_rng(seed); R = []; ix = rng.integers(0, 72, (B, 72))
    for o in outs:
        q = cube(d, o); x, y = q[a].values, q[b].values; m, lo, hi, p, s = one(y-x); bt = (y-x)[ix].mean(1)
        R.append((o, x.mean(), x.std(ddof=1), y.mean(), y.std(ddof=1), m, lo, hi, p, *np.percentile(bt, [2.5, 97.5]), m/s, 100*m/x.mean(), np.corrcoef(x, y)[0, 1]))
    r = pd.DataFrame(R, columns=["outcome", "baseline_mean", "baseline_sd", "all_mean", "all_sd", "difference", "CI95_low", "CI95_high", "paired_p", "boot_low", "boot_high", "d_z", "relative_pct", "r"])
    r["p_holm"] = multipletests(r.paired_p, method="holm")[1]; return r
def variance_share(d, o):
    """Share of the between-configuration sum of squares by order of effect."""
    c = d.groupby("config_id")[o].mean(); T = ((c-c.mean())**2).sum(); s = {}
    for k in range(1, 6):
        for t in itertools.combinations(FAC, k):
            v = np.prod([sign(c.index, f) for f in t], axis=0); e = (c.values*v).sum()/32; s["×".join(AB[f] for f in t)] = 32*e*e/T
    return pd.Series(s)
def summary(d):
    g = d.groupby("config_id"); return pd.concat([g[FAC].first()]+[g[o].agg(["mean", "std"]).rename(columns={"mean": o+"_mean", "std": o+"_sd"}) for o in OUT], axis=1).reset_index()
if __name__ == "__main__":                          # python analysis.py [run_level_results.csv] [output folder]
    import os, sys
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "run_level_results.csv")
    out = sys.argv[2] if len(sys.argv) > 2 else "results_new"
    os.makedirs(out, exist_ok=True); d = pd.read_csv(src, dtype={"config_id": str})
    main_effects(d).to_csv(f"{out}/factorial_main_effects.csv", index=False); interactions(d).to_csv(f"{out}/factorial_two_factor_interactions.csv", index=False)
    paired(d).to_csv(f"{out}/baseline_vs_all_policies.csv", index=False); summary(d).to_csv(f"{out}/configuration_summary.csv", index=False)
    print("saved in", out)
