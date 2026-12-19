"""Fig. nrc_h100: FP16 WMMA/WGMMA normalized cycles vs. K on FourShadow (H100 rows of the CSV are not plotted).

Data: nrc_h100_scaling.csv (final_fourshadow_h100_fp16_normalized_plot_data.csv);
each platform is normalized to its WGMMA cycles at K=64 (NRC=8 on FourShadow).

Run from the repo root:
    python3 hpca2027-latex-template/fig/src/nrc_h100_scaling.py
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

SRC = Path(__file__).with_suffix(".csv")
OUT = Path(__file__).parents[1] / "nrc_h100_scaling.pdf"

series = {}
with open(SRC) as f:
    for r in csv.DictReader(f):
        key = (r["platform"], r["kernel"], int(r["NRC"]) if r["NRC"] else None)
        series.setdefault(key, []).append((int(r["K"]), float(r["normalized_cycles"])))
series = {k: [y for _, y in sorted(v)] for k, v in series.items()}

K = sorted({int(r["K"]) for r in csv.DictReader(open(SRC))})
FOURSHADOW_WGMMA = {n: series[("FourShadow", "WGMMA", n)] for n in (8, 16, 32)}
FOURSHADOW_WMMA = series[("FourShadow", "WMMA", 8)]

# palette of Fig. 3 (fourshadow_uarch_v3): line = outline colour, marker fill = the light box fill
NRC_COLOR = {8: "#808080", 16: "#2a5ea7", 32: "#b46504"}
NRC_FILL = {8: "#e7e7e7", 16: "#cfe2f2", 32: "#fad6ab"}

plt.rcParams.update({
    "font.size": 8,   # >= the 8 pt caption
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

fig, ax = plt.subplots(figsize=(3.4, 1.2))   # 1.85 -> 1.2 in (ISPASS page budget)
x = range(len(K))
lw, ms = 1.2, 3.2

for nrc, ys in FOURSHADOW_WGMMA.items():
    ax.plot(x, ys, "-o", color=NRC_COLOR[nrc], mfc=NRC_FILL[nrc], mew=0.9, lw=lw, ms=ms)
ax.plot(x, FOURSHADOW_WMMA, "--o", color=NRC_COLOR[8], mfc=NRC_FILL[8], mew=0.9, lw=lw, ms=ms)

ax.set_xticks(list(x))
ax.set_xticklabels([str(k) for k in K])
ax.set_xlim(-0.2, len(K) - 0.8)
ax.set_ylim(0.3, 6.3)
ax.set_yticks(range(1, 7))
ax.set_xlabel("K", fontsize=8.5, fontweight="bold", labelpad=1)
ax.set_ylabel("Normalized\nCycles", fontsize=8.5, fontweight="bold", labelpad=2, linespacing=0.95)
ax.tick_params(length=2, pad=1.5)
ax.grid(alpha=0.3, lw=0.5)

handles = [
    Line2D([], [], color="black", ls="--", lw=lw, label="WMMA"),
    Line2D([], [], color="black", ls="-", lw=lw, label="WGMMA"),
    Line2D([], [], ls="", label=" "),   # placeholder: keeps WMMA/WGMMA in column 1, NRC entries in column 2
    *(Line2D([], [], color=c, ls="-", marker="o", mfc=NRC_FILL[n], mew=0.9, lw=lw, ms=ms, label=f"NRC={n}")
      for n, c in NRC_COLOR.items()),
]
ax.legend(handles=handles, loc="upper left", ncol=2, fontsize=8,
          handlelength=1.8, handletextpad=0.4, columnspacing=0.9,
          labelspacing=0.25, borderpad=0.3, borderaxespad=0.3, framealpha=0.9)

fig.tight_layout(pad=0.15)
fig.savefig(OUT)
