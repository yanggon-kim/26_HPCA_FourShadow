"""Fig. wg_nt_sparse (Section VII-A1 and VII-B1): (a) warp-group MMA throughput per thread against threads per warp,
(b) dense-over-sparse speedup heatmap across data type, K and threads per warp.

One column-width figure that merges two earlier one-column figures ((a) with the same values, (b) with the same layout):
  (a) = fig/wg_nt.pdf (fig/src/wg_nt.py): back-to-back FP16 warp-group MMAs at (IW-4, NW-4), FEDP 1K, stream kernel; dense
        MACs per cycle divided by the IW x NT threads of the warpgroup; one line per operand-staging mode (SS solid, RS dashed)
        and accumulator count NRC. Values from Part 4 results/paper_numbers.json -> h100_bfix.q2.per_lane.<mode>_nrc<NRC>_nt<NT>.
  (b) layout of fig/sparse_sym_asym_iw1_nw4.pdf (= Part 4 figures/paper_sparse_sym_asym.pdf, drawn by Part 4
        scripts/sym_asym.py figure_compact): 128x128xK GEMM, warp-level MMA, (IW-1, NW-4), SimX whole-processor cycles, raw
        dense/sparse cycle ratios. Values from Part 4 results/sparse_b3.json -> sizes["128"].cells["<dtype>|<K>|<NT>"].new
        (SimX source mb3e6 = upstream Vortex b3e6053a3, unmodified; run ids
        spb3-r128-symasym-iw1-nw4-nt{4,8,16,32}-{tf32,bf16,fp8}-mb3e620261211; table and dict in results/SPARSE_B3.md
        sections 1 and 5 and SPARSE_B3_TABLES.md T8). Colour scheme: grey below 1, white at 1, red (#E03127) above,
        diverging normalization centred at 1.0 over [0.6, 2.0].
        Drawn in the style and at the text size of Fig. eval_nt_iw_heatmaps (plot_eval_nt_iw_heatmaps.py): 6.5 pt text,
        9.5 pt rows, framed thread-count columns, thin cell lines, colour bar at the right.
Values are hard-coded [measured]; when the Part 4 JSON files are reachable (read-only, part4-owner), the script
cross-checks every value against them. Drawn at the printed size (\\columnwidth = 252 pt), included at width=\\columnwidth.

Run from the paper repo root:
    python3 hpca2027-latex-template/fig/src/wg_nt_sparse.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from matplotlib.textpath import TextPath
from matplotlib.ticker import FixedLocator

OUT = Path(__file__).parents[1] / "wg_nt_sparse.pdf"
P4 = Path("/home/yanggon/00_sparse/01_ISPASS/00_doc/vortex-wgdxa2k/results")

# ---- (a) values (as fig/src/wg_nt.py) ----
NTS_A = (8, 16, 32)
PER_LANE = {  # (mode, NRC) -> MACs per cycle per thread at NT 8, 16, 32
    ("ss", 32): (2.226086956521739, 3.4829931972789114, 3.1411042944785277),
    ("ss", 16): (1.6, 2.56, 2.206896551724138),
    ("ss", 8): (0.9142857142857143, 1.5238095238095237, 1.28),
    ("rs", 16): (1.6842105263157894, 2.909090909090909, 2.909090909090909),
    ("rs", 8): (1.0158730158730158, 1.855072463768116, 1.855072463768116),
}
# ---- (b) values: dense/sparse speedup, rows (dtype, K), columns NT 4, 8, 16, 32 ----
DTYPES, KS, NTS_B = ("tf32", "bf16", "fp8"), (128, 256, 512, 1024), (4, 8, 16, 32)
LAYOUT = {4: "sym.", 8: "asym.", 16: "sym.", 32: "asym."}
SPARSE = {  # full precision as in sparse_b3.json (colours use it; cells print two decimals)
    ("tf32", 128): (0.6189099301484784, 1.7737714683648385, 0.7346417595735866, 1.3892928859688456),
    ("tf32", 256): (0.6111566430434511, 1.8830871959728306, 0.6882893783322118, 1.4755670234454639),
    ("tf32", 512): (0.6200665184135398, 1.6826931533979497, 0.778572202000683, 1.3586192685952718),
    ("tf32", 1024): (0.6183203258489842, 1.7412879276764284, 0.7820589868235354, 1.4027497384029022),
    ("bf16", 128): (0.6223807759036303, 1.5111841965065813, 0.6727332856822813, 1.349912208406493),
    ("bf16", 256): (0.6153568994822549, 1.6856300915938607, 0.6747911934001742, 1.451751715178825),
    ("bf16", 512): (0.606205253812099, 1.7933308779541723, 0.6331474407262615, 1.4515473634602294),
    ("bf16", 1024): (0.6170238146928496, 1.7225649465918738, 0.750322460872864, 1.3225443346249446),
    ("fp8", 128): (0.6818157051961182, 1.418319531165734, 0.7704119635592734, 1.2523326095886391),
    ("fp8", 256): (0.6613829072300721, 1.5634400053004704, 0.7361699684180304, 1.4265041020966271),
    ("fp8", 512): (0.6513744805157042, 1.6924874682372326, 0.7603564532155155, 1.3813526344462603),
    ("fp8", 1024): (0.6490132243900323, 1.7888352478390943, 0.7235660477316483, 1.4587298895648304),
}

# ---- checks: the numbers the text prints (VII-A1, VII-B1) --------------------------------------------------------
assert f"{PER_LANE[('ss', 32)][1]:.2f}" == "3.48" and f"{PER_LANE[('ss', 32)][2]:.2f}" == "3.14"
ahead = [PER_LANE[("ss", n)][1] / PER_LANE[("ss", n)][2] - 1 for n in (8, 16, 32)]
assert round(min(ahead) * 100) == 11 and round(max(ahead) * 100) == 19, ahead
for n in (8, 16):
    assert PER_LANE[("rs", n)][1] == PER_LANE[("rs", n)][2]
col = lambda nt: [round(SPARSE[r][NTS_B.index(nt)], 2) for r in SPARSE]
asym = col(8) + col(32)
assert all(v > 1 for v in asym) and (min(asym), max(asym)) == (1.25, 1.88) and round(SPARSE[("tf32", 256)][1], 2) == 1.88
assert max(asym) == round(SPARSE[("tf32", 256)][1], 2) and sorted(asym)[-2] == 1.79   # the maximum cell is unique
assert sum(max(v[0], v[2]) < min(v[1], v[3]) for v in SPARSE.values()) == 12
full = lambda nt: [SPARSE[r][NTS_B.index(nt)] for r in SPARSE]   # cells above 1 counted at full precision
assert (min(col(4)), max(col(4))) == (0.61, 0.68) and sum(v >= 1 for v in full(4)) == 0
assert (min(col(16)), max(col(16))) == (0.63, 0.78) and sum(v >= 1 for v in full(16)) == 0

f_a, f_b = P4 / "paper_numbers.json", P4 / "sparse_b3.json"
if f_a.exists() and f_b.exists():
    P = json.loads(f_a.read_text())["h100_bfix"]["q2"]["per_lane"]
    for (mode, nrc), ys in PER_LANE.items():
        for nt, y in zip(NTS_A, ys):
            v = P[f"{mode}_nrc{nrc}_nt{nt}"]["value"]
            assert abs(v - y) < 1e-12, (mode, nrc, nt, v, y)
    S = json.loads(f_b.read_text())["sizes"]["128"]
    assert S["complete"] and S["new_all_pass"] and len(S["cells"]) == 48
    for (t, k), row in SPARSE.items():
        for nt, v in zip(NTS_B, row):
            c = S["cells"][f"{t}|{k}|{nt}"]
            assert c["new_both_pass"] is True and abs(c["new"] - v) < 1e-12, (t, k, nt, c["new"], v)
    print(f"cross-checked 15 values against {f_a} and 48 cells against {f_b}")
else:
    print("Part 4 JSON not reachable; hard-coded values used unchecked")

# ---- layout (points, y down); heatmap geometry of plot_eval_nt_iw_heatmaps.py ------------------------------------
FONT = "Liberation Sans"
FS_NUM, FS_LAB, FS_HEAD = 6.5, 6.5, 7.0
W = 252.0
ROW_H, GROUP_GAP, GROUP_W, K_W = 9.5, 5.0, 6.0, 15.0
COL_GAP, CB_GAP, CB_W, TICK_L = 1.0, 2.0, 4.0, 1.5
TOP, BOTTOM = 24.0, 11.0          # header: title line, NT line, layout line; panel title below the cells
FRAME_LW, CELL_LW = 0.6, 0.3
CELL_W = 18.8                     # the cell width of Fig. eval_nt_iw_heatmaps
GRID_H = 12 * ROW_H + 2 * GROUP_GAP
H = TOP + GRID_H + BOTTOM
VMIN, VMAX, TICKS = 0.6, 2.0, (0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0)
assert VMIN <= min(min(r) for r in SPARSE.values()) and max(max(r) for r in SPARSE.values()) <= VMAX   # nothing clipped
OURS, OURS_FILL, BLACK, G3 = "#E03127", "#F7B0A0", "#000000", "#808080"

fp = FontProperties(family=FONT, size=FS_LAB)
fpb = FontProperties(family=FONT, weight="bold", size=FS_NUM)
tw = lambda s, prop: TextPath((0, 0), s, prop=prop).get_extents().width
cb_block = CB_GAP + CB_W + TICK_L + 1.0 + max(tw(f"{t:.1f}", fp) for t in TICKS) + 1.0 + FS_LAB
cells_w = 4 * CELL_W + 3 * COL_GAP
PB_W = GROUP_W + K_W + cells_w + cb_block       # width of panel (b)
X0_B = W - PB_W                                  # left edge of panel (b)

rc = {"font.family": FONT, "font.size": FS_LAB, "pdf.fonttype": 42, "ps.fonttype": 42, "axes.linewidth": 0.6,
      "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2.0, "ytick.major.size": 2.0}
with plt.rc_context(rc):
    fig = plt.figure(figsize=(W / 72.0, H / 72.0), facecolor="white")
    hx = fig.add_axes([0, 0, 1, 1]); hx.set_xlim(0, W); hx.set_ylim(H, 0); hx.axis("off")

    # ---- (a) line chart: axes box in points (y down), plot top at the heatmap grid top, x labels above the title line
    AX_L, AX_R = 22.0, X0_B - 29.0
    AX_T, AX_B = 6.0, H - BOTTOM - 19.5
    ax = fig.add_axes([AX_L / W, 1 - AX_B / H, (AX_R - AX_L) / W, (AX_B - AX_T) / H])
    for s in ax.spines.values():
        s.set_color(BLACK)
    ax.yaxis.grid(True, linestyle=":", linewidth=0.5, color=G3); ax.set_axisbelow(True)
    FILL = {8: "white", 16: OURS_FILL, 32: OURS}
    LABEL_DY = {}
    x = [0, 1, 2]
    for (mode, nrc), y in PER_LANE.items():
        ax.plot(x, y, color=OURS, linewidth=1.0, linestyle="-" if mode == "ss" else (0, (3, 1.5)),
                marker="o" if mode == "ss" else "s", markersize=3.2, markerfacecolor=FILL[nrc], markeredgewidth=0.8,
                markeredgecolor=OURS, zorder=3, clip_on=False)
        ax.annotate(f"{mode.upper()} {nrc}", (2, y[-1]), xytext=(11, LABEL_DY.get((mode, nrc), 0.0)),
                    textcoords="offset points", fontsize=FS_LAB, va="center", ha="left", color=BLACK,
                    annotation_clip=False)
    ax.set_xticks(x); ax.set_xticklabels([str(t) for t in NTS_A]); ax.set_xlim(-0.25, 2.25)
    ax.set_ylim(0.6, 3.75); ax.yaxis.set_major_locator(FixedLocator([1.0, 1.5, 2.0, 2.5, 3.0, 3.5]))
    ax.tick_params(labelsize=FS_LAB, pad=1.5)
    ax.set_xlabel("Threads/warp (NT)", fontsize=FS_HEAD, labelpad=1.5)
    ax.set_ylabel("MAC/cycle per thread", fontsize=FS_HEAD, labelpad=2)
    hx.text((AX_L + AX_R) / 2.0, H - BOTTOM / 2.0, "(a) Warp-group MMA", ha="center", va="center", fontsize=FS_HEAD)

    # ---- (b) heatmap ----
    cmap = LinearSegmentedColormap.from_list("p4_div", [(0.0, "#404040"), (0.5, "#FFFFFF"), (1.0, OURS)])
    norm = TwoSlopeNorm(vmin=VMIN, vcenter=1.0, vmax=VMAX)
    hi, lo = 1.0 + 0.62 * (VMAX - 1.0), 1.0 - 0.62 * (1.0 - VMIN)   # white text beyond these, as Part 4's figure
    xc = X0_B + GROUP_W + K_W
    colx = [xc + j * (CELL_W + COL_GAP) for j in range(4)]
    hx.text(xc + cells_w / 2.0, 4.5, "Threads/warp (NT)", ha="center", va="center", fontsize=FS_HEAD)
    for j, nt in enumerate(NTS_B):
        assert tw(LAYOUT[nt], fp) <= CELL_W - 1.6, LAYOUT[nt]
        hx.text(colx[j] + CELL_W / 2.0, 12.0, str(nt), ha="center", va="center", fontsize=FS_LAB, fontweight="bold")
        hx.text(colx[j] + CELL_W / 2.0, 19.0, LAYOUT[nt], ha="center", va="center", fontsize=FS_LAB)
    hx.text(xc - 1.2, 12.0, "K", ha="right", va="center", fontsize=FS_LAB, fontstyle="italic")
    for g, t in enumerate(DTYPES):
        gy = TOP + g * (4 * ROW_H + GROUP_GAP)
        hx.text(X0_B + GROUP_W / 2.0, gy + 2 * ROW_H, t.upper(), ha="center", va="center", rotation=90,
                fontsize=FS_LAB, fontweight="bold")
        for i, k in enumerate(KS):
            y = gy + i * ROW_H
            hx.text(xc - 1.2, y + ROW_H / 2.0, str(k), ha="right", va="center", fontsize=FS_LAB)
            for j, v in enumerate(SPARSE[(t, k)]):
                hx.add_patch(Rectangle((colx[j], y), CELL_W, ROW_H, facecolor=cmap(norm(v)), edgecolor=BLACK,
                                       linewidth=CELL_LW))
                s = f"{v:.2f}"
                assert tw(s, fpb) <= CELL_W - 1.6, s
                hx.text(colx[j] + CELL_W / 2.0, y + ROW_H / 2.0 + 0.25, s, ha="center", va="center", fontsize=FS_NUM,
                        fontweight="bold", color="white" if (v > hi or v < lo) else BLACK)
        for j in range(4):
            hx.add_patch(Rectangle((colx[j], gy), CELL_W, 4 * ROW_H, fill=False, edgecolor=BLACK, linewidth=FRAME_LW,
                                   zorder=3))
    cbx, ytop, ybot = xc + cells_w + CB_GAP, TOP, TOP + GRID_H
    n_sl = 240; h_sl = GRID_H / n_sl
    for i in range(n_sl):   # vector slices, linear in the value (VMAX at the top)
        hx.add_patch(Rectangle((cbx, ybot - (i + 1) * h_sl), CB_W, h_sl + (0.15 if i < n_sl - 1 else 0.0),
                               facecolor=cmap(norm(VMIN + (i + 0.5) / n_sl * (VMAX - VMIN))), edgecolor="none",
                               linewidth=0))
    hx.add_patch(Rectangle((cbx, ytop), CB_W, GRID_H, fill=False, edgecolor=BLACK, linewidth=FRAME_LW, zorder=3))
    for tv in TICKS:
        ty = ybot - (tv - VMIN) / (VMAX - VMIN) * GRID_H
        hx.plot([cbx + CB_W, cbx + CB_W + TICK_L], [ty, ty], color=BLACK, linewidth=0.5)
        hx.text(cbx + CB_W + TICK_L + 1.0, ty, f"{tv:.1f}", ha="left", va="center", fontsize=FS_LAB)
    hx.text(W - FS_LAB / 2.0, (ytop + ybot) / 2.0, "Speedup", ha="center", va="center", rotation=90, fontsize=FS_LAB,
            fontweight="bold")
    hx.text(xc + cells_w / 2.0, H - BOTTOM / 2.0, "(b) Dense over 2:4 sparse", ha="center", va="center",
            fontsize=FS_HEAD)
    hx.set_xlim(0, W); hx.set_ylim(H, 0)
    fig.savefig(OUT, facecolor="white", metadata={"CreationDate": None})
    plt.close(fig)
print(f"{OUT}  ({W:.1f} x {H:.1f} pt); panel (b) {PB_W:.1f} pt wide from x = {X0_B:.1f}")
