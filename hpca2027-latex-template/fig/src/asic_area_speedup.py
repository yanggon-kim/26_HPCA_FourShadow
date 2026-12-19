"""Fig. asic_area (Section VII-A): speedup against TCU area, (a) across threads per warp, (b) across issue widths.

Areas: Synopsys DC X-2025.06-SP1, ASAP7 asap7sc7p5t_28 LVT, TT corner, 1 GHz, compile_ultra -retime, standalone TCU
(VX_tcu_unit_top, perf/wgmma 95f096c42 + DC-compat edits), 16 warps, IW 1, 16 KB local memory, total cell area;
fourshadow_asic_expt1.csv (fourshadow_asic_expt3_reports.zip, runs E1-NT4..NT32). All four meet 1 GHz.
  (a) x = TCU area at NT 4/8/16/32; y = BF16 rows of Fig. eval_nt_iw_heatmaps (a), WMMA over the SIMT kernel
      (teammate data eval_default.json fig6a, upstream perf/wgmma ba616b739, default memory).
  (b) x = the NT-32 TCU area times IW (one tensor block per issue slot: 1x, 2x, 4x, 8x); y = BF16 WGMMA cycles at
      IW 1 / cycles at IW, NT 32, M = N = 128: sgemm_tcu_wg_dxa with DXA_DOUBLE_BUFFER, WGMMA SS, NRC 32,
      NW = max(4, IW), SimX on vortex_wt_hpca_scaling 0b75f20d6 + TcuTbuf tag fix (2026-12-18 rerun,
      evaluation/fig6_dbuf_20261218/raw.csv, group b).
(a) speedups are the printed cells of fig/eval_nt_iw_heatmaps.pdf (commit b175567), asserted against the text of
that PDF when pdftotext is available; (b) speedups are asserted against raw.csv.
Drawn at the printed size (\\columnwidth = 252 pt) and included at width=\\columnwidth, so font sizes are as printed.

Run from the paper repo root:
    python3 hpca2027-latex-template/fig/src/asic_area_speedup.py
"""
import csv
import re
import shutil
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

SRC = Path(__file__).parent
OUT = SRC.parent / "asic_area_speedup.pdf"
HEATMAP_PDF = SRC.parent / "eval_nt_iw_heatmaps.pdf"
IW_RAW = SRC.parents[2] / "evaluation/fig6_dbuf_20261218/raw.csv"

KS = (128, 256, 512, 1024)
# ---- (a) threads per warp ----
NT = [4, 8, 16, 32]
BF16_SPEEDUP = {  # Fig. eval_nt_iw_heatmaps (a), BF16 rows, NT 4/8/16/32
    128: [3.08, 2.84, 4.68, 3.98],
    256: [3.28, 2.83, 4.97, 4.19],
    512: [3.40, 2.83, 5.57, 4.34],
    1024: [3.41, 2.91, 5.41, 3.80],
}
# ---- (b) issue width, NT 32 ----
IW = [1, 2, 4, 8]
IW_SPEEDUP = {  # NT 32, BF16 WGMMA cycles at IW 1 / cycles at IW, IW 1/2/4/8 (raw.csv group b)
    128: [1.00, 1.46, 1.17, 0.85],
    256: [1.00, 1.56, 1.54, 1.26],
    512: [1.00, 1.62, 1.89, 1.80],
    1024: [1.00, 1.65, 2.15, 2.16],
}

# ---- areas (Synopsys DC) -----------------------------------------------------------------------------------------
with open(SRC / "fourshadow_asic_expt1.csv") as f:
    dc = {r["run_id"]: r for r in csv.DictReader(f)}
assert all(dc[f"E1-NT{n}"]["timing_met"] == "1" for n in NT)
TCU_UM2_NT = [float(dc[f"E1-NT{n}"]["total_cell_area_um2"]) for n in NT]
tcu_k = [v / 1e3 for v in TCU_UM2_NT]
TCU_K_IW = [tcu_k[-1] * i for i in IW]
print("TCU area (k um^2) NT 4/8/16/32:", [f"{v:.2f}" for v in tcu_k],
      " growth:", [f"{b / a:.2f}" for a, b in zip(tcu_k, tcu_k[1:])])
print("IW 1/2/4/8 at NT 32 (k um^2):", [f"{v:.1f}" for v in TCU_K_IW])

# ---- check the speedups against the printed heatmap -----------------------------------------------------------------
if shutil.which("pdftotext") and HEATMAP_PDF.exists():
    txt = subprocess.run(["pdftotext", "-layout", str(HEATMAP_PDF), "-"], capture_output=True, text=True).stdout
    a_rows, b_rows = [], []   # rows in print order; panel (a) text sits left of column 40, panel (b) right of it
    for ln in txt.splitlines():
        for m in re.finditer(r"\b(128|256|512|1024)((?: +\d+\.\d\d){4})", ln):
            (a_rows if m.start() < 40 else b_rows).append([float(v) for v in m.group(2).split()])
    assert len(a_rows) == len(b_rows) == 12, (len(a_rows), len(b_rows))
    for i, k in enumerate(KS):
        assert a_rows[4 + i] == BF16_SPEEDUP[k], (k, a_rows[4 + i])
    print(f"cross-checked {len(KS) * 4} (a) speedups against {HEATMAP_PDF.name}")
else:
    print("pdftotext or heatmap PDF not available; (a) speedups used unchecked")
if IW_RAW.exists():
    cyc = {(int(r["iw"]), int(r["k"])): int(r["cycles"]) for r in csv.DictReader(IW_RAW.open())
           if r["group"] == "b" and r["nt"] == "32" and r["cycles"]}
    for k in KS:
        assert [round(cyc[1, k] / cyc[i, k], 2) for i in IW] == IW_SPEEDUP[k], k
    print(f"cross-checked {len(KS) * 3} (b) speedups against {IW_RAW.name}")
else:
    print("raw.csv not available; (b) speedups used unchecked")

# ---- figure -------------------------------------------------------------------------------------------------------
STYLE = {128: ("#1f77b4", "o"), 256: ("#ff7f0e", "s"), 512: ("#2ca02c", "^"), 1024: ("#d62728", "D")}
FS = 8.0      # axis labels, legend, panel titles (caption size)
FS_T = 7.5    # tick labels and point labels
W, H = 252.0, 132.0
rc = {"font.family": "Liberation Sans", "font.size": FS_T, "pdf.fonttype": 42, "ps.fonttype": 42,
      "axes.linewidth": 0.8, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
      "xtick.major.size": 2.0, "ytick.major.size": 2.0}


def panel(ax, xs, series, labels, place, xlim, xticks, ylim, yticks, yfmt):
    """place[i] = (where, dx, dy): label above the highest or below the lowest point of column i, offset in points."""
    for k in KS:
        c, m = STYLE[k]
        ax.plot(xs, series[k], "--", marker=m, color=c, lw=1.1, ms=3.2)
    for i, (lab, x) in enumerate(zip(labels, xs)):
        where, dx, dy, ha = place[i]
        col = [series[k][i] for k in KS]
        y = max(col) if where == "above" else min(col)
        ax.annotate(lab, (x, y), textcoords="offset points", xytext=(dx, dy), ha=ha, va="center", fontsize=FS_T)
    ax.set_xticks(xticks)   # linear area axis: distances between points are true area differences
    ax.set_xticklabels([f"{x:.0f}" for x in xticks])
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
          [("above", -6, 7, "left"), ("below", 6, -3, "left"), ("above", 0, 7, "center"), ("below", 6, -7.5, "right")],
          (0, 110), [0, 25, 50, 75, 100], (2.3, 6.2), [3, 4, 5, 6], "{:.0f}")
    panel(ax_b, TCU_K_IW, IW_SPEEDUP, [f"IW={n}" for n in IW],
          [("below", 5, 1, "left"), ("above", -3, 5, "right"), ("above", -3, 5, "right"), ("above", -3, 5, "right")],
          (0, 880), [0, 200, 400, 600, 800], (0.7, 2.45), [1.0, 1.5, 2.0], "{:.1f}")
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
