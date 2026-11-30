"""Fig. wg_nt_sparse (Section VII-A1 and VII-B1): (a) warp-group MMA throughput per thread against threads per warp,
(b) dense-over-sparse speedup heatmap across data type, K and threads per warp.

One column-width figure that merges two earlier one-column figures ((a) with the same values, (b) with the same layout):
  (a) = fig/wg_nt.pdf (fig/src/wg_nt.py): back-to-back FP16 warp-group MMAs at (IW-4, NW-4), FEDP 1K, stream kernel; dense
        MACs per cycle divided by the IW x NT threads of the warpgroup; one line per operand-staging mode (SS solid, RS dashed)
        and accumulator count NRC. Values from Part 4 results/paper_numbers.json -> h100_bfix.q2.per_lane.<mode>_nrc<NRC>_nt<NT>.
  (b) layout of fig/sparse_sym_asym_iw1_nw4.pdf (= Part 4 figures/paper_sparse_sym_asym.pdf, drawn by Part 4
        scripts/sym_asym.py figure_compact): 128x128xK GEMM, warp-level MMA, (IW-1, NW-4), SimX whole-processor cycles, raw
        dense/sparse cycle ratios. Values from Part 4 results/sparse_reorder.json -> sizes["128"].cells["<dtype>|<K>|<NT>"].new
        (SimX source syr, cycle-identical to archive/ispass 7f743eb77 = syrc; run ids spr-r128-symasym-iw1-nw4-nt{4,8,16,32}-{tf32,bf16,fp8}-syr20261130; table
        and replacement dict in results/SPARSE_REORDER.md section 1 and G7). Colour scheme as
        there: grey below 1, white at 1, red (#E03127) above, diverging normalization centred at 1.0 over [0.6, 1.8].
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
SPARSE = {  # full precision as in sparse_reorder.json (colours use it; cells print two decimals)
    ("tf32", 128): (0.9447042213142783, 1.5214890691068927, 1.0050373098042775, 1.5557242635894322),
    ("tf32", 256): (0.9516129830951964, 1.644434090619198, 0.983390832922622, 1.7006124511921987),
    ("tf32", 512): (0.9506043901478879, 1.5318843793893695, 1.050220128816122, 1.5529031646683484),
    ("tf32", 1024): (0.9460324773019906, 1.5060096639866707, 1.085184038286943, 1.5748727782627268),
    ("bf16", 128): (0.9247363294651614, 1.359650905416019, 0.922357801486403, 1.3876645466646946),
    ("bf16", 256): (0.9278428016709914, 1.5120173917478452, 1.011372519353456, 1.5248020738457226),
    ("bf16", 512): (0.9346688721257131, 1.5971448015484895, 0.9697624489710978, 1.7447100093067018),
    ("bf16", 1024): (0.9261050836733923, 1.5052805483305003, 1.0041363477317033, 1.5262179777878553),
    ("fp8", 128): (0.9500700551411152, 1.2432828486688545, 1.0015596568754874, 1.327538031667184),
    ("fp8", 256): (0.9613230286831181, 1.4125996183634526, 1.0183606409286465, 1.4528020001219586),
    ("fp8", 512): (0.9849889963516961, 1.5216828105411324, 1.1659550696301026, 1.5215265228021686),
    ("fp8", 1024): (1.0009233739315226, 1.6161788646046205, 1.1595509256760403, 1.7202655541738539),
}

# ---- checks: the numbers the text prints (VII-A1, VII-B1) --------------------------------------------------------
assert f"{PER_LANE[('ss', 32)][1]:.2f}" == "3.48" and f"{PER_LANE[('ss', 32)][2]:.2f}" == "3.14"
ahead = [PER_LANE[("ss", n)][1] / PER_LANE[("ss", n)][2] - 1 for n in (8, 16, 32)]
assert round(min(ahead) * 100) == 11 and round(max(ahead) * 100) == 19, ahead
for n in (8, 16):
    assert PER_LANE[("rs", n)][1] == PER_LANE[("rs", n)][2]
col = lambda nt: [round(SPARSE[r][NTS_B.index(nt)], 2) for r in SPARSE]
asym = col(8) + col(32)
assert all(v > 1 for v in asym) and (min(asym), max(asym)) == (1.24, 1.74) and round(SPARSE[("bf16", 512)][3], 2) == 1.74
assert max(asym) == round(SPARSE[("bf16", 512)][3], 2) and sorted(asym)[-2] < 1.74   # the maximum cell is unique
assert sum(max(v[0], v[2]) < min(v[1], v[3]) for v in SPARSE.values()) == 12
full = lambda nt: [SPARSE[r][NTS_B.index(nt)] for r in SPARSE]   # cells above 1 counted at full precision (three print 1.00)
assert (min(col(4)), max(col(4))) == (0.92, 1.0) and sum(v > 1 for v in full(4)) == 1
assert (min(col(16)), max(col(16))) == (0.92, 1.17) and sum(v > 1 for v in full(16)) == 9

f_a, f_b = P4 / "paper_numbers.json", P4 / "sparse_reorder.json"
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
VMIN, VMAX, TICKS = 0.6, 1.8, (0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8)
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
