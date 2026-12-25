"""Data shared by the figures. All files are read from ../data and ../results."""
import ast, os
import numpy as np, pandas as pd
import analysis as A, simulate_shopfloor_factorial as S
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def read(p): return pd.read_csv(os.path.join(ROOT, p), dtype={"config_id": str})
C = read("data/run_level_results.csv"); SE = read("results/sensitivity_sweeps.csv").rename(columns={"CI95_half_width": "hw"})
SE["value"] = SE.value.map(lambda v: ast.literal_eval(str(v)))
M = A.main_effects(C); I = A.interactions(C); P = A.paired(C); G = A.summary(C)
def me(o, f): r = M[(M.outcome == o) & (M.factor == f)].iloc[0]; return r.effect_on_mean, r.CI95_low, r.CI95_high, r.p_holm
def cfg(b): c = {"config_id": b}; c.update(dict(zip(A.FAC, map(int, b)))); return c
z = 0
for _b in ("00000", "11111"):                      # replication closest to the mean results
    _q = C[C.config_id == _b].set_index("replication")[["throughput_jobs_per_shift", "downtime_all_min", "failures", "total_energy_kwh", "escaped_defects"]]
    z = z+(((_q-_q.mean())/_q.std())**2).sum(axis=1)
REP = int(z.idxmin())
def detail(b, rep=REP):
    r, op, dn, mc = S.simulate_v2(cfg(b), rep, S.make_exogenous(rep-1))
    return r, pd.DataFrame(op), pd.DataFrame(dn, columns=["replication", "config_id", "machine_id", "stage", "job_id", "type", "start", "end", "dur"])
