"""Shared style: Origin-like boxed frames, inward ticks, Frontiers sizes (85 / 180 mm)."""
import os
import numpy as np, pandas as pd, matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle, Ellipse, Circle
from matplotlib.ticker import AutoMinorLocator, MultipleLocator
from PIL import Image

MM = 1 / 25.4
W1, W2 = 85 * MM, 180 * MM
OUT = os.environ.get("FIG_OUT", "figures")
CC, CA = "#1F4E8C", "#D1561F"          # conventional / agent-enabled
CCl, CAl = "#A9C1E0", "#F2BE9E"
GR = "#555555"
SRC = {}                                # figure -> {sheet: DataFrame} source data

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans"],
    "mathtext.fontset": "custom", "mathtext.rm": "Liberation Sans",
    "mathtext.it": "Liberation Sans:italic", "mathtext.bf": "Liberation Sans:bold",
    "font.size": 9, "axes.labelsize": 9.5, "axes.titlesize": 9.5, "legend.fontsize": 8.5,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "axes.labelweight": "bold",
    "axes.linewidth": 1.6, "lines.linewidth": 2.0, "patch.linewidth": 1.4,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.major.size": 5, "ytick.major.size": 5, "xtick.minor.size": 2.8, "ytick.minor.size": 2.8,
    "xtick.major.width": 1.5, "ytick.major.width": 1.5, "xtick.minor.width": 1.1, "ytick.minor.width": 1.1,
    "axes.spines.top": True, "axes.spines.right": True, "legend.frameon": False,
    "hatch.linewidth": 0.9, "savefig.bbox": "standard", "axes.unicode_minus": True,
})

def minor(ax, x=True, y=True):
    if x: ax.xaxis.set_minor_locator(AutoMinorLocator(2))
    if y: ax.yaxis.set_minor_locator(AutoMinorLocator(2))

def letter(ax, s, dx=0.0, dy=1.03):
    ax.text(dx, dy, f"({s})", transform=ax.transAxes, fontsize=11, fontweight="bold", ha="left", va="bottom")

def canvas(w_mm, h_mm):
    fig = plt.figure(figsize=(w_mm * MM, h_mm * MM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w_mm); ax.set_ylim(0, h_mm); ax.axis("off")
    return fig, ax

def box(ax, x, y, w, h, fc="white", ec="#222222", lw=1.6, r=2, ls="-", z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls, zorder=z)
    ax.add_patch(p); return p

def arrow(ax, p, q, c="#222222", lw=1.8, style="-|>", ls="-", rad=0, z=3):
    if ls != "-":                       # dashed shaft, solid head
        p, q = np.asarray(p, float), np.asarray(q, float); u = (q-p)/np.hypot(*(q-p))
        ax.plot(*zip(p + (u*3 if style == "<|-|>" else 0), q-u*3), c=c, lw=lw, ls=ls, zorder=z)
        ax.annotate("", xy=q, xytext=q-u*3.2, zorder=z, arrowprops=dict(arrowstyle="-|>", color=c, lw=lw, shrinkA=0, shrinkB=0, mutation_scale=11))
        if style == "<|-|>": ax.annotate("", xy=p, xytext=p+u*3.2, zorder=z, arrowprops=dict(arrowstyle="-|>", color=c, lw=lw, shrinkA=0, shrinkB=0, mutation_scale=11))
        return
    ax.annotate("", xy=q, xytext=p, zorder=z, arrowprops=dict(arrowstyle=style, color=c, lw=lw, ls=ls,
                shrinkA=0, shrinkB=0, mutation_scale=11, connectionstyle=f"arc3,rad={rad}"))

def save(fig, name, dpi=600):
    os.makedirs(OUT, exist_ok=True)
    fig.canvas.draw()
    a = np.asarray(fig.canvas.buffer_rgba())
    small = [t.get_text() for t in fig.findobj(mpl.text.Text)
             if t.get_text().strip() and t.get_visible() and t.get_fontsize() < 8]
    if small: print(name, "TEXT < 8 pt:", small[:5])
    p = f"{OUT}/{name}.jpg"
    fig.savefig(p, dpi=dpi, format="jpg", pil_kwargs=dict(quality=95, subsampling=0))
    im = Image.open(p)
    print(name, im.size, im.mode, im.info.get("dpi"), f"{im.width/dpi*25.4:.1f} mm")
    return p
