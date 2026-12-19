"""Fig. motiv_simt (Section III, Motivation), one column, two panels side by side: SIMT-only Vortex, tensor core off,
8 threads per warp.

(a) GEMM 128x128x512 share of the 16 FLOP/cycle lane peak as SIMT limits are removed one at a time (one register-tiled
    kernel family without shared memory), followed by a hatched "Ideal SIMT" bar: the cap of an ideal pipeline that
    issues every cycle (= the FMA share of the tuned kernel), not a measured kernel. The limit that binds after each
    step is not drawn; the text (mot-tuned-baseline) states it, and the asserts below keep its numbers.
(b) Work per instruction: share of warp instructions by role (100 % stacked) against the thread tile, one kernel per
    tile on the tuned core, FMA share printed in each bar, legend on top.
Words loaded and register reads per MAC per thread tile are not drawn: the text prints them (mot-register-budget),
and the asserts below keep them.

All values are hard-coded from Part 4's evidence files (read-only, part4-owner), all [M] unless marked:
  NS   = 00_doc/vortex-wgdxa2k/results/NOSMEM_SGX.md (1 kernel, 2 chain); NT2/NT4/NT5 = MOTIV_NOSMEM_TABLES.md T2 (chain),
         T4 (issue-slot accounting), T5 (roles); JSON A = motiv_nosmem.json (keys acct, roles)
  TS   = 00_doc/vortex-wgdxa2k/results/TILESWEEP_NS.md (1 kernel per tile); TS-T2/T3 = TILESWEEP_NS_TABLES.md T2 (words,
         register reads), T3 (roles); JSON B = tilesweep_ns.json (key cases["nt8-w16-iw1-wide|nst-t<tile>"])
Measured with SimX on a699cfa5e. Reference core = nt8-w4-iw1-wide (NT 8, NW 4, IW 1); tuned core = nt8-w16-iw1-wide
(16 warps, 4 GPR banks). Kernels: nsa = A row-major, nsb = A stored K-major by the host (transpose not simulated, NS 0/7.2);
the 4x4 kernel of (b) is nsb (TS T0: 1,753,085 cycles on the tuned core).
If the evidence JSONs are reachable, the script cross-checks every hard-coded value against them.

Run from the paper repo root:
    python3 hpca2027-latex-template/fig/src/motiv_simt3.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

OUT = Path(__file__).parents[1] / "motiv_simt3.pdf"
EVIDENCE_A = Path("/home/yanggon/00_sparse/01_ISPASS/00_doc/vortex-wgdxa2k/results/motiv_nosmem.json")
EVIDENCE_B = Path("/home/yanggon/00_sparse/01_ISPASS/00_doc/vortex-wgdxa2k/results/tilesweep_ns.json")

PEAK = 16.0  # FP32 FLOP/cycle = 2 * NT * IW at NT 8, IW 1

# ---- (a) the tuning chain, GEMM 128x128x512, one kernel family (register-tiled, no shared memory) -----------------
# NOSMEM_SGX.md section 2, MOTIV_NOSMEM_TABLES.md T4 (acctpr), JSON motiv_nosmem.json acct["<config>|<kernel>"]
# (label, acct key, % of peak, ideal cap % = FMA share, MACs per warp instr, load instr per MAC per thread)
CHAIN = [
    ("Reference", "nt8-w4-iw1-wide|nsa", 43.5, 70.0, 5.603, 0.313),   # binds: FPU dispatch credits 29.6 % (issued 62.2)
    ("16 warps", "nt8-w16-iw1-wide|nsa", 57.2, 70.0, 5.603, 0.313),   # binds: bank conflicts 18.0 % (issued 81.7)
    ("K-major A", "nt8-w16-iw1-wide|nsb", 59.8, 78.7, 6.294, 0.126),  # bank conflicts 13.5 + LSU credits 10.5 (issued 76.0)
]
for _, _, pct, cap, mpi, _ in CHAIN:
    assert abs(2 * mpi / PEAK * 100 - cap) < 0.05, (cap, mpi)
# Text claims (mot-setting, mot-tuned-baseline, mot-work-per-instr): 44 -> 57 -> about 60 % of peak; FPU-credit waits 30 % at the
# reference; tuned core issues in 76 %, loses 13 % to bank conflicts and 10 % to LSU credits; 16 banks: LSU credits 26 % (58.4 %);
# load instructions per MAC per thread 0.31 -> 0.13; cap 79 %; 6.3 MACs per warp instruction; 21 % non-MAC.
PCT = [43.5299, 57.2057, 59.8132]
assert [round(v) for v in PCT] == [44, 57, 60] and [round(v, 1) for v in PCT] == [c[2] for c in CHAIN]
FPU_CREDIT_REF, ISSUED_TUNED, BANK_TUNED, LSU_TUNED = 29.58, 76.03, 13.47, 10.49
LSU_16BANKS, PCT_16BANKS = 25.66, 58.40   # acct["nt8-w16-iw1-gpr16-wide|nsb"]
assert round(FPU_CREDIT_REF) == 30 and round(ISSUED_TUNED) == 76 and round(BANK_TUNED) == 13 and round(LSU_TUNED) == 10
assert round(LSU_16BANKS) == 26 and PCT_16BANKS < PCT[-1]
assert round(CHAIN[0][5], 2) == 0.31 and round(CHAIN[-1][5], 2) == 0.13
assert round(CHAIN[-1][3]) == 79 and round(CHAIN[0][3]) == 70 and round(CHAIN[-1][4], 1) == 6.3
# Ideal SIMT bar of (a): an ideal pipeline that issues one warp instruction every cycle reaches the FMA share of the tuned
# kernel (nsb, = the 4x4 bar of (b)): acct["nt8-w16-iw1-wide|nsb"].ideal_cap_pct = roles[...].shares.FMA = 78.67 [D on M]
IDEAL = 78.67
assert round(IDEAL) == 79 and round(IDEAL, 1) == CHAIN[-1][3] and IDEAL > PCT[-1]

# ---- (b) share of warp instructions by role per thread tile, (b) family on the tuned core (16 warps, 4 GPR banks) ------
# TILESWEEP_NS_TABLES.md T3 (core (i) nt8-w16-iw1-wide), JSON tilesweep_ns.json cases["nt8-w16-iw1-wide|nst-t<tile>"].shares
ROLES = ["FMA", "global load", "integer/address", "spill/fill", "control/other"]  # bottom to top
TILES = ["1×1", "2×2", "4×4", "8×4", "8×8"]
TILE_KEYS = ["1x1", "2x2", "4x4", "8x4", "8x8"]
SHARES = {  # tile: (% of warp instructions in ROLES order, MACs per warp instruction)
    "1x1": ([19.13, 38.55, 39.26, 0.11, 2.95], 1.5301),
    "2x2": ([48.46, 24.42, 25.01, 0.02, 2.08], 3.8768),
    "4x4": ([78.67, 9.91, 10.21, 0.01, 1.19], 6.2940),   # = nsb, the tuned kernel of (a) (TILESWEEP_NS T0)
    "8x4": ([57.54, 5.42, 3.80, 32.55, 0.69], 4.6031),   # explicit spill code: 23 resident, 9 spilled accumulators
    "8x8": ([39.72, 2.49, 1.31, 56.05, 0.42], 3.1777),   # 19 resident, 45 spilled
}
for key, (sh, mpi) in SHARES.items():
    assert abs(sum(sh) - 100) < 0.05, (key, sum(sh))
    assert abs(sh[0] / 100 * 8 - mpi) < 0.002, (key, sh[0], mpi)
FMA_PCT = [SHARES[k][0][0] for k in TILE_KEYS]
assert [round(v) for v in FMA_PCT] == [19, 48, 79, 58, 40]
assert FMA_PCT.index(max(FMA_PCT)) == 2 and round(100 - max(FMA_PCT)) == 21
# words and reads per MAC (not drawn; text claims), T2 core (i)
WORDS = [2.0, 1.0, 0.5, 0.375, 0.25]          # ideal (r+c)/(rc) [S]; measured global within 0.8 %
GPR_READS = [9.3633, 4.5992, 3.4069, 4.0913, 5.2578]
LOAD_WORDS_ALL_8X4 = 0.6593                   # all loads incl. stack fills (global 0.3755 + fills 0.2838)
for key, w in zip(TILE_KEYS, WORDS):
    r, c = (int(v) for v in key.split("x")); assert abs((r + c) / (r * c) - w) < 1e-9
assert min(GPR_READS) > 3.0 and GPR_READS.index(min(GPR_READS)) == 2
assert [round(GPR_READS[i], 1) for i in (0, 2, 3, 4)] == [9.4, 3.4, 4.1, 5.3]
assert round(SHARES["8x4"][0][3]) == 33 and round(LOAD_WORDS_ALL_8X4, 2) == 0.66 and 8 * 4 == 32 and 16 + 2 * (4 + 4) == 32

if EVIDENCE_A.exists():
    ev = json.loads(EVIDENCE_A.read_text())
    for (label, key, pct, cap, mpi, lpm), p in zip(CHAIN, PCT):
        e = ev["acct"][key]
        assert round(e["pct_peak"], 4) == p and round(e["ideal_cap_pct"], 1) == cap, label
        assert round(e["macs_per_instr"], 3) == mpi and round(e["load_instr_per_mac_thread"], 3) == lpm, label
    r0, r2 = ev["acct"]["nt8-w4-iw1-wide|nsa"], ev["acct"]["nt8-w16-iw1-wide|nsb"]
    assert r0["binding"]["category"] == "credit_fpu" and round(r0["cat_pct"]["credit_fpu"], 2) == FPU_CREDIT_REF
    assert round(r2["cat_pct"]["issued"], 2) == ISSUED_TUNED and round(r2["cat_pct"]["opc_full"], 2) == BANK_TUNED
    assert round(r2["cat_pct"]["credit_lsu"], 2) == LSU_TUNED
    r16 = ev["acct"]["nt8-w16-iw1-gpr16-wide|nsb"]
    assert round(r16["cat_pct"]["credit_lsu"], 2) == LSU_16BANKS and round(r16["pct_peak"], 2) == PCT_16BANKS
    assert round(r2["ideal_cap_pct"], 2) == IDEAL
    sh = ev["roles"]["nt8-w16-iw1-wide|nsb"]["shares"]
    assert round(sh["FMA"], 2) == IDEAL
    assert round(100 - sh["FMA"], 1) == 21.3 and [round(sh[k], 1) for k in ("global load", "integer/address", "control/other")] == [9.9, 10.2, 1.2]
    print("cross-checked against", EVIDENCE_A)
if EVIDENCE_B.exists():
    ev = json.loads(EVIDENCE_B.read_text())
    for key, w, g in zip(TILE_KEYS, WORDS, GPR_READS):
        e = ev["cases"][f"nt8-w16-iw1-wide|nst-t{key}"]
        sh, mpi = SHARES[key]
        assert [round(e["shares"][r], 2) for r in ROLES] == sh, key
        assert e["shares"]["shared load/store"] == 0.0 and round(e["macs_per_instr"], 4) == mpi, key
        assert e["ideal_words_per_mac"] == w and round(e["gpr_lane_reads_per_mac"], 4) == g, key
    e84 = ev["cases"]["nt8-w16-iw1-wide|nst-t8x4"]
    assert round(e84["load_words_per_mac"], 4) == LOAD_WORDS_ALL_8X4 and e84["global_words_per_mac"] < 0.376
    assert ev["cases"]["nt8-w16-iw1-wide|nst-t4x4"]["cycles"] == 1753085   # = nsb on the same core (NOSMEM_SGX)
    assert round(ev["cases"]["nt8-w16-iw1-wide|nst-t4x4"]["shares"]["FMA"], 2) == IDEAL == SHARES["4x4"][0][0]
    print("cross-checked against", EVIDENCE_B)

# ---- style (LazyDP system: luminance ramp, four spines, hatches when the ramp runs out) --------------------
# One column (\columnwidth = 252 pt = 3.5 in), placed at its natural size, so the type sizes below are the printed sizes.
# DejaVu Sans at 7 pt has an x-height (3.8 pt) above that of the 8 pt Times caption (3.6 pt).
GRAY1, GRAY2, GRAY3 = "#E8E8E8", "#BFBFBF", "#808080"
# palette of Fig. 3 (fourshadow_uarch_v3): subsystem blues, the FEDP array orange, the core grey
BLUE, BLUE_LT, ORANGE_LT, GREY_LT = "#2a5ea7", "#cfe2f2", "#fad6ab", "#e7e7e7"
FS = 7.0
plt.rcParams.update({
    "font.size": FS,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "axes.linewidth": 0.8,
    "hatch.linewidth": 0.5,
})

W, H = 3.5, 1.38  # \columnwidth = 252 pt
fig = plt.figure(figsize=(W, H))
BOT = 0.225
ax_a = fig.add_axes([0.172, BOT, 0.258, 0.955 - BOT])
ax_b = fig.add_axes([0.584, BOT, 0.408, 0.725 - BOT])


def panel_letter(letter, x):
    fig.text(x, 0.995, f"({letter})", fontsize=FS + 0.5, fontweight="bold", va="top", ha="left")


def frame(ax, grid_axis):
    ax.tick_params(length=2, pad=1.5, labelsize=FS)
    ax.grid(axis=grid_axis, ls=":", lw=0.5, color=GRAY3, zorder=0)
    ax.set_axisbelow(True)


# (a) horizontal bars, top to bottom in chain order, then the hatched Ideal SIMT bar (a cap, not a measured kernel);
# value inside the bar end
LABELS_A = ["Reference", "16 Warps", "K-Major A", "Ideal SIMT"]
n = len(CHAIN) + 1
ys = list(range(n))[::-1]
for y, (label, _, pct, _, _, _) in zip(ys, CHAIN):
    face = BLUE if label == "K-major A" else BLUE_LT
    ax_a.barh(y, pct, height=0.64, color=face, edgecolor="black", linewidth=0.5, zorder=2)
    ax_a.text(pct - 1.0, y, f"{pct:.1f}", va="center", ha="right", fontsize=FS, zorder=3,
              color="white" if face == BLUE else "black")
ax_a.barh(ys[-1], IDEAL, height=0.64, color="white", hatch="////", edgecolor="black", linewidth=0.5, zorder=2)
ax_a.text(IDEAL - 1.0, ys[-1], f"{IDEAL:.0f}", va="center", ha="right", fontsize=FS, zorder=3,
          bbox=dict(facecolor="white", edgecolor="none", pad=0.4))
ax_a.set_yticks(ys)
ax_a.set_yticklabels(LABELS_A)
ax_a.set_ylim(-0.5, n - 0.5)
ax_a.set_xlim(0, 100)
ax_a.set_xticks([0, 50, 100])
ax_a.set_xlabel("% of Lane Peak", labelpad=1)
frame(ax_a, "x")
panel_letter("a", 0.0)

# (b) 100 % stacked bars: share of warp instructions by role per thread tile; FMA share printed in the FMA segment
STYLE = {  # role: (face, hatch, legend label); FMA darkest, then the ramp, a hatch where the ramp runs out
    "FMA": (BLUE, None, "FMA"),
    "global load": (BLUE_LT, None, "Load"),
    "integer/address": (GREY_LT, None, "Address"),
    "spill/fill": (ORANGE_LT, "xxxx", "Spill/Fill"),
    "control/other": ("white", None, "Control"),
}
xb = list(range(len(TILES)))
for x, key in zip(xb, TILE_KEYS):
    bottom = 0.0
    for role, v in zip(ROLES, SHARES[key][0]):
        if v == 0:
            continue
        face, hatch, _ = STYLE[role]
        ax_b.bar(x, v, 0.7, bottom=bottom, color=face, hatch=hatch, edgecolor="black", linewidth=0.5, zorder=2)
        bottom += v
    fma = SHARES[key][0][0]
    ax_b.text(x, fma / 2, f"{fma:.0f}", ha="center", va="center", fontsize=FS, color="white", zorder=3)
ax_b.set_xticks(xb)
ax_b.set_xticklabels(TILES)
ax_b.set_xlim(-0.5, len(TILES) - 0.5)
ax_b.set_ylim(0, 100)
ax_b.set_yticks([0, 50, 100])
ax_b.set_xlabel("Thread Tile", labelpad=1)
ax_b.set_ylabel("% of Instr.", labelpad=1)
frame(ax_b, "y")
# legend on top, two rows of three, read row by row in stacking order (bottom segment first)
order = ["FMA", "spill/fill", "global load", "control/other", "integer/address"]  # column-major fill of ncol=3
handles = [Patch(facecolor=STYLE[r][0], hatch=STYLE[r][1], edgecolor="black", lw=0.5, label=STYLE[r][2]) for r in order]
leg = ax_b.legend(handles=handles, loc="lower right", bbox_to_anchor=(1.0, 1.04), ncol=3, frameon=False, fontsize=FS,
                  handlelength=0.9, handleheight=0.8, handletextpad=0.3, columnspacing=0.5, labelspacing=0.2,
                  borderaxespad=0.0, borderpad=0.0)
panel_letter("b", 0.456)

fig.savefig(OUT)
# legibility and fit checks on the drawn figure: every text inside the canvas, no two texts overlapping
fig.canvas.draw()
r = fig.canvas.get_renderer()
fb = fig.bbox
boxes = []
for t in fig.findobj(matplotlib.text.Text):
    if not t.get_visible() or not t.get_text().strip():
        continue
    assert t.get_fontsize() >= FS, (t.get_text(), t.get_fontsize())
    bb = t.get_window_extent(r)
    assert bb.x0 >= fb.x0 - 0.5 and bb.x1 <= fb.x1 + 0.5 and bb.y0 >= fb.y0 - 0.5 and bb.y1 <= fb.y1 + 0.5, t.get_text()
    boxes.append((t.get_text(), bb))
for i, (ta, ba) in enumerate(boxes):
    for tb, bb in boxes[i + 1:]:
        assert not ba.overlaps(bb), (ta, tb)
lb = leg.get_window_extent(r)
assert lb.x0 >= fb.x0 and lb.x1 <= fb.x1 + 0.5 and lb.y1 <= fb.y1 + 0.5, lb
print("legend width %.1f pt, x0 %.1f pt" % (lb.width * 72 / fig.dpi, lb.x0 * 72 / fig.dpi))
print(f"wrote {OUT}")
