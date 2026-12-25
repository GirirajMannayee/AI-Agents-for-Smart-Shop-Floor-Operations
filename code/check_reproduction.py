"""Repeats all 2,304 runs in memory and compares them with ../data/run_level_results.csv."""
import itertools, os, pandas as pd
import simulate_shopfloor_factorial as S, analysis as A
if __name__ == "__main__":
    ref = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "run_level_results.csv"), dtype={"config_id": str}); R = []
    for b in itertools.product("01", repeat=5):
        c = {"config_id": "".join(b), **dict(zip(A.FAC, map(int, b)))}; R += [S.simulate_v2(c, r, S.make_exogenous(r-1))[0] for r in range(1, S.N_REP+1)]
    k = ["config_id", "replication"]; a = pd.DataFrame(R).sort_values(k).reset_index(drop=True); ref = ref.sort_values(k).reset_index(drop=True); n = ref.select_dtypes("number").columns
    d = (a[n]-ref[n]).abs().max().max(); print(f"{len(a)} runs, largest deviation {d:.2e}:", "PASSED" if len(a) == len(ref) and d < 1e-8 else "FAILED")
