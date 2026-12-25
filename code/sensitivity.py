"""Repeats the factorial experiment with changed parameters (several minutes)."""
import itertools, os, sys, numpy as np, pandas as pd
from multiprocessing import Pool
import simulate_shopfloor_factorial as S, analysis as A
ALL = list(itertools.product([0, 1], repeat=5)); HD, PM, QI, EM, MC = A.FAC
OUT = ["throughput_jobs_per_shift", "makespan_min", "failures", "downtime_all_min", "process_defect_rate_pct", "escaped_defect_rate_pct", "total_energy_kwh", "total_transport_wait_min", "total_buffer_wait_min"]
def one(a):
    bits, over = a; old = {k: getattr(S, k) for k in over}
    for k, v in over.items(): setattr(S, k, v)
    c = {"config_id": "".join(map(str, bits)), **dict(zip(A.FAC, bits))}; r = [S.simulate_v2(c, i, S.make_exogenous(i-1))[0] for i in range(1, S.N_REP+1)]
    for k, v in old.items(): setattr(S, k, v)
    return r
SW = [("buffer", v, {"buffer_cap": v}, A.FAC) for v in (1, 2, 4, 8, 1000)]+[("release", v, {"RELEASE_INTERVAL": v}, A.FAC) for v in (3, 3.5, 4, 4.5, 5, 5.5, 6)]
SW += [("weight", v, {"HEALTH_WEIGHT": v}, [HD]) for v in (0, 9, 18, 36, 72, 144)]+[("standby", v, {"STANDBY_AFTER": v}, [EM]) for v in (2, 4, 6, 8, 10, 15)]
SW += [("pm", (t, d), {"PM_THRESHOLD": t, "PM_DURATION": float(d)}, [PM]) for t in (.60, .67, .74, .81, .88) for d in (2, 4, 6, 8, 10, 12)]
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "results_new"; os.makedirs(out, exist_ok=True); R = []
    with Pool() as p:
        for n, v, o, F in SW:
            d = pd.DataFrame([x for r in p.map(one, [(b, o) for b in ALL]) for x in r])
            for f in F:
                for y in OUT: m, lo, hi, _, _ = A.one(A.main_c(d, f, y)); R.append((n, v, f, y, m, (hi-lo)/2))
            print(n, v, flush=True)
    pd.DataFrame(R, columns=["sweep", "value", "factor", "outcome", "effect", "CI95_half_width"]).to_csv(f"{out}/sensitivity_sweeps.csv", index=False)
