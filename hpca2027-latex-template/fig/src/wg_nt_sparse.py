"""Fig. wg_nt_sparse: (a) WGMMA throughput per thread against threads per warp, (b) 2:4 sparse over dense WMMA.

Data: the committed figure of commit b175567 (yanggon, eval_default.json on upstream perf/wgmma ba616b739, default
memory), whose generating script is not in this repo; the earlier version of this script (761bd80) held older values.
  (a) back-to-back FP16 WGMMAs at (IW-4, NW-4), MACs per cycle per thread, one line per operand mode (SS solid,
      RS dashed) and NRC. Read back from the b175567 PDF's marker coordinates on its log2 axis (pt -> value,
      4 significant digits); the text's 1.59 -> 3.18 (SS, NRC 32) is asserted.
  (b) 128x128xK GEMM, WMMA, (IW-1, NW-4): dense cycles / 2:4 sparse cycles, the printed two-decimal cells.
Geometry is that of the b175567 PDF (252 x 120 pt). Colours: the palette of Fig. 3 (fourshadow_uarch_v3): WGMMA in
the FEDP array's orange, the heatmap from the core's grey below 1 through white to the subsystem blue above 1.

Run from the paper repo root:  python3 hpca2027-latex-template/fig/src/wg_nt_sparse.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import Rectangle
from matplotlib.ticker import FixedLocator, NullLocator

OUT = Path(__file__).resolve().parents[1] / "wg_nt_sparse.pdf"

NTS_A = (8, 16, 32)
PER_LANE = {  # (mode, NRC) -> MACs per cycle per thread at NT 8, 16, 32
    ("ss", 32): (1.590, 2.695, 3.180),
    ("rs", 16): (1.471, 2.667, 2.943),
    ("ss", 16): (1.320, 2.327, 2.639),
    ("rs", 8): (1.231, 2.286, 2.462),
    ("ss", 8): (0.9552, 1.829, 1.910),
}
assert (round(PER_LANE[("ss", 32)][0], 2), round(PER_LANE[("ss", 32)][2], 2)) == (1.59, 3.18)   # text, VII-A1

DTYPES, KS, NTS_B = ("tf32", "bf16", "fp8"), (128, 256, 512, 1024), (4, 8, 16, 32)
LAYOUT = {4: "Sym.", 8: "Asym.", 16: "Sym.", 32: "Asym."}
SPARSE = {  # (dtype, K): NT 4/8/16/32, dense cycles / sparse cycles
    ("tf32", 128): (0.83, 1.71, 0.93, 1.39), ("tf32", 256): (0.83, 1.81, 0.89, 1.44),
    ("tf32", 512): (0.84, 1.64, 0.98, 1.32), ("tf32", 1024): (0.85, 1.65, 0.98, 1.37),
    ("bf16", 128): (0.85, 1.52, 0.87, 1.34), ("bf16", 256): (0.85, 1.76, 0.93, 1.37),
    ("bf16", 512): (0.86, 1.86, 0.91, 1.45), ("bf16", 1024): (0.88, 1.63, 1.01, 1.35),
    ("fp8", 128): (0.86, 1.38, 0.90, 1.26), ("fp8", 256): (0.85, 1.56, 0.91, 1.40),
    ("fp8", 512): (0.86, 1.65, 0.99, 1.41), ("fp8", 1024): (0.87, 1.77, 0.96, 1.46),
}

# ---- palette of Fig. 3 ----
ORANGE, ORANGE_FILL, BLUE, GREY, BLACK = "#b46504", "#fad6ab", "#2a5ea7", "#808080", "#000000"

# ---- layout (points, y down), as the b175567 PDF ----
FONT, FS, FS_NUM = "Liberation Sans", 7.0, 6.5
W, H = 252.0, 120.0
AX_L, AX_R, AX_T, AX_B = 24.0, 100.0, 4.0, 95.0      # (a) axes box
YLIM = (2 ** ((76.378 - 95.0) / 36.189), 4.0)         # log2 axis: 1, 2, 4 at 76.38, 40.19, 4.00 pt
XLIM = (-4.957 / 33.05, 2 + 4.95 / 33.05)
LABEL_Y = {("ss", 32): 10.75, ("rs", 16): 18.35, ("ss", 16): 25.95, ("rs", 8): 33.55, ("ss", 8): 41.96}
CELL_X0, CELL_W, COL_GAP = 149.85, 18.8, 1.0
ROW_TOP, ROW_H, GROUP_GAP = 16.0, 7.5, 2.5
CB_X, CB_W, TICK_L = 229.55, 3.0, 1.5
VMIN, VMAX, TICKS = 0.6, 2.0, (0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0)
FRAME_LW, CELL_LW = 0.6, 0.3
WHITE_BELOW_LUM = 0.30
GRID_B = ROW_TOP + 12 * ROW_H + 2 * GROUP_GAP

rc = {"font.family": FONT, "font.size": FS, "pdf.fonttype": 42, "ps.fonttype": 42, "axes.linewidth": 0.6,
      "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2.0, "ytick.major.size": 2.0}
with plt.rc_context(rc):
    fig = plt.figure(figsize=(W / 72.0, H / 72.0), facecolor="white")
    hx = fig.add_axes([0, 0, 1, 1]); hx.set_xlim(0, W); hx.set_ylim(H, 0); hx.axis("off")

    # ---- (a) ----
    ax = fig.add_axes([AX_L / W, 1 - AX_B / H, (AX_R - AX_L) / W, (AX_B - AX_T) / H])
    ax.set_yscale("log", base=2)
    ax.yaxis.grid(True, linestyle=":", linewidth=0.5, color=GREY); ax.set_axisbelow(True)
    FILL = {8: "white", 16: ORANGE_FILL, 32: ORANGE}
    for (mode, nrc), y in PER_LANE.items():
        ax.plot([0, 1, 2], y, color=ORANGE, linewidth=1.0, linestyle="-" if mode == "ss" else (0, (3, 1.5)),
                marker="o" if mode == "ss" else "s", markersize=3.2, markerfacecolor=FILL[nrc], markeredgewidth=0.8,
                markeredgecolor=ORANGE, zorder=3, clip_on=False)
        hx.text(103.06, LABEL_Y[(mode, nrc)], f"{mode.upper()} {nrc}", ha="left", va="center", fontsize=FS)
    ax.set_xticks([0, 1, 2]); ax.set_xticklabels([str(t) for t in NTS_A]); ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.yaxis.set_major_locator(FixedLocator([1, 2, 4])); ax.yaxis.set_minor_locator(NullLocator())
    ax.set_yticklabels(["1", "2", "4"])
    ax.tick_params(labelsize=FS, pad=1.5)
    ax.set_xlabel("Threads/Warp (NT)", fontsize=FS, labelpad=1.0)
    ax.set_ylabel("MAC/Cycle per Thread", fontsize=FS, labelpad=2.5)
    hx.text(58.15, 114.9, "(a) WGMMA Throughput per Thread", ha="center", va="center", fontsize=FS)

    # ---- (b) ----
    cmap = LinearSegmentedColormap.from_list("fig3_div", [(0.0, GREY), (0.5, "#ffffff"), (1.0, BLUE)])
    norm = TwoSlopeNorm(vmin=VMIN, vcenter=1.0, vmax=VMAX)
    colx = [CELL_X0 + j * (CELL_W + COL_GAP) for j in range(4)]
    cells_r = colx[-1] + CELL_W
    hx.text(CELL_X0 - 1.2, 4.1, "K", ha="right", va="center", fontsize=FS, fontstyle="italic")
    for j, nt in enumerate(NTS_B):
        hx.text(colx[j] + CELL_W / 2.0, 4.1, str(nt), ha="center", va="center", fontsize=FS, fontweight="bold")
        hx.text(colx[j] + CELL_W / 2.0, 11.6, LAYOUT[nt], ha="center", va="center", fontsize=FS)
    hx.text(CB_X, 4.1, "NT", ha="left", va="center", fontsize=FS, fontstyle="italic")
    for g, t in enumerate(DTYPES):
        gy = ROW_TOP + g * (4 * ROW_H + GROUP_GAP)
        hx.text(128.9, gy + 2 * ROW_H, t.upper(), ha="center", va="center", rotation=90, fontsize=FS,
                fontweight="bold")
        for i, k in enumerate(KS):
            y = gy + i * ROW_H
            hx.text(148.65, y + ROW_H / 2.0, str(k), ha="right", va="center", fontsize=FS)
            for j, v in enumerate(SPARSE[(t, k)]):
                fc = cmap(norm(v))
                lum = 0.2126 * fc[0] + 0.7152 * fc[1] + 0.0722 * fc[2]
                hx.add_patch(Rectangle((colx[j], y), CELL_W, ROW_H, facecolor=fc, edgecolor=BLACK, linewidth=CELL_LW))
                hx.text(colx[j] + CELL_W / 2.0, y + ROW_H / 2.0 + 0.2, f"{v:.2f}", ha="center", va="center",
                        fontsize=FS_NUM, fontweight="bold", color="white" if lum < WHITE_BELOW_LUM else BLACK)
        for j in range(4):
            hx.add_patch(Rectangle((colx[j], gy), CELL_W, 4 * ROW_H, fill=False, edgecolor=BLACK, linewidth=FRAME_LW,
                                   zorder=3))
    n_sl = 240; h_sl = (GRID_B - ROW_TOP) / n_sl
    for i in range(n_sl):
        hx.add_patch(Rectangle((CB_X, GRID_B - (i + 1) * h_sl), CB_W, h_sl + (0.15 if i < n_sl - 1 else 0.0),
                               facecolor=cmap(norm(VMIN + (i + 0.5) / n_sl * (VMAX - VMIN))), edgecolor="none",
                               linewidth=0))
    hx.add_patch(Rectangle((CB_X, ROW_TOP), CB_W, GRID_B - ROW_TOP, fill=False, edgecolor=BLACK, linewidth=FRAME_LW,
                           zorder=3))
    for tv in TICKS:
        ty = GRID_B - (tv - VMIN) / (VMAX - VMIN) * (GRID_B - ROW_TOP)
        hx.plot([CB_X + CB_W, CB_X + CB_W + TICK_L], [ty, ty], color=BLACK, linewidth=0.5)
        hx.text(234.85, ty, f"{tv:.1f}", ha="left", va="center", fontsize=FS)
    hx.text(247.9, (ROW_TOP + GRID_B) / 2.0, "Speedup", ha="center", va="center", rotation=90, fontsize=FS,
            fontweight="bold")
    hx.text(188.9, 114.9, "(b) 2:4 Sparse over Dense WMMA", ha="center", va="center", fontsize=FS)
    hx.set_xlim(0, W); hx.set_ylim(H, 0)
    fig.savefig(OUT, facecolor="white", metadata={"CreationDate": None})
    plt.close(fig)
print(f"{OUT} ({W:.0f} x {H:.0f} pt)")
