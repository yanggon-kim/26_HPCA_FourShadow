"""Fig. akili_e2e_speedup: end-to-end speedup over WMMA on akili-bench workloads, one FourShadow core (SimX).

One core (NT 32, NW 64, IW 4), FEDP 1K, 2:4 sparsity, DXA, TFU, 228 KB LMEM in 32 banks, VM off.
Optimized kernels in every mode: tile-blocked WMMA (sparse: metadata prefetched into the L1), CUTLASS-style
ping-pong WGMMA with a DXA producer warp (N tile chosen from the GEMM's N). Six workloads; the geometric means over
them are printed in Section VII-C and asserted below.
Llama-3.2-1B: one transformer layer, prefill = one 64-token prompt, decode = 2 steps at batch 32.
GCN: half-size graph (84,672 nodes); its sparse-WMMA speedup comes from a separately micro-optimized run.

Device cycles are hard-coded from the run logs (AKILI_PERF / E2E_*_LAYERS lines) in logs_nv/ on orcas1.

Run from the paper repo root:
    python3 hpca2027-latex-template/fig/src/akili_e2e_speedup.py
"""
import math
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

OUT = Path(__file__).parents[1] / "akili_e2e_speedup.pdf"

MODES = ("WMMA", "Sparse WMMA", "WGMMA", "Sparse WGMMA")
# workload -> device cycles per mode (None = not run); log tags in the comment
CYCLES = {
    "CNN": (3245224, 3470961, 1093935, 778400),                      # cnn_{wo,wso,g,gs}
    "NeRF": (76335210, 74039520, 50126781, 48547925),                # nerf_{wo,wso,g,gs}
    "MoE": (90976994, 87231010, 24238568, 19236314),                 # moe_{wo,wso,g,gs}
    "Llama\nprefill": (28146960, 26397265, 11271326, 5311951),       # lf64_{wo2c,wso2,gnc,gsn} E2E_PREFILL_LAYERS
    "Llama\ndecode": (33792567, 33927271, 22456610, 16046449),       # lf64_{wo2c,wso2,gnc,gsn} E2E_DECODE_LAYERS
    "GCN": (178094201, None, 158898574, 157003259),                  # gcn_{wo,g,gs}
}
# second and third x-label lines: the workload parameters
PARAMS = {
    "CNN": ("128 ch, 3\u00d73", "64\u00d764"),
    "NeRF": ("512 rays", "64 samples"),
    "MoE": ("512 tokens", "top-2 of 8"),
    "Llama\nprefill": ("prefill", "64 tokens"),
    "Llama\ndecode": ("decode", "batch 32"),
    "GCN": ("84.7K nodes", "1.27M edges"),
}
OVERRIDE = {("GCN", "Sparse WMMA"): 1.01}  # micro-optimized sparse-WMMA GCN run (separate evaluation)

SPEEDUP = {}
for w, cyc in CYCLES.items():
    SPEEDUP[w] = [None if c is None else cyc[0] / c for c in cyc[1:]]
    for i, m in enumerate(MODES[1:]):
        if (w, m) in OVERRIDE:
            SPEEDUP[w][i] = OVERRIDE[(w, m)]

# numbers quoted in the text
PRE, DEC = "Llama\nprefill", "Llama\ndecode"
assert round(SPEEDUP[PRE][2], 2) == 5.30 and round(SPEEDUP[DEC][2], 2) == 2.11
assert len(SPEEDUP) == 6 and all(v is not None for w in SPEEDUP for v in SPEEDUP[w])
GEOMEAN = [math.prod(SPEEDUP[w][i] for w in SPEEDUP) ** (1 / len(SPEEDUP)) for i in range(3)]
print("geomean over six workloads (sparse WMMA, WGMMA, sparse WGMMA):", "  ".join(f"{g:.3f}" for g in GEOMEAN))
assert [round(g, 2) for g in GEOMEAN] == [1.01, 2.04, 2.71]   # Section VII-C, abstract, Introduction, Conclusion
for w, s in SPEEDUP.items():
    print(w.replace("\n", " ").ljust(16), "  ".join("  n/a" if v is None else f"{v:5.2f}" for v in s))

# house style: luminance ramp, four black spines, dotted horizontal grid, hatch marks the sparse modes
GRAY1, GRAY2, GRAY3 = "#E8E8E8", "#BFBFBF", "#808080"
# palette of Fig. 3 (fourshadow_uarch_v3): WMMA family on the subsystem blue, WGMMA on the FEDP array orange
STYLE = {"Sparse WMMA": ("#cfe2f2", "////"), "WGMMA": ("#fad6ab", None), "Sparse WGMMA": ("#fad6ab", "////")}
FS = 7.0
plt.rcParams.update({"font.size": FS, "pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "DejaVu Sans",
                     "axes.linewidth": 0.8, "hatch.linewidth": 0.5})

fig, ax = plt.subplots(figsize=(3.5, 1.85), facecolor="white")
for s in ax.spines.values():
    s.set_visible(True); s.set_color("black"); s.set_linewidth(0.8)
ax.yaxis.grid(True, ls=":", lw=0.5, color=GRAY3, zorder=0); ax.set_axisbelow(True)
ax.tick_params(length=2, pad=1.5, labelsize=FS)

BW = 0.26
names = list(SPEEDUP)
for gi, w in enumerate(names):
    for mi, m in enumerate(MODES[1:]):
        x = gi + (mi - 1) * BW
        v = SPEEDUP[w][mi]
        if v is None:
            ax.text(x, 0.12, "n/a", rotation=90, ha="center", va="bottom", fontsize=5.5, color=GRAY3)
            continue
        face, hatch = STYLE[m]
        ax.bar(x, v, BW, color=face, hatch=hatch, edgecolor="black", linewidth=0.5, zorder=2)
        ax.text(x, max(v, 1.0) + 0.12, f"{v:.2f}" if v < 10 else f"{v:.1f}", rotation=90, ha="center", va="bottom",
                fontsize=5.5, zorder=3)
ax.axhline(1.0, color="black", lw=0.7, ls=(0, (3, 1.5)), zorder=2.5)
LABEL = {"Llama\nprefill": "Llama-1B", "Llama\ndecode": "Llama-1B"}
ax.set_xticks(range(len(names))); ax.set_xticklabels([])
for gi, w in enumerate(names):
    name = LABEL.get(w, w)
    ax.annotate(name, xy=(gi, 0), xycoords=("data", "axes fraction"), xytext=(0, -3.5), textcoords="offset points",
                ha="center", va="top", fontsize=5.9, linespacing=0.95)
    ax.annotate("\n".join(PARAMS[w]), xy=(gi, 0), xycoords=("data", "axes fraction"),
                xytext=(0, -4.5 - 7.0 * (name.count("\n") + 1)), textcoords="offset points", ha="center", va="top",
                fontsize=5.2, color="#404040", linespacing=1.0)
ax.set_xlim(-0.55, len(names) - 0.45)
ax.set_ylim(0, 7.0); ax.set_yticks([0, 2, 4, 6])
ax.set_ylabel("Speedup over WMMA", fontsize=FS, labelpad=2)

handles = [Patch(facecolor=STYLE[m][0], hatch=STYLE[m][1], edgecolor="black", lw=0.5, label=m) for m in MODES[1:]]
handles.append(plt.Line2D([], [], color="black", lw=0.7, ls=(0, (3, 1.5)), label="WMMA (1.0)"))
ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, frameon=False, fontsize=6.3,
          handlelength=1.6, handletextpad=0.4, columnspacing=0.9, borderaxespad=0.2)

fig.subplots_adjust(left=0.1, right=0.995, top=0.88, bottom=0.215)
fig.savefig(OUT, facecolor="white", metadata={"CreationDate": None})
if os.environ.get("PNG"):
    fig.savefig(os.environ["PNG"], dpi=300, facecolor="white")
print("wrote", OUT)
