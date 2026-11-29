"""Fig. asic_area (Section VII-A): speedup against TCU area, (a) across threads per warp, (b) across issue widths.

One column-width figure that merges the two earlier one-panel figures with the same values:
  (a) = asic_nt_area_speedup.pdf (asic_figs.py, part 1): BF16 SGEMM speedup over scalar FP32 against the TCU area of the
        whole-core ASAP7 sweep (16 warps, IW 1); areas from asic_runs.csv (E1-NT4..NT32 tcu_um2), speedups = the BF16 rows
        of Fig. eval_nt_iw_heatmaps (a).
  (b) = iw_area_speedup_short.pdf (asic_iw.py): WGMMA speedup over IW 1 against the standalone-TCU area at NT 16 (IW 8
        projected from IW <= 4); speedups = the NT-16 column of Fig. eval_nt_iw_heatmaps (b).
Values are copied verbatim from those two scripts. The script asserts them against asic_runs.csv and, when reachable,
against the heatmap data (05_HPCA_revision/00_doc/01_revision/figures/eval_nt_iw_heatmaps.csv).
Drawn at the printed size (\\columnwidth = 252 pt) and included at width=\\columnwidth, so font sizes are as printed.

Run from the paper repo root:
    python3 hpca2027-latex-template/fig/src/asic_area_speedup.py
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

SRC = Path(__file__).parent
OUT = SRC.parent / "asic_area_speedup.pdf"
HEATMAP_CSV = Path("/home/yanggon/00_sparse/01_ISPASS/05_HPCA_revision/00_doc/01_revision/figures/eval_nt_iw_heatmaps.csv")

KS = (128, 256, 512, 1024)
# ---- (a) threads per warp (asic_figs.py) ----
NT = [4, 8, 16, 32]
BF16_SPEEDUP = {  # Fig. eval_nt_iw_heatmaps (a), BF16 rows
    128: [7.72, 7.29, 11.29, 6.96],
    256: [7.61, 7.17, 12.15, 8.53],
    512: [7.58, 7.30, 12.57, 9.56],
    1024: [7.68, 7.47, 13.93, 11.01],
}
TCU_UM2_NT = [6852, 13384, 45972, 91747]  # asic_runs.csv E1-NT4..NT32 tcu_um2
# ---- (b) issue width (asic_iw.py) ----
IW = [1, 2, 4, 8]
TCU_K_IW = [58.6, 115.6, 230.6, 460.6]  # k um^2; IW=8 projected
IW_SPEEDUP = {  # Fig. eval_nt_iw_heatmaps (b), NT=16
    128: [1.00, 1.37, 1.67, 1.70],
    256: [1.00, 1.39, 1.68, 1.77],
    512: [1.00, 1.41, 1.71, 1.79],
    1024: [1.00, 1.41, 1.69, 1.81],
}

# ---- checks -------------------------------------------------------------------------------------------------------
with open(SRC / "asic_runs.csv") as f:
    runs = {r["run"]: r for r in csv.DictReader(f)}
assert [int(runs[f"E1-NT{n}"]["tcu_um2"]) for n in NT] == TCU_UM2_NT
tcu_k = [v / 1e3 for v in TCU_UM2_NT]
# printed in VII-A1: x1.95 / x3.43 / x2.00, 91.7 k um^2; VII-A2: 58.6 / 115.6 / 230.6, 455-462 at IW 8
assert [f"{b / a:.2f}" for a, b in zip(TCU_UM2_NT, TCU_UM2_NT[1:])] == ["1.95", "3.43", "2.00"]
assert f"{tcu_k[-1]:.1f}" == "91.7" and 455 <= TCU_K_IW[-1] <= 462
if HEATMAP_CSV.exists():
    with HEATMAP_CSV.open() as f:
        hm = {(r["panel"], r["group"], int(r["K"]), int(r["NT"])): float(r["value"]) for r in csv.DictReader(f)}
    for k in KS:
        assert [hm[("a", "BF16", k, n)] for n in NT] == BF16_SPEEDUP[k], k
        assert [hm[("b", f"IW={i}", k, 16)] for i in IW[1:]] == IW_SPEEDUP[k][1:], k
    print(f"cross-checked {len(KS) * 7} speedups against {HEATMAP_CSV}")
else:
    print(f"heatmap CSV not reachable ({HEATMAP_CSV}); speedups used unchecked")

# ---- figure -------------------------------------------------------------------------------------------------------
STYLE = {128: ("#1f77b4", "o"), 256: ("#ff7f0e", "s"), 512: ("#2ca02c", "^"), 1024: ("#d62728", "D")}
FS = 8.0      # axis labels, legend, panel titles (caption size)
FS_T = 7.5    # tick labels and point labels
W, H = 252.0, 132.0
rc = {"font.family": "Liberation Sans", "font.size": FS_T, "pdf.fonttype": 42, "ps.fonttype": 42,
      "axes.linewidth": 0.8, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
      "xtick.major.size": 2.0, "ytick.major.size": 2.0}


def panel(ax, xs, series, labels, place, xlim, ylim, yticks, yfmt):
    """place[i] = (where, dx, dy): label above the highest or below the lowest point of column i, offset in points."""
    for k in KS:
        c, m = STYLE[k]
        ax.plot(xs, series[k], "--", marker=m, color=c, lw=1.1, ms=3.2)
    for i, (lab, x) in enumerate(zip(labels, xs)):
        where, dx, dy, ha = place[i]
        col = [series[k][i] for k in KS]
        y = max(col) if where == "above" else min(col)
        ax.annotate(lab, (x, y), textcoords="offset points", xytext=(dx, dy), ha=ha, va="center", fontsize=FS_T)
    ax.set_xscale("log", base=2)
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{x:.1f}" for x in xs])
    ax.minorticks_off()
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_yticks(yticks)
    ax.set_yticklabels([yfmt.format(t) for t in yticks])
    ax.tick_params(pad=1.5, labelsize=FS_T)
    ax.grid(alpha=0.3, lw=0.5)
    ax.set_xlabel("TCU area (kµm$^2$)", fontsize=FS, labelpad=1)


with plt.rc_context(rc):
    fig = plt.figure(figsize=(W / 72, H / 72), facecolor="white")
    # axes boxes in points: left, bottom, width, height (y up)
    top_pt, bot_pt = 20.0, 34.0
    ax_a = fig.add_axes([25 / W, bot_pt / H, 98 / W, (H - top_pt - bot_pt) / H])
    ax_b = fig.add_axes([152 / W, bot_pt / H, 97 / W, (H - top_pt - bot_pt) / H])
    panel(ax_a, tcu_k, BF16_SPEEDUP, [f"NT={n}" for n in NT],
          [("above", -6, 7, "left"), ("below", 0, -7.5, "center"), ("above", 0, 7, "center"), ("below", 6, -7.5, "right")],
          (5.0, 125), (4.5, 17), [6, 9, 12, 15], "{:.0f}")
    panel(ax_b, TCU_K_IW, IW_SPEEDUP, [f"IW={n}" for n in IW],
          [("below", 5, 1, "left"), ("above", -3, 5, "right"), ("above", -3, 5, "right"), ("above", -3, 5, "right")],
          (46, 590), (0.9, 2.05), [1.0, 1.2, 1.4, 1.6, 1.8], "{:.1f}")
    ax_a.set_ylabel("Speedup", fontsize=FS, labelpad=2)
    ax_b.set_ylabel("Speedup", fontsize=FS, labelpad=2)
    fig.text((25 + 49) / W, 5.5 / H, "(a) Threads per warp", ha="center", va="center", fontsize=FS)
    fig.text((152 + 48.5) / W, 5.5 / H, "(b) Issue width", ha="center", va="center", fontsize=FS)
    handles = [Line2D([], [], ls="--", marker=STYLE[k][1], color=STYLE[k][0], lw=1.1, ms=3.2) for k in KS]
    fig.legend(handles, [f"$K$={k}" for k in KS], loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=4,
               fontsize=FS, frameon=False, handlelength=2.0, handletextpad=0.4, columnspacing=1.2, borderpad=0.2)
    fig.savefig(OUT, facecolor="white", metadata={"CreationDate": None})
    plt.close(fig)
print(OUT)
