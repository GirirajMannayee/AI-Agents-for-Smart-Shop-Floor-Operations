"""Figures 1, 2 and the graphical abstract (drawn from the model description)."""
from fig_common import *
B = dict(fontweight="bold"); NV = "#22384F"
AG = [("Dispatch", "#1F4E8C", "#E3ECF7", "HD", "assigns job\nto one of two\nmachines"),
      ("Machine state", "#4B6A88", "#E6ECF1", "always on", "updates health,\ndraws failures"),
      ("Maintenance", "#B8501B", "#FBE7DC", "PM", "services when\n$H_m$ < 0.74"),
      ("Quality", "#6A4C93", "#EDE7F4", "QI", "inspects and\nreworks final\nproduct"),
      ("Energy", "#1B7F79", "#DDF1EF", "EM", "standby after\n6 min idle"),
      ("Material", "#8A6D1D", "#F7F0DA", "MC", "selects the\nshorter route")]
def mill(ax, x, y, s=1.0, c="#4B6A88"):
    R = Rectangle
    for a in (R((x, y), 13*s, 9*s, fc="#D9E2EC", ec=c, lw=1.4, zorder=4), R((x+1.6*s, y+2.6*s), 6.4*s, 5*s, fc="white", ec=c, lw=1.2, zorder=5),
              R((x+4*s, y+5*s), 1.7*s, 2.6*s, fc=c, ec=c, lw=.5, zorder=6), R((x+2.6*s, y+2.7*s), 4.4*s, 1.0*s, fc="#D1561F", ec="none", zorder=6),
              R((x+9.4*s, y+4.6*s), 2.4*s, 3*s, fc="#A9C1E0", ec=c, lw=1, zorder=5), R((x+.6*s, y-1.1*s), 2.4*s, 1.1*s, fc=c, ec="none", zorder=4),
              R((x+10*s, y-1.1*s), 2.4*s, 1.1*s, fc=c, ec="none", zorder=4)): ax.add_patch(a)
def agv(ax, x, y, c="#8A6D1D"):
    ax.add_patch(Rectangle((x, y+1.6), 10, 3.4, fc="#F7F0DA", ec=c, lw=1.5, zorder=5)); ax.add_patch(Rectangle((x+2.6, y+5), 4.8, 3.2, fc="#D1561F", ec=c, lw=1, zorder=5))
    for d in (2.3, 7.7): ax.add_patch(Circle((x+d, y+1.4), 1.3, fc=c, ec=c, zorder=6))
def fig01():
    fig, ax = canvas(180, 128)
    for t, y, h, fc in [("Evaluation", 105, 20, "#F3F6FA"), ("Functional\nagents", 63, 34, "#FBFBFB"), ("Shared\noperational\nstate", 34, 20, "#F3F6FA"), ("Workcell\n(hypothetical)", 4, 21, "#F7F4EF")]:
        box(ax, 2, y, 176, h, fc=fc, ec="#9AA5B1", lw=1.4, r=2.5, z=0); box(ax, 2, y, 25, h, fc=NV, ec=NV, r=2.5, z=1)
        ax.text(14.5, y+h/2, t, color="white", ha="center", va="center", fontsize=8.5, linespacing=1.15, **B)
    for i, k in enumerate(["Throughput,\nmakespan", "Tardiness", "Escaped\ndefects", "Failures", "Downtime", "Energy use"]):
        x = 30.5+i*24.6; box(ax, x, 108.5, 22, 13, ec=NV, lw=1.4); ax.text(x+11, 115, k, ha="center", va="center", fontsize=8.5)
    for i, (n, c, tint, sw, act) in enumerate(AG):
        x = 30.5+i*24.6; box(ax, x, 65.5, 22, 29, fc=tint, ec=c, lw=2)
        ax.text(x+11, 90.3, n, ha="center", va="center", color=c, fontsize=8.5, **B); ax.plot([x+2.5, x+19.5], [87.2]*2, color=c, lw=1.2)
        ax.text(x+11, 80, act, ha="center", va="center", fontsize=8, linespacing=1.2)
        on = sw != "always on"
        box(ax, x+3, 67.4, 16, 5.6, fc=c if on else "white", ec=c, lw=1.2, r=2.6, z=4); ax.text(x+11, 70.1, sw+" on/off" if on else sw, ha="center", va="center", fontsize=8, color="white" if on else c, zorder=5, **B)
        arrow(ax, (x+11, 55), (x+11, 64.8), c=c, style="<|-|>")
    for i, k in enumerate(["Job release,\nfamily, due date", "Machine\navailability $a_m$", "Machine\nhealth $H_m$", "Transport and\nqueue events", "Power state\nand duration"]):
        x = 30.5+i*29.6; box(ax, x, 37.5, 26.6, 13, ec=NV, lw=1.4); ax.text(x+13.3, 44, k, ha="center", va="center", fontsize=8.5)
    for s in range(3):
        x = 32+s*51; box(ax, x-1.5, 6, 38, 17, ec="#9AA5B1", lw=1.3)
        for k in range(2): mill(ax, x+2+k*17.5, 12.5, .95); ax.text(x+8.2+k*17.5, 8.7, f"M{2*s+k+1}", ha="center", va="center", fontsize=8.5, **B)
        if s < 2: arrow(ax, (x+37, 14.5), (x+49, 14.5), c="#8A6D1D", lw=2.2); ax.text(x+43, 18.3, "AGV", ha="center", fontsize=8.2, color="#8A6D1D", **B)
    for x in (57, 149): arrow(ax, (x, 97.5), (x, 104.6), c=NV)
    ax.text(103, 101, "indicators computed from logged events", ha="center", va="center", fontsize=8.2, color=GR)
    for x in (56, 150): arrow(ax, (x-3, 25.5), (x-3, 33.6), c=NV); arrow(ax, (x+3, 33.6), (x+3, 25.5), c=NV)
    ax.text(103, 29.5, "events and states up, decisions down", ha="center", va="center", fontsize=8.2, color=GR)
    return save(fig, "Figure_1")
def dia(ax, x, y, w, h, t, fc, ec):
    ax.add_patch(Polygon([(x, y+h/2), (x+w/2, y), (x, y-h/2), (x-w/2, y)], fc=fc, ec=ec, lw=1.7, zorder=3)); ax.text(x, y, t, ha="center", va="center", fontsize=8.3, zorder=5, linespacing=1.15)
def fig02():
    fig, ax = canvas(180, 140)
    ax.text(3, 135.5, "(A)", fontsize=11, **B); ax.text(12, 135.5, "Material flow of one job", fontsize=9.5, **B)
    box(ax, 3, 103, 24, 20, fc="#F3F6FA", ec=NV); ax.text(15, 113, "Release\nevery 3 min\n(100 jobs)", ha="center", va="center", fontsize=8.5)
    P = ["7.5 ± 1.1 min\n10 kW", "8.0 ± 1.2 min\n9 kW", "7.0 ± 1.0 min\n8 kW"]
    for s in range(3):
        x = 35+s*50; box(ax, x, 97, 30, 34, ec="#4B6A88"); ax.text(x+15, 127.6, f"Stage {s+1}", ha="center", va="center", fontsize=9, **B)
        for k in range(2): mill(ax, x+2.2+k*14, 114, .86); ax.text(x+7.8+k*14, 109.8, f"M{2*s+k+1}", ha="center", va="center", fontsize=8.3)
        ax.text(x+15, 102.4, P[s], ha="center", va="center", fontsize=8.3)
        if s < 2: agv(ax, x+34.8, 115); arrow(ax, (x+30.6, 113), (x+49.4, 113), c="#8A6D1D"); ax.text(x+40, 108.8, "A: 4–6 min", ha="center", fontsize=8); ax.text(x+40, 104.6, "B: 2.5–5.5", ha="center", fontsize=8)
    arrow(ax, (27.4, 113), (34.4, 113)); arrow(ax, (165.4, 113), (171.5, 113)); ax.text(172.2, 113, "Out", va="center", fontsize=8.5, **B)
    ax.plot([3, 177], [92, 92], c="#C5CDD6", lw=1.2)
    ax.text(3, 86, "(B)", fontsize=11, **B); ax.text(12, 86, "Event sequence of one operation", fontsize=9.5, **B)
    def st(x, y, w, t, c=NV, fc="white", h=13): box(ax, x, y, w, h, fc=fc, ec=c); ax.text(x+w/2, y+h/2, t, ha="center", va="center", fontsize=8.3, linespacing=1.2)
    y1 = 63
    st(3, y1, 27, "Job arrives\nat stage $s$"); arrow(ax, (30.6, y1+6.5), (36.4, y1+6.5))
    st(37, y1, 34, "Select machine $m^*$\nHD: health penalty", "#1F4E8C", "#E3ECF7"); arrow(ax, (71.6, y1+6.5), (77.4, y1+6.5))
    st(78, y1, 34, "Idle or standby gap\nEM: 0.25 kW, wake-up", "#1B7F79", "#DDF1EF"); arrow(ax, (112.6, y1+6.5), (120.4, y1+6.5))
    dia(ax, 136, y1+6.5, 31, 19, "PM on and\n$H_m$ < 0.74?", "#FBE7DC", "#B8501B"); arrow(ax, (151.8, y1+6.5), (156.4, y1+6.5)); ax.text(153.8, y1+8.6, "yes", ha="center", fontsize=8)
    st(157, y1, 21, "Service\n10 min,\n+0.22", "#B8501B", "#FBE7DC")
    y2 = 33
    arrow(ax, (136, y1-3.2), (136, y2+16.4)); ax.text(138, y1-8.6, "no", fontsize=8)
    ax.plot([167.5, 167.5, 139], [y1-.6, 52.4, 52.4], c="#222222", lw=1.8); arrow(ax, (142, 52.4), (136.4, 52.4))
    dia(ax, 136, y2+6.5, 31, 19, "Failure with\n$p_f(H_m)$?", "#E6ECF1", "#4B6A88"); arrow(ax, (151.8, y2+6.5), (156.4, y2+6.5)); ax.text(153.8, y2+8.6, "yes", ha="center", fontsize=8)
    st(157, y2, 21, "Repair\n22–38 min,\n+0.06", "#4B6A88", "#E6ECF1")
    arrow(ax, (120.2, y2+6.5), (112.6, y2+6.5)); ax.text(116.4, y2+8.6, "no", ha="center", fontsize=8)
    ax.plot([167.5, 167.5, 95], [y2-.6, 25.6, 25.6], c="#222222", lw=1.8); arrow(ax, (95, 25.6), (95, y2-.4))
    st(78, y2, 34, "Set-up, processing,\nwear of $H_m$", "#4B6A88", "#E6ECF1"); arrow(ax, (77.4, y2+6.5), (71.6, y2+6.5))
    st(37, y2, 34, "Defect drawn\nwith $p_d(H_m)$", "#6A4C93", "#EDE7F4")
    arrow(ax, (54, y2-.6), (54, 20)); 
    st(3, 6.5, 74, "Stages 1 and 2: transport to next stage\nMC: shorter of routes A and B", "#8A6D1D", "#F7F0DA"); st(85, 6.5, 93, "Stage 3: QI adds 0.5 min inspection, 92% detection,\n4 min rework with 95% success", "#6A4C93", "#EDE7F4")
    ax.plot([54, 130], [22.4, 22.4], c="#222222", lw=1.8); arrow(ax, (130, 22.4), (130, 20))
    return save(fig, "Figure_2")
def graphical(P):
    fig, ax = canvas(180, 92)
    box(ax, 1.5, 78, 177, 12.5, fc=NV, ec=NV); ax.text(90, 84.2, "Which shop-floor agent policy changes which outcome?", color="white", ha="center", va="center", fontsize=13, **B)
    box(ax, 1.5, 10, 47, 65, fc="#F7F4EF", ec="#C9BBA8"); ax.text(25, 70.5, "Simulated three-stage line", ha="center", va="center", fontsize=9.5, **B)
    for s in range(3):
        ax.text(5, 58.2-s*15.5, f"S{s+1}", fontsize=9, va="center", **B)
        for k in range(2): mill(ax, 11+k*18, 53.6-s*15.5, 1.0)
        if s < 2: arrow(ax, (26.7, 51-s*15.5), (26.7, 48-s*15.5), c="#8A6D1D")
    ax.text(25, 15, "100 jobs per batch, 480 min shift", ha="center", va="center", fontsize=8.5)
    box(ax, 55.5, 10, 45, 65, ec="#9AA5B1"); ax.text(78, 70.5, "Five on/off policies", ha="center", va="center", fontsize=9.5, **B)
    nm = {"HD": "Health-aware dispatch", "PM": "Preventive maintenance", "QI": "Quality inspection", "EM": "Energy standby", "MC": "Route selection"}
    for i, a in enumerate([a for a in AG if a[3] in nm]): box(ax, 58.5, 58.5-i*8.6, 39, 6.8, fc=a[1], ec=a[1], r=1.5); ax.text(78, 61.9-i*8.6, nm[a[3]], ha="center", va="center", color="white", fontsize=8.5, **B)
    ax.text(78, 15.8, "2$^5$ = 32 configurations\n× 72 runs = 2,304 runs", ha="center", va="center", fontsize=8.8)
    box(ax, 107.5, 10, 71, 65, fc="#F3F6FA", ec="#9AA5B1"); ax.text(143, 70.5, "Selected main effects", ha="center", va="center", fontsize=9.5, **B)
    for i, (n, note, v, c) in enumerate(P):
        y = 62-i*10.6; ax.text(110.5, y+1.6, n, fontsize=9, va="center", **B); ax.text(110.5, y-2.6, note, fontsize=8.2, va="center", color=GR); ax.text(176, y-.3, v, fontsize=12.5, va="center", ha="right", color=c, **B)
        if i < len(P)-1: ax.plot([110.5, 176], [y-5.7]*2, c="#C5CDD6", lw=1.2)
    arrow(ax, (49.3, 42), (54.7, 42), lw=2.6, c=NV); arrow(ax, (101.3, 42), (106.7, 42), lw=2.6, c=NV)
    ax.text(90, 5, "Synthetic data from a verified simulation model, prepared for calibration with plant data.", ha="center", va="center", fontsize=8.8, color="#444444")
    return save(fig, "Graphical_Abstract", dpi=300)
if __name__ == "__main__": fig01(); fig02()
