"""Fig. 6 (fig:threads_sweep / fig:iw_sweep): (a) WMMA speedup over SIMT across threads/warp and input precision,
(b) BF16 WGMMA speedup over an issue width of one across threads/warp and issue width.

  (a) yanggon's values, unchanged: the printed cells of this figure at commit b175567 (Part 4 eval_default.json
      fig6a, upstream perf/wgmma ba616b739, default memory, 128x128xK, (IW-1, NW-4)).
  (b) SimX rerun 2026-12-18 (evaluation/fig6_dbuf_20261218/raw.csv, group b): sgemm_tcu_wg_dxa with
      DXA_DOUBLE_BUFFER (two shared-memory {A, B} buffers), BF16, WGMMA SS, NRC 32, NW = max(4, IW), one core,
      M = N = 128, Vortex vortex_wt_hpca_scaling 0b75f20d6 + TcuTbuf tag fix. Speedup = cycles at IW 1 / cycles at
      IW, same NT and K. Asserted against raw.csv when it is present (evaluation/ is gitignored).
Layout of the b175567 figure, 252 x 112.5 pt, printed 1:1 at \\columnwidth. Colours: the palette of Fig. 3
(fourshadow_uarch_v3), WMMA (a) on the subsystem blue, WGMMA (b) on the FEDP array orange.

Run from the paper repo root:  python3 hpca2027-latex-template/fig/src/eval_nt_iw_heatmaps.py
"""
import csv
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from matplotlib.textpath import TextPath

SRC = Path(__file__).resolve().parent
OUT = Path(os.environ.get("FIG_OUT", SRC.parent / "eval_nt_iw_heatmaps.pdf"))
RAW = SRC.parents[2] / "evaluation/fig6_dbuf_20261218/raw.csv"
NTS, KS = (4, 8, 16, 32), (128, 256, 512, 1024)

A = {  # (precision, K): NT 4/8/16/32, WMMA over SIMT (b175567 figure)
    ("tf32", 128): [1.71, 1.44, 2.53, 2.11], ("tf32", 256): [1.75, 1.43, 2.81, 2.15],
    ("tf32", 512): [1.75, 1.46, 2.57, 1.90], ("tf32", 1024): [1.77, 1.44, 2.58, 1.92],
    ("bf16", 128): [3.08, 2.84, 4.68, 3.98], ("bf16", 256): [3.28, 2.83, 4.97, 4.19],
    ("bf16", 512): [3.40, 2.83, 5.57, 4.34], ("bf16", 1024): [3.41, 2.91, 5.41, 3.80],
    ("fp8", 128): [5.36, 5.18, 7.56, 6.97], ("fp8", 256): [6.10, 5.70, 9.35, 7.86],
    ("fp8", 512): [6.57, 5.73, 9.58, 8.35], ("fp8", 1024): [6.69, 5.68, 10.82, 8.59],
}
B = {  # (IW, K): NT 4/8/16/32, BF16 WGMMA cycles at IW 1 / cycles at IW (raw.csv group b)
    (2, 128): [1.57, 1.30, 1.53, 1.46], (2, 256): [1.68, 1.43, 1.64, 1.56],
    (2, 512): [1.78, 1.35, 1.65, 1.62], (2, 1024): [1.77, 1.34, 1.66, 1.65],
    (4, 128): [1.60, 1.29, 1.83, 1.17], (4, 256): [1.72, 1.38, 2.16, 1.54],
    (4, 512): [1.78, 1.30, 2.34, 1.89], (4, 1024): [1.76, 1.30, 2.44, 2.15],
    (8, 128): [2.80, 1.62, 1.85, 0.85], (8, 256): [3.05, 2.06, 2.42, 1.26],
    (8, 512): [3.18, 2.12, 2.83, 1.80], (8, 1024): [3.17, 2.21, 3.08, 2.16],
}
if RAW.exists():
    cyc = {(int(r["nt"]), int(r["iw"]), int(r["k"])): int(r["cycles"]) for r in csv.DictReader(RAW.open())
           if r["group"] == "b" and r["cycles"]}
    for (iw, k), row in B.items():
        assert [round(cyc[nt, 1, k] / cyc[nt, iw, k], 2) for nt in NTS] == row, (iw, k)
    print(f"cross-checked 48 (b) speedups against {RAW.name}")
else:
    print("raw.csv not available; (b) speedups used unchecked")

# ---- layout (points, y down) ----
FONT = "Liberation Sans"
FS_NUM, FS_LAB, FS_HEAD = 6.5, 6.5, 7.0
W, H = 252.0, 112.5
TOP, BOTTOM = 9.5, 9.0
GROUP_GAP = 2.5
ROW_H = (H - TOP - BOTTOM - 2 * GROUP_GAP) / 12
GROUP_W, K_W, CELL_W = 8.0, 14.5, 18.5
CB_GAP, CB_W, TICK_L = 2.0, 4.5, 1.5
FRAME_LW, CELL_LW = 0.6, 0.3
WHITE_BELOW_LUM = 0.55  # text turns white on cells darker than this relative luminance
BLACK = "#000000"
CMAP_WMMA = LinearSegmentedColormap.from_list("fig3_blue", ["#ffffff", "#cfe2f2", "#2a5ea7"])
CMAP_WGMMA = LinearSegmentedColormap.from_list("fig3_orange", ["#ffffff", "#fad6ab", "#b46504"])
fp = FontProperties(family=FONT, size=FS_LAB)
fpb = FontProperties(family=FONT, weight="bold", size=FS_NUM)
tw = lambda s, prop: TextPath((0, 0), s, prop=prop).get_extents().width
cells_w = 4 * CELL_W
GRID_H = 12 * ROW_H + 2 * GROUP_GAP


def ticks_for(lo, hi):
    step = 2 if hi - lo > 5 else 1
    t = int(lo // step + 1) * step
    out = []
    while t <= hi:
        out.append(t); t += step
    return out


def panel(hx, x0, data, groups, title, cmap):
    vals = [v for row in data.values() for v in row]
    vmin, vmax = min(vals), max(vals)
    norm = Normalize(vmin, vmax)
    xc = x0 + GROUP_W + K_W
    colx = [xc + j * CELL_W for j in range(4)]
    hy = TOP / 2.0 + 0.3
    hx.text(xc - 1.2, hy, "K", ha="right", va="center", fontsize=FS_LAB, fontstyle="italic")
    for j, nt in enumerate(NTS):
        hx.text(colx[j] + CELL_W / 2.0, hy, str(nt), ha="center", va="center", fontsize=FS_LAB, fontweight="bold")
    hx.text(xc + cells_w + CB_GAP, hy, "NT", ha="left", va="center", fontsize=FS_LAB, fontstyle="italic")
    for g, (key, label) in enumerate(groups):
        gy = TOP + g * (4 * ROW_H + GROUP_GAP)
        hx.text(x0 + GROUP_W / 2.0, gy + 2 * ROW_H, label, ha="center", va="center", rotation=90,
                fontsize=FS_LAB, fontweight="bold")
        for i, k in enumerate(KS):
            y = gy + i * ROW_H
            hx.text(xc - 1.2, y + ROW_H / 2.0, str(k), ha="right", va="center", fontsize=FS_LAB)
            for j, v in enumerate(data[(key, k)]):
                fc = cmap(norm(v))
                lum = 0.2126 * fc[0] + 0.7152 * fc[1] + 0.0722 * fc[2]
                hx.add_patch(Rectangle((colx[j], y), CELL_W, ROW_H, facecolor=fc, edgecolor=BLACK,
                                       linewidth=CELL_LW))
                s = f"{v:.2f}"
                assert tw(s, fpb) <= CELL_W - 1.0, s
                hx.text(colx[j] + CELL_W / 2.0, y + ROW_H / 2.0 + 0.2, s, ha="center", va="center",
                        fontsize=FS_NUM, fontweight="bold", color="white" if lum < WHITE_BELOW_LUM else BLACK)
        for j in range(4):
            hx.add_patch(Rectangle((colx[j], gy), CELL_W, 4 * ROW_H, fill=False, edgecolor=BLACK,
                                   linewidth=FRAME_LW, zorder=3))
    cbx, ytop, ybot = xc + cells_w + CB_GAP, TOP, TOP + GRID_H
    n_sl = 240; h_sl = GRID_H / n_sl
    for i in range(n_sl):
        hx.add_patch(Rectangle((cbx, ybot - (i + 1) * h_sl), CB_W, h_sl + (0.15 if i < n_sl - 1 else 0.0),
                               facecolor=cmap(norm(vmin + (i + 0.5) / n_sl * (vmax - vmin))), edgecolor="none",
                               linewidth=0))
    hx.add_patch(Rectangle((cbx, ytop), CB_W, GRID_H, fill=False, edgecolor=BLACK, linewidth=FRAME_LW, zorder=3))
    ticks = ticks_for(vmin, vmax)
    for tv in ticks:
        ty = ybot - (tv - vmin) / (vmax - vmin) * GRID_H
        hx.plot([cbx + CB_W, cbx + CB_W + TICK_L], [ty, ty], color=BLACK, linewidth=0.5)
        hx.text(cbx + CB_W + TICK_L + 1.0, ty, f"{tv}", ha="left", va="center", fontsize=FS_LAB)
    lab_x = cbx + CB_W + TICK_L + 1.0 + max(tw(str(t), fp) for t in ticks) + 1.5 + FS_LAB / 2.0
    hx.text(lab_x, (ytop + ybot) / 2.0, "Speedup", ha="center", va="center", rotation=90, fontsize=FS_LAB,
            fontweight="bold")
    hx.text(xc + cells_w / 2.0, H - BOTTOM / 2.0, title, ha="center", va="center", fontsize=FS_HEAD)
    return lab_x + FS_LAB / 2.0


rc = {"font.family": FONT, "font.size": FS_LAB, "pdf.fonttype": 42, "ps.fonttype": 42}
with plt.rc_context(rc):
    fig = plt.figure(figsize=(W / 72.0, H / 72.0), facecolor="white")
    hx = fig.add_axes([0, 0, 1, 1]); hx.set_xlim(0, W); hx.set_ylim(H, 0); hx.axis("off")
    right_a = panel(hx, 0.0, A, [("tf32", "TF32"), ("bf16", "BF16"), ("fp8", "FP8")], "(a) WMMA over SIMT", CMAP_WMMA)
    right_b = panel(hx, W / 2.0 + 0.5, B, [(2, "IW = 2"), (4, "IW = 4"), (8, "IW = 8")],
                    "(b) BF16 WGMMA over IW = 1", CMAP_WGMMA)
    assert right_a <= W / 2.0 and right_b <= W + 0.5, (right_a, right_b)
    hx.set_xlim(0, W); hx.set_ylim(H, 0)
    fig.savefig(OUT, facecolor="white", metadata={"CreationDate": None})
    plt.close(fig)
print(f"{OUT} ({W:.0f} x {H} pt); panel (a) ends at {right_a:.1f} pt, panel (b) at {right_b:.1f} pt")
