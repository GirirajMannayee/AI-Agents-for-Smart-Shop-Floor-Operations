"""Data figures 3-10 and S1-S8."""
from fig_common import *
from prep import *
from scipy import stats
from matplotlib.lines import Line2D
FC = {"HD": "#1F4E8C", "PM": "#B8501B", "QI": "#6A4C93", "EM": "#1B7F79", "MC": "#8A6D1D"}; MK = dict(zip(FC, "osD^v")); LS = dict(zip(FC, ["-", "--", "-.", ":", (0, (5, 1, 1, 1, 1, 1))]))
AB = A.AB; FN = {"HD": "Health dispatch", "PM": "Preventive maint.", "QI": "Quality inspection", "EM": "Energy standby", "MC": "Route selection"}
O = {"throughput_jobs_per_shift": "Throughput\n(jobs per shift)", "makespan_min": "Makespan (min)", "mean_tardiness_min": "Mean tardiness\n(min)", "escaped_defect_rate_pct": "Escaped defects\n(percentage points)", "failures": "Failures\n(per batch)", "downtime_all_min": "Downtime\n(min per batch)", "total_energy_kwh": "Batch energy\n(kWh)"}
def src(n, **k): SRC[n] = k
rng = np.random.default_rng(1)
def panel(fig, r): return fig.add_axes(r)
def fig3():
    fig, ax = plt.subplots(2, 2, figsize=(W2, 128*MM)); a = C[C.config_id == "00000"]; b = C[C.config_id == "11111"]; o_ = {}
    for i, (x, (o, l)) in enumerate(zip(ax.flat, [("throughput_jobs_per_shift", "Throughput (jobs per shift)"), ("escaped_defect_rate_pct", "Escaped defect rate (%)"), ("downtime_all_min", "Downtime (min per batch)"), ("total_energy_kwh", "Batch energy (kWh)")])):
        for k, (d, c, cl) in enumerate(((a, CC, CCl), (b, CA, CAl))):
            v = d.sort_values("replication")[o].values; g = np.linspace(v.min()-.12*np.ptp(v), v.max()+.12*np.ptp(v), 300); y = stats.gaussian_kde(v)(g); y = y/y.max()*.34
            if o.startswith("esc"): m_ = g >= 0; g, y = g[m_], y[m_]
            s = -1 if k == 0 else 1; x.fill_betweenx(g, k+s*.12, k+s*(.12+y), fc=cl, ec=c, lw=1.5)
            x.boxplot(v, positions=[k], widths=.15, patch_artist=True, showfliers=False, boxprops=dict(fc="white", ec=c, lw=1.5), medianprops=dict(color=c, lw=2), whiskerprops=dict(color=c, lw=1.4), capprops=dict(color=c, lw=1.4), manage_ticks=False)
            o_[f"{o} {'baseline' if k==0 else 'all policies'}"] = v
        for u, w in zip(a.sort_values("replication")[o], b.sort_values("replication")[o]): x.plot([.13, .87], [u, w], c="#9A9A9A", lw=.6, alpha=.55, zorder=0)
        x.set_xticks([0, 1], ["Baseline (00000)", "All policies (11111)"]); x.set_xlim(-.6, 1.6); x.set_ylabel(l); minor(x, x=False); letter(x, "ABCD"[i])
        p = P[P.outcome == o].iloc[0]; x.text(.5, .975, f"Δ = {p.difference:+.2f}".replace("-", "−"), transform=x.transAxes, ha="center", va="top", fontsize=9, fontweight="bold"); lo, hi = x.get_ylim(); x.set_ylim(lo, hi+.1*(hi-lo))
        if o.startswith("esc"): x.set_ylim(-1, None)
    fig.subplots_adjust(left=.085, right=.985, top=.955, bottom=.06, hspace=.27, wspace=.24); src(3, data=pd.DataFrame(o_)); return save(fig, "Figure_3")
def fig4():
    fig, ax = plt.subplots(2, 3, figsize=(W2, 112*MM)); T = []
    for i, (x, o) in enumerate(zip(ax.flat, ["throughput_jobs_per_shift", "makespan_min", "total_energy_kwh", "escaped_defect_rate_pct", "failures", "downtime_all_min"])):
        x.axvline(0, c="#777777", lw=1.3, ls="--", zorder=0)
        for k, f in enumerate(A.FAC):
            e, lo, hi, p = me(o, f); s = AB[f]; sg = p < .05
            x.errorbar(e, 4-k, xerr=[[e-lo], [hi-e]], fmt=MK[s], ms=7.5, mfc=FC[s] if sg else "white", mec=FC[s], mew=1.7, ecolor=FC[s], elinewidth=2, capsize=3.5, capthick=1.6); T.append((o, s, e, lo, hi, p))
        x.set_yticks(range(5), list(FC)[::-1]); x.set_ylim(-.6, 4.6); x.set_xlabel("Main effect: "+O[o].replace("\n", " ") if False else O[o]); x.margins(x=.12); minor(x, y=False); letter(x, "ABCDEF"[i]); x.tick_params(axis="y", right=False)
        for t, s in zip(x.get_yticklabels(), list(FC)[::-1]): t.set_color(FC[s]); t.set_fontweight("bold")
    fig.legend([Line2D([], [], marker="o", ls="", ms=7, mfc="#444444", mec="#444444"), Line2D([], [], marker="o", ls="", ms=7, mfc="white", mec="#444444", mew=1.6)], ["Holm-adjusted $p$ < 0.05", "not significant"], loc="lower center", ncol=2, handletextpad=.2)
    fig.subplots_adjust(left=.05, right=.985, top=.95, bottom=.175, hspace=.52, wspace=.2); src(4, data=pd.DataFrame(T, columns=["outcome", "factor", "effect", "CI95 low", "CI95 high", "p Holm"])); return save(fig, "Figure_4")
def fig5():
    fig, ax = plt.subplots(1, 2, figsize=(W2, 74*MM), width_ratios=[1.15, 1]); x = ax[0]; T = []
    lab = ["neither", "PM", "QI", "PM + QI"]; w = .41
    for k, (q, m) in enumerate([(0, 0), (0, 1), (1, 0), (1, 1)]):
        d = C[(C.quality_inspection == q) & (C.preventive_maintenance == m)].groupby("replication")[["process_defect_rate_pct", "escaped_defect_rate_pct"]].mean()
        for j, (o, c, h) in enumerate((("process_defect_rate_pct", "#CFCFCF", ""), ("escaped_defect_rate_pct", "#6A4C93", "//"))):
            v = d[o]; e = stats.t.ppf(.975, 71)*v.std()/72**.5; x.bar(k+(j-.5)*w, v.mean(), w, fc=c, ec="#222222", lw=1.4, hatch=h, yerr=e, error_kw=dict(lw=1.6, capsize=3.5, capthick=1.5)); x.text(k+(j-.5)*(w+.09), v.mean()+e+.25, f"{v.mean():.2f}", ha="center", fontsize=8); T.append((lab[k], o, v.mean(), e))
    x.set_xticks(range(4), lab); x.set_xlabel("Active quality-related policies"); x.set_ylabel("Defect rate (%)"); x.set_ylim(0, 14); minor(x, x=False); letter(x, "A")
    x.legend([Rectangle((0, 0), 1, 1, fc="#CFCFCF", ec="#222222", lw=1.3), Rectangle((0, 0), 1, 1, fc="#6A4C93", ec="#222222", lw=1.3, hatch="//")], ["process defects", "escaped defects"], loc="upper right", ncol=2, columnspacing=1)
    x = ax[1]; d = np.linspace(0, 1, 101); base = [t[2] for t in T if t[1].startswith("process")]
    for r, ls, c in ((.95, "-", "#6A4C93"), (.75, "--", "#1B7F79"), (.5, ":", "#B8501B")): x.plot(100*d, 100*(1-d*r), ls=ls, c=c, lw=2.2, label=f"rework success {100*r:.0f}%")
    q0 = C[C.quality_inspection == 1]; ob = 100*q0.escaped_defects.sum()/q0.process_defects.sum(); x.plot(92, ob, "D", ms=9, mfc="#D1561F", mec="#222222", mew=1.3, zorder=5, label="simulated, all QI runs")
    x.set_xlim(0, 104); x.set_ylim(0, 104); x.set_xlabel("Detection probability (%)"); x.set_ylabel("Defective jobs that escape (%)"); minor(x); x.legend(loc="lower left"); letter(x, "B")
    fig.subplots_adjust(left=.07, right=.985, top=.915, bottom=.155, wspace=.2); src(5, A=pd.DataFrame(T, columns=["policies", "outcome", "mean", "CI half-width"]), B=pd.DataFrame({"detection %": 100*d, **{f"escape % at success {r}": 100*(1-d*r) for r in (.95, .75, .5)}})); fig5.ob = ob; return save(fig, "Figure_5")
def fig6():
    fig = plt.figure(figsize=(W2, 78*MM)); x = fig.add_axes([.075, .165, .37, .745])
    u = C[C.preventive_maintenance == 0]; v = C[C.preventive_maintenance == 1]; rep0 = (u.downtime_all_min).mean(); pmm = v.preventive_actions.mean()*10; rep1 = v.downtime_all_min.mean()-pmm
    S_ = [("PM off:\nrepair", 0, rep0, "#7C92AB"), ("Repair\navoided", rep1, rep0-rep1, "#1B7F79"), ("Service\nadded", rep1, pmm, "#B8501B"), ("PM on:\ntotal", 0, rep1+pmm, "#7C92AB")]
    for k, (n, b, h, c) in enumerate(S_): x.bar(k, h, .62, bottom=b, fc=c, ec="#222222", lw=1.4); x.text(k, b+h+4, ("−" if k == 1 else "+" if k == 2 else "")+f"{h:.1f}", ha="center", fontsize=9, fontweight="bold")
    for k, y in ((0, rep0), (1, rep1), (2, rep1+pmm)): x.plot([k+.31, k+.69], [y, y], c="#222222", lw=1.2)
    x.set_xticks(range(4), [s[0] for s in S_]); x.set_ylim(0, 270); x.set_ylabel("Downtime (min per batch)"); minor(x, x=False); letter(x, "A")
    p = SE[(SE.sweep == "pm") & (SE.outcome == "downtime_all_min")]; q = pd.DataFrame({"th": [k[0] for k in p.value], "du": [k[1] for k in p.value], "e": p.effect.values, "hw": p.hw.values}); Z = q.pivot(index="th", columns="du", values="e"); H = q.pivot(index="th", columns="du", values="hw")
    x = fig.add_axes([.55, .165, .345, .745]); im = x.imshow(Z.values, origin="lower", aspect="auto", cmap="RdBu_r", vmin=-130, vmax=130)
    for i in range(5):
        for j in range(6): e = Z.values[i, j]; ns = abs(e) < H.values[i, j]; x.text(j, i, f"{e:+.0f}".replace("-", "−")+("\nn.s." if ns else ""), ha="center", va="center", fontsize=8.5, color="white" if abs(e) > 75 else "black", linespacing=1)
    x.add_patch(Rectangle((3.5, 1.5), 1, 1, fc="none", ec="black", lw=2.6)); x.set_xticks(range(6), Z.columns.astype(int)); x.set_yticks(range(5), [f"{t:.2f}" for t in Z.index]); x.tick_params(top=False, right=False, length=3); x.set_xlabel("Service duration (min)"); x.set_ylabel("Health threshold"); letter(x, "B")
    cx = fig.add_axes([.91, .165, .018, .745]); cb = fig.colorbar(im, cax=cx); cb.set_label("PM effect on downtime (min)", fontweight="bold"); cb.ax.tick_params(length=3)
    src(6, A=pd.DataFrame(S_, columns=["step", "base", "height", "colour"]).iloc[:, :3], B=q); fig6.v = (rep0, rep1, pmm); return save(fig, "Figure_6")
def fig7():
    fig, ax = plt.subplots(1, 2, figsize=(W2, 76*MM), width_ratios=[1.55, 1]); x = ax[0]
    k = ["processing", "setup", "idle", "transport", "repair", "maintenance", "inspection", "rework", "startup"]; c = C[C.config_id.isin(["00000", "11111"])].groupby("config_id")[[f"energy_{i}_kwh" for i in k]].mean(); d = c.loc["11111"]-c.loc["00000"]
    a0, a1 = c.loc["00000"].sum(), c.loc["11111"].sum(); order = ["idle", "transport", "repair", "setup", "maintenance", "inspection", "rework", "startup"]
    x.bar(0, a0, .65, fc="#7C92AB", ec="#222222", lw=1.4); x.text(0, a0+.25, f"{a0:.1f}", ha="center", fontsize=9, fontweight="bold"); y = a0
    for j, n in enumerate(order, 1):
        e = d[f"energy_{n}_kwh"]; x.bar(j, abs(e), .65, bottom=min(y, y+e), fc="#1B7F79" if e < 0 else "#D1561F", ec="#222222", lw=1.3); x.plot([j-.68, j-.32], [y, y], c="#222222", lw=1.1); x.text(j, (y+e-.35 if j == 1 else max(y, y+e)+.25 if j < 8 else y-.35), f"{e:+.2f}".replace("-", "−"), ha="center", va="top" if j == 1 else "bottom" if j < 8 else "top", fontsize=8.2); y += e
    x.plot([8.32, 8.68], [y, y], c="#222222", lw=1.1); x.bar(9, a1, .65, fc="#7C92AB", ec="#222222", lw=1.4); x.text(9, a1+.25, f"{a1:.1f}", ha="center", fontsize=9, fontweight="bold")
    x.set_xticks(range(10), ["Baseline", "Idle", "Transport", "Repair", "Set-up", "Service", "Inspection", "Rework", "Start-up", "All\npolicies"], rotation=40, ha="right", rotation_mode="anchor"); x.set_ylim(418, 441.5); x.set_ylabel("Batch energy (kWh)"); minor(x, x=False); letter(x, "A")
    x.text(.96, .945, "axis starts at 418 kWh", transform=x.transAxes, ha="right", va="top", fontsize=8.2, color=GR)
    x = ax[1]; T = []
    for m, c_, mk, ls in ((0, CC, "o", "-"), (1, CA, "s", "--")):
        for q, fill in ((0, True), (1, False)):
            v = [C[(C.energy_management == e) & (C.material_coordination == m) & (C.quality_inspection == q)].groupby("replication").total_energy_kwh.mean() for e in (0, 1)]
            x.errorbar([0, 1], [i.mean() for i in v], yerr=[1.994*i.std()/72**.5 for i in v], c=c_, marker=mk, ls=ls, ms=7.5, mfc=c_ if fill else "white", mew=1.7, capsize=3, label=f"MC {'on' if m else 'off'}, QI {'on' if q else 'off'}"); T += [(m, q, e, i.mean()) for e, i in enumerate(v)]
    x.set_xticks([0, 1], ["EM off", "EM on"]); x.set_xlim(-.25, 1.25); x.set_ylabel("Batch energy (kWh)"); x.set_ylim(422, 452); minor(x, x=False); x.legend(loc="upper center", ncol=2, columnspacing=.7, handlelength=1.5, handletextpad=.35, fontsize=8, borderaxespad=.2); letter(x, "B")
    fig.subplots_adjust(left=.08, right=.985, top=.92, bottom=.2, wspace=.24); src(7, A=d.rename("change kWh").reset_index(), B=pd.DataFrame(T, columns=["MC", "QI", "EM", "mean kWh"])); return save(fig, "Figure_7")
IO = ["throughput_jobs_per_shift", "makespan_min", "mean_tardiness_min", "total_energy_kwh", "escaped_defect_rate_pct", "failures", "downtime_all_min"]
def fig8():
    q = I.copy(); q["pair"] = q.factor_a.map(AB)+"×"+q.factor_b.map(AB); q["t"] = q.interaction_estimate/(q.SD/72**.5); Z = q.pivot(index="outcome", columns="pair", values="t").loc[IO]; E = q.pivot(index="outcome", columns="pair", values="interaction_estimate").loc[IO]; H = q.pivot(index="outcome", columns="pair", values="p_holm").loc[IO]; Z = Z[list(q.pair.unique())]; E = E[Z.columns]; H = H[Z.columns]
    fig = plt.figure(figsize=(W2, 84*MM)); x = fig.add_axes([.155, .12, .755, .85]); im = x.imshow(Z.values, cmap="PuOr_r", vmin=-12, vmax=12, aspect="auto")
    for i in range(7):
        for j in range(10): s = H.values[i, j] < .05; e = E.values[i, j]; x.text(j, i, ("0.00" if abs(e) < .005 else f"{e:+.2f}".replace("-", "−"))+("*" if s else ""), ha="center", va="center", fontsize=8.8 if s else 8.2, fontweight="bold" if s else "normal", color="white" if abs(Z.values[i, j]) > 8.5 else "black")
    x.set_xticks(range(10), Z.columns); x.set_yticks(range(7), [{"escaped_defect_rate_pct": "Escaped\ndefects (pp)"}.get(o, O[o].replace(" per shift", "").replace(" per batch", "").replace("(per batch)", "(count)").replace("\n(jobs)", "\n(jobs)")) for o in IO]); x.tick_params(top=False, right=False, length=3)
    x.set_xticks(np.arange(-.5, 10), minor=True); x.set_yticks(np.arange(-.5, 7), minor=True); x.grid(which="minor", color="white", lw=2); x.tick_params(which="minor", length=0); x.set_xlabel("Pair of policies")
    cb = fig.colorbar(im, cax=fig.add_axes([.925, .12, .016, .85])); cb.set_label("$t$ value of the interaction", fontweight="bold"); cb.ax.tick_params(length=3)
    src(8, data=q); return save(fig, "Figure_8")
def fig9():
    fig, ax = plt.subplots(1, 3, figsize=(W2, 72*MM)); q = SE[SE.sweep == "release"]; j = {"HD": -.06, "PM": -.03, "QI": 0, "EM": .03, "MC": .06}
    for i, (x, o) in enumerate(zip(ax, ["throughput_jobs_per_shift", "makespan_min", "total_energy_kwh"])):
        x.axhline(0, c="#777777", lw=1.2, ls="--", zorder=0)
        for f in A.FAC: s = AB[f]; r = q[(q.outcome == o) & (q.factor == f)].sort_values("value"); x.errorbar(r.value.astype(float)+j[s], r.effect, yerr=r.hw, c=FC[s], marker=MK[s], ls=LS[s], lw=1.9, ms=6, capsize=2.5, elinewidth=1.3, label=s)
        x.axvline(5.0, c="#999999", lw=1.2, ls=":", zorder=0); x.set_xlabel("Release interval (min)"); x.set_ylabel("Effect on "+{0: "throughput (jobs)", 1: "makespan (min)", 2: "energy (kWh)"}[i]); minor(x); letter(x, "ABC"[i]); x.set_xlim(2.75, 6.25)
    fig.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=5, handlelength=3); fig.subplots_adjust(left=.075, right=.985, top=.92, bottom=.255, wspace=.33); src(9, data=q.assign(value=q.value.astype(float))); return save(fig, "Figure_9")
def pareto(g):                       # maximise throughput; minimise energy, escaped defects, downtime
    v = np.c_[-g.throughput_jobs_per_shift_mean, g.total_energy_kwh_mean, g.escaped_defect_rate_pct_mean, g.downtime_all_min_mean]; return np.array([not any((w <= u).all() and (w < u).any() for w in v) for u in v])
def fig10():
    fig = plt.figure(figsize=(W2, 98*MM)); x = fig.add_axes([.085, .125, .895, .8]); g = G.copy(); g["pareto"] = pareto(g)
    for _, r in g.iterrows():
        c = "#6A4C93" if r.quality_inspection else "#1F4E8C"; m = "s" if r.preventive_maintenance else "o"; x.scatter(r.total_energy_kwh_mean, r.throughput_jobs_per_shift_mean, marker=m, s=85, fc=c if r.energy_management else "white", ec=c, lw=1.9, zorder=3)
    nd = g[~g.pareto]
    x.axhline(0, lw=0)
    for b, dx, dy, ha in (("00000", 1.6, .33, "left"), ("11111", 1.0, .42, "left"), ("00011", 1.0, -.45, "left"), ("00001", 1.5, .0, "left"), ("01100", -1.2, -.32, "right"), ("01011", -.7, .33, "right")):
        r = g[g.config_id == b].iloc[0]; x.annotate(b, (r.total_energy_kwh_mean, r.throughput_jobs_per_shift_mean), xytext=(r.total_energy_kwh_mean+dx, r.throughput_jobs_per_shift_mean+dy), fontsize=9, fontweight="bold", ha=ha, va="center", arrowprops=dict(arrowstyle="-", lw=1.1, color="#444444", shrinkA=1, shrinkB=5))
    x.set_xlim(421.5, 446); x.set_ylim(76.8, 81.4); x.set_xlabel("Mean batch energy (kWh)"); x.set_ylabel("Mean throughput (jobs per shift)"); minor(x)
    L = lambda m, f, e: Line2D([], [], marker=m, ls="", ms=8.5, mfc=f, mec=e, mew=1.8)
    x.legend([L("o", "#1F4E8C", "#1F4E8C"), L("o", "#6A4C93", "#6A4C93"), L("o", "#777777", "#777777"), L("s", "#777777", "#777777"), L("D", "#777777", "#777777"), L("D", "white", "#777777")], ["blue: QI off", "purple: QI on", "circle: PM off", "square: PM on", "filled: EM on", "open: EM off"], loc="upper right", ncol=3, handletextpad=.2, columnspacing=1.2)
    fig10.g = g; src(10, data=g[["config_id", "throughput_jobs_per_shift_mean", "total_energy_kwh_mean", "escaped_defect_rate_pct_mean", "downtime_all_min_mean", "pareto"]]); return save(fig, "Figure_10")
def s1():
    fig, x = plt.subplots(figsize=(W1, 74*MM)); h = np.linspace(.35, 1, 200); pf = np.minimum(.25, .012+.055*(1-h)); d0 = np.minimum(.3, .008+.11*(1-h)); d1 = np.minimum(.3, .016+.11*(1-h))
    x.axvspan(.35, .74, fc="#FBE7DC", zorder=0); x.text(.545, 9.2, "service zone\n(PM on)", ha="center", va="top", fontsize=8.5, color="#B8501B")
    x.plot(h, 100*pf, c=CC, lw=2.3, label="failure $p_f$"); x.plot(h, 100*d1, c="#6A4C93", ls="--", lw=2.3, label="defect $p_d$, family change"); x.plot(h, 100*d0, c="#1B7F79", ls=":", lw=2.6, label="defect $p_d$, same family")
    x.set_xlim(1, .35); x.set_ylim(0, 12.5); x.set_xlabel("Machine health $H_m$"); x.set_ylabel("Probability per operation (%)"); minor(x); x.legend(loc="upper left", handlelength=2.4); fig.subplots_adjust(left=.145, right=.965, top=.97, bottom=.15); src("S1", data=pd.DataFrame({"H": h, "pf": pf, "pd same": d0, "pd change": d1})); return save(fig, "Supplementary_Figure_S1")
def s2():
    r, op, dn = detail("11111"); fig, x = plt.subplots(figsize=(W2, 78*MM)); K = {"processing": "#A9C1E0", "setup": "#E5C76B", "quality": "#6A4C93", "service": "#D1561F", "repair": "#22384F"}; t0, t1 = 180, 360
    def bar(m, a, b, c):
        a, b = max(a, t0), min(b, t1)
        if b > a: x.barh(6-m, b-a, left=a, height=.62, fc=c, ec="#333333", lw=.7)
    for q in op.itertuples(): bar(q.machine_id, q.process_start, q.process_end, K["processing"]); bar(q.machine_id, q.setup_start, q.setup_end, K["setup"]); bar(q.machine_id, q.process_end, q.operation_completion, K["quality"])
    for q in dn.itertuples(): bar(q.machine_id, q.start, q.end, K["service"] if q.type == "preventive" else K["repair"])
    x.set_yticks(range(6), [f"M{6-i}" for i in range(6)]); x.set_ylim(-.6, 5.6); x.set_xlim(t0, t1); x.set_xlabel("Simulated time (min)"); minor(x, y=False); x.tick_params(axis="y", right=False)
    fig.legend([Rectangle((0, 0), 1, 1, fc=c, ec="#333333", lw=1) for c in K.values()], ["processing", "set-up", "inspection and rework", "preventive service", "failure repair"], loc="upper center", ncol=5, columnspacing=1.2); fig.subplots_adjust(left=.05, right=.98, top=.9, bottom=.155); src("S2", operations=op[["job_id", "machine_id", "setup_start", "setup_end", "process_start", "process_end", "operation_completion"]], downtime=dn); return save(fig, "Supplementary_Figure_S2")
def s3():
    fig, ax = plt.subplots(1, 2, figsize=(W2, 74*MM), sharey=True); col = ["#1F4E8C", "#4F81BD", "#B8501B", "#E39A6F", "#1B7F79", "#6FB8B2"]; T = []
    for i, (x, b) in enumerate(zip(ax, ["00000", "11111"])):
        _, op, _ = detail(b); x.axhline(.74, c="#222222", lw=1.5, ls="--", zorder=0)
        for m in range(1, 7): q = op[op.machine_id == m].sort_values("process_end"); x.step(q.process_end, q.health_after, where="post", c=col[m-1], lw=1.8, ls="-" if m % 2 else "-.", label=f"M{m}"); T.append(q[["config_id", "machine_id", "process_end", "health_after"]])
        x.set_xlabel("Simulated time (min)"); minor(x); letter(x, "AB"[i]); x.set_xlim(0, 640); x.set_ylim(.45, 1.03); x.text(.97, .95, ["Baseline (00000)", "All policies (11111)"][i], transform=x.transAxes, ha="right", va="top", fontsize=9, fontweight="bold")
    ax[0].set_ylabel("Machine health $H_m$"); ax[1].text(20, .705, "threshold 0.74", fontsize=8.5); fig.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=6, handlelength=2.6); fig.subplots_adjust(left=.075, right=.98, top=.92, bottom=.245, wspace=.07); src("S3", data=pd.concat(T)); return save(fig, "Supplementary_Figure_S3")
def s4():
    J = read("data/job_level_outcomes.csv.gz"); fig, x = plt.subplots(figsize=(W1, 74*MM)); T = {}
    for b, c, ls, l in (("00000", CC, "-", "baseline"), ("00001", "#8A6D1D", "-.", "MC only"), ("00100", "#6A4C93", ":", "QI only"), ("11111", CA, "--", "all policies")):
        v = np.sort(J[J.config_id == b].tardiness_min.values); x.plot(v, 100*np.arange(1, len(v)+1)/len(v), c=c, ls=ls, lw=2.1, label=l); T[l] = v
    x.set_xlim(0, 260); x.set_ylim(0, 102); x.set_xlabel("Tardiness of a job (min)"); x.set_ylabel("Cumulative share of jobs (%)"); minor(x); x.legend(loc="lower right", handlelength=2.6); fig.subplots_adjust(left=.155, right=.965, top=.97, bottom=.15); src("S4", data=pd.DataFrame(T)); return save(fig, "Supplementary_Figure_S4")
def s5():
    fig, ax = plt.subplots(1, 2, figsize=(W2, 72*MM)); x = ax[0]; n = np.arange(5, 201); T = {"n": n}
    for o, c, ls, l in (("downtime_all_min", CC, "-", "downtime"), ("failures", "#B8501B", "--", "failures"), ("throughput_jobs_per_shift", "#1B7F79", "-.", "throughput"), ("total_energy_kwh", "#6A4C93", ":", "energy")):
        p = P[P.outcome == o].iloc[0]; s = abs(p.difference/p.d_z); y = 100*stats.t.ppf(.975, n-1)*s/np.sqrt(n)/abs(p.difference); x.plot(n, y, c=c, ls=ls, lw=2.2, label=l); T[o] = y
    x.axvline(72, ymin=.24, c="#777777", lw=1.4, ls="--"); x.text(70, 260, "72 runs", ha="right", fontsize=8.5); x.set_xscale("log"); x.set_yscale("log"); x.set_xticks([5, 10, 20, 50, 100, 200], ["5", "10", "20", "50", "100", "200"]); x.set_yticks([1, 3, 10, 30, 100, 300], ["1", "3", "10", "30", "100", "300"]); x.minorticks_off(); x.set_xlim(5, 200); x.set_xlabel("Paired replications"); x.set_ylabel("CI half-width (% of difference)"); x.set_ylim(1, 400); x.legend(loc="lower left", ncol=2, columnspacing=1, handlelength=2.2); letter(x, "A")
    x = ax[1]; r = P.set_index("outcome").r; k = [("total_energy_kwh", "Energy"), ("failures", "Failures"), ("downtime_all_min", "Downtime"), ("throughput_jobs_per_shift", "Throughput"), ("makespan_min", "Makespan"), ("escaped_defect_rate_pct", "Escaped defects")]; R = []
    for i, (o, l) in enumerate(k):
        p = P[P.outcome == o].iloc[0]; vi = p.baseline_sd**2+p.all_sd**2; vd = (p.difference/p.d_z)**2; R.append((l, vi/vd)); x.plot([1, vi/vd], [5-i]*2, c="#9AA5B1", lw=2.4, zorder=1); x.plot(vi/vd, 5-i, "o", ms=9, c=CC); x.text(vi/vd+.3, 5-i, f"{vi/vd:.1f}", va="center", fontsize=9)
    x.axvline(1, c="#777777", lw=1.3, ls="--", zorder=0); x.set_yticks(range(6), [l for _, l in k][::-1]); x.set_xlim(0, 10); x.set_ylim(-.6, 5.6); x.set_xlabel("Variance ratio (independent / common)"); minor(x, y=False); x.tick_params(axis="y", right=False); letter(x, "B"); s5.R = dict(R)
    fig.subplots_adjust(left=.085, right=.985, top=.92, bottom=.16, wspace=.42); src("S5", A=pd.DataFrame(T), B=pd.DataFrame(R, columns=["outcome", "variance ratio"])); return save(fig, "Supplementary_Figure_S5")
def s6():
    fig, ax = plt.subplots(2, 3, figsize=(W2, 112*MM)); T = {}
    for i, (x, (f, o, l)) in enumerate(zip(ax.flat, [("quality_inspection", "escaped_defect_rate_pct", "QI: escaped defects"), ("preventive_maintenance", "downtime_all_min", "PM: downtime"), ("preventive_maintenance", "failures", "PM: failures"), ("energy_management", "total_energy_kwh", "EM: energy"), ("material_coordination", "throughput_jobs_per_shift", "MC: throughput"), ("health_dispatch", "makespan_min", "HD: makespan")])):
        v = np.sort(A.main_c(C, f, o)); z_ = (v-v.mean())/v.std(ddof=1); t = stats.norm.ppf((np.arange(1, 73)-.375)/72.25); x.plot([-3, 3], [-3, 3], c="#777777", lw=1.4, ls="--"); x.plot(t, z_, MK[AB[f]], ms=5, mfc="white", mec=FC[AB[f]], mew=1.3); x.set_title(l, fontsize=9.2, fontweight="bold", loc="right"); x.set_xlim(-3, 3); x.set_ylim(-3.9, 3.9); minor(x); letter(x, "ABCDEF"[i]); T[l] = z_
        if i > 2: x.set_xlabel("Normal quantile")
        if i % 3 == 0: x.set_ylabel("Standardised contrast")
    T["normal quantile"] = t; fig.subplots_adjust(left=.07, right=.985, top=.945, bottom=.1, hspace=.32, wspace=.2); src("S6", data=pd.DataFrame(T)); return save(fig, "Supplementary_Figure_S6")
def s7():
    fig, ax = plt.subplots(1, 2, figsize=(W2, 72*MM)); w = SE[SE.sweep == "weight"]; x = ax[0]; x.axhline(0, c="#777777", lw=1.2, ls="--")
    for o, c, m, l in (("makespan_min", CC, "o", "makespan (min)"), ("throughput_jobs_per_shift", "#D1561F", "s", "throughput (jobs)")): r = w[w.outcome == o]; x.errorbar(range(6), r.effect, yerr=r.hw, c=c, marker=m, ls="-" if m == "o" else "--", ms=7, capsize=3, label=l)
    x.set_xticks(range(6), ["0", "9", "18", "36", "72", "144"]); x.axvline(2, c="#999999", lw=1.2, ls=":", zorder=0); x.set_xlabel("Health weight $λ$ (min)"); x.set_ylabel("Effect of health dispatch"); minor(x, x=False); x.legend(loc="upper left"); letter(x, "A")
    x = ax[1]; r = SE[(SE.sweep == "standby") & (SE.outcome == "total_energy_kwh")]; v = r.value.astype(float); x.fill_between(v, r.effect-r.hw, r.effect+r.hw, fc="#CDE8E5", ec="none"); x.plot(v, r.effect, c="#1B7F79", marker="^", ms=8); x.axvline(6, c="#999999", lw=1.2, ls=":", zorder=0); x.set_xlabel("Idle time before standby (min)"); x.set_ylabel("Effect of EM on energy (kWh)"); minor(x); letter(x, "B"); x.set_ylim(-8.4, -3.6)
    fig.subplots_adjust(left=.08, right=.985, top=.92, bottom=.16, wspace=.24); src("S7", weight=w.assign(value=w.value.astype(float)), standby=r.assign(value=v)); return save(fig, "Supplementary_Figure_S7")
def s8():
    m = read("data/machine_level_metrics.csv"); m["makespan"] = m.groupby(["config_id", "replication"]).last_available_min.transform("max"); fig, x = plt.subplots(figsize=(W2, 80*MM)); K = [("processing_min", "processing", "#A9C1E0"), ("setup_min", "set-up", "#E5C76B"), ("quality_time_min", "inspection and rework", "#6A4C93"), ("preventive_min", "preventive service", "#D1561F"), ("repair_min", "failure repair", "#22384F"), ("rest", "idle or wake-up", "#F1F1F1")]
    m["rest"] = m.makespan-m[[k for k, _, _ in K[:-1]]].sum(axis=1); q = m[m.config_id.isin(["00000", "11111"])].groupby(["stage", "config_id"])[[k for k, _, _ in K]+["makespan"]].mean(); L = []
    for i, ((s, b), r) in enumerate(q.iterrows()):
        y = 5-i-(s-1)*.35; left = 0; L.append((y, f"Stage {s}, "+("baseline" if b == "00000" else "all policies")))
        for k, l, c in K:
            v = 100*r[k]/r.makespan; x.barh(y, v, .72, left=left, fc=c, ec="#333333", lw=1.1, label=l if i == 0 else None)
            if v > 5: x.text(left+v/2, y, f"{v:.0f}", ha="center", va="center", fontsize=8.5, color="white" if c == "#22384F" else "black")
            left += v
    x.set_yticks([y for y, _ in L], [l for _, l in L]); x.set_xlim(0, 100); x.set_xlabel("Share of machine time until batch completion (%)"); minor(x, y=False); x.tick_params(axis="y", right=False, left=False); fig.legend(*x.get_legend_handles_labels(), loc="upper center", ncol=6, columnspacing=.9, handlelength=1.2); fig.subplots_adjust(left=.175, right=.98, top=.9, bottom=.15); s8.q = q; src("S8", data=q.reset_index()); return save(fig, "Supplementary_Figure_S8")
def run():
    for f in (fig3, fig4, fig5, fig6, fig7, fig8, fig9, fig10, s1, s2, s3, s4, s5, s6, s7, s8): f(); plt.close("all")
# Order of the supplementary figures in the article
ORDER = {"S1": 1, "S2": 2, "S4": 3, "S3": 4, "S8": 5, "S7": 6, "S5": 7, "S6": 8}
if __name__ == "__main__":
    import schem
    run(); schem.fig01(); schem.fig02(); out = os.environ.get("FIG_OUT", "figures")
    t = {k: open(f"{out}/Supplementary_Figure_{k}.jpg", "rb").read() for k in ORDER}
    for k, n in ORDER.items(): open(f"{out}/Supplementary_Figure_S{n}.jpg", "wb").write(t[k])
    with pd.ExcelWriter(f"{out}/Figure_Source_Data.xlsx") as w:
        for k, v in SRC.items():
            l = f"S{ORDER[k]}" if str(k) in ORDER else k
            for n, d in v.items(): d.to_excel(w, sheet_name=(f"Fig {l} {n}" if n != "data" else f"Fig {l}")[:31], index=False)
    print("Figures and source data saved in", out)
