"""Fig. roofline: 512^3 GEMM on one FourShadow core, with Virgo and CoopWarp from their published 512^3 runs.

FourShadow (points 1-5): one core of Table II (NT 32, NW 64, IW 4, 4 DXA workers, 64 KB shared memory), default
memory, 64 B/cycle DRAM roof. FLOP = 2*512^3, also for sparse execution; AI = FLOP / measured DRAM bytes.
Values from EVAL_DEFAULT_DATA.md (roofline-points table, eval_default.json, perf/wgmma ba616b739).

Prior Vortex matrix units (points 6-7), both with 256 FP16 MACs = 512 FLOP/cycle peak, FP16 inputs:
  Virgo (ASPLOS'25, arXiv 2408.12073v2): one cluster, 16x16 FP16 systolic array; Table 3 MAC utilization 77.9 %
    at 512^3 -> 0.779 * 512 = 398.8 FLOP/cycle (RTL simulation). DRAM traffic is not reported, so AI assumes each
    FP16 matrix (A, B, D) crosses DRAM once: 2*512^3 / (3 * 512^2 * 2 B) = 170.7 FLOP/B (an upper bound).
  CoopWarp (HPCA'25): one core, NT 32, 8 warps, IW 4, 4 dot units (32 lanes x 4 x FP16x2 = 256 MACs/cycle, SimX
    tensor_core.cpp). Artifact github.com/BakrN/vortex branch experiments, experiments.zip fig15-16/k512/out.log:
    cycles = 660,620 -> 406.3 FLOP/cycle. A and B are preloaded into an 8 MB shared memory (main.cpp
    VX_MEM_TYPE_LOCAL), so only the FP32 D crosses DRAM: 2*512^3 / (512^2 * 4 B) = 256 FLOP/B.
Hollow markers: AI not measured.

Run from the paper repo root:
    python3 hpca2027-latex-template/fig/src/roofline_512.py
"""
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

OUT = Path(__file__).parents[1] / "roofline_512.pdf"

DRAM_BPC = 64.0
TENSOR_PEAK = 2048.0
SIMT_PEAK = 256.0
PRIOR_PEAK = 512.0
FLOP = 2 * 512 ** 3

# (label, AI FLOP/B, FLOP/cycle, marker, face color, edge color); white face = AI not measured
POINTS = [
    ("SIMT", 7.35, 147.4, "s", "#303030", "black"),
    ("WMMA", 9.79, 323.3, "o", "#c0c0c0", "black"),
    ("Sparse WMMA", 365.5 / 31.9, 365.5, "D", "#9cc3e6", "#2a6db0"),
    ("WGMMA Sync", 28.25, 388.4, "^", "#bcd6ee", "#2a6db0"),
    ("WGMMA Async", 28.41, 942.0, "^", "#2a6db0", "#2a6db0"),
    ("Virgo", FLOP / (3 * 512 ** 2 * 2), 0.779 * PRIOR_PEAK, "p", "white", "#c07000"),
    ("CoopWarp", FLOP / (512 ** 2 * 4), FLOP / 660620, "h", "white", "#7a3fa0"),
]
assert abs(POINTS[5][2] - 398.8) < 0.1 and abs(POINTS[6][2] - 406.3) < 0.1

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 7.5, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(3.5, 1.85))
X0, X1, Y0, Y1 = 2, 512, 32, 4096
ax.set_xscale("log", base=2)
ax.set_yscale("log", base=2)
ax.set_xlim(X0, X1)
ax.set_ylim(Y0, Y1)

ridge = TENSOR_PEAK / DRAM_BPC
ax.plot([X0, ridge], [DRAM_BPC * X0, TENSOR_PEAK], color="black", lw=1.4)
ax.plot([ridge, X1], [TENSOR_PEAK] * 2, color="#2a6db0", lw=1.4)
ax.text(40, TENSOR_PEAK * 1.12, "Tensor Peak 2,048 FLOP/Cycle", color="#2a6db0", fontsize=7)
ax.plot([SIMT_PEAK / DRAM_BPC, X1], [SIMT_PEAK] * 2, color="#505050", lw=1.4)
ax.text(40, SIMT_PEAK * 1.10, "SIMT Peak 256", color="#505050", fontsize=7)
ax.plot([PRIOR_PEAK / DRAM_BPC, X1], [PRIOR_PEAK] * 2, color="#909090", lw=0.9, ls="--")
ax.text(40, PRIOR_PEAK * 1.10, "Virgo / CoopWarp Peak 512", color="#707070", fontsize=6.5)
ax.text(9.0, 640, "DRAM 64 B/Cycle", rotation=33, fontsize=7)

simt_x = POINTS[0][1]
ax.annotate("", xy=(simt_x, 165), xytext=(simt_x, TENSOR_PEAK * 0.88),
            arrowprops=dict(arrowstyle="<|-|>", color="#e03030", lw=1.1, mutation_scale=7))
ax.text(simt_x * 0.93, 620, "SIMT Gap", color="#e03030", ha="right", fontsize=7.5)

offs = {1: (-9, -2), 2: (-6, 5), 3: (5, -2), 4: (-9, 2), 5: (6, -2), 6: (-8, 5), 7: (5, 5)}
for i, (lab, x, y, m, fc, ec) in enumerate(POINTS, 1):
    ax.scatter([x], [y], marker=m, s=34 if m in "ph" else 26, facecolor=fc, edgecolor=ec,
               linewidth=0.9, zorder=5, label=f"{i} {lab} ({int(y)})")
    dx, dy = offs[i]
    ax.annotate(str(i), (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=7.5,
                fontweight="bold", ha="center", va="center")

ticks = [2 ** k for k in range(1, 10)]
ax.xaxis.set_major_locator(FixedLocator(ticks))
ax.yaxis.set_major_locator(FixedLocator([2 ** k for k in range(5, 13)]))
for a in (ax.xaxis, ax.yaxis):
    a.set_minor_locator(NullLocator())
    a.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):,}"))
ax.grid(True, color="#e0e0e0", lw=0.5)
ax.set_axisbelow(True)
ax.tick_params(labelsize=7, length=2)
ax.set_xlabel("Arithmetic Intensity (FLOP/DRAM Byte)", fontsize=7.5)
ax.set_ylabel("Throughput (FLOP/Cycle)", fontsize=7.5)
ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.0), ncol=2, fontsize=5.6, handletextpad=0.1, columnspacing=0.4, borderpad=0.3,
          labelspacing=0.25, framealpha=1, edgecolor="#808080", markerscale=0.9)

fig.tight_layout(pad=0.2)
fig.savefig(OUT)
if os.environ.get("PNG"):
    fig.savefig(os.environ["PNG"], dpi=220)
print("wrote", OUT)
