"""Fig. motiv_simt (Section III, Motivation), one column, two panels side by side: SIMT-only Vortex, tensor core off,
8 threads per warp.

(a) GEMM 128x128x512 share of the 16 FLOP/cycle lane peak as SIMT limits are removed one at a time (best kernel of
    each link), with the ideal-SIMT cap (IPC 1) as a dashed line. The limit that binds after each step is not drawn;
    the text (mot-tuned-baseline) states it, and the asserts below keep its numbers.
(b) Work per instruction: share of warp instructions by role (100 % stacked) against the thread tile, fastest kernel per
    tile on the tuned core, FMA share printed in each bar, legend on top.
Words loaded and register reads per MAC per thread tile are not drawn: the text prints them (mot-register-budget),
and the asserts below keep them.

All values are hard-coded from Part 4's evidence files (read-only, part4-owner), all [M] unless marked:
  B3  = 00_doc/vortex-wgdxa2k/results/MOTIV_B3.md (2.2 chain, 3.1 per tile)
  T5, T8 = 00_doc/vortex-wgdxa2k/results/MOTIV_B3_TABLES.md (T5 chain, wide column; T8 tuned-core rows)
  JSON = 00_doc/vortex-wgdxa2k/results/motiv_b3.json (keys chain, fig1, acct)
Measured with SimX on upstream Vortex b3e6053a3. Reference core = nt8-w4-iw1-wide (NT 8, NW 4, IW 1); tuned core =
nt8-w16-iw1-gpr16-wide (16 warps, 16 GPR banks). The chain picks the best of 89 FP32 variants (45 scalar + 44 wide) per
link. (b) and (c) are properties of the kernel binaries (B3 3.1); they are taken on the tuned core.
If the evidence JSON is reachable, the script cross-checks every hard-coded value against it.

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
EVIDENCE = Path("/home/yanggon/00_sparse/01_ISPASS/00_doc/vortex-wgdxa2k/results/motiv_b3.json")

PEAK = 16.0  # FP32 FLOP/cycle = 2 * NT * IW at NT 8, IW 1 (B3 header)

# ---- (a) the tuning chain, GEMM 128x128x512, best kernel of each link -----------------------------------
# (label, FLOP/cycle, % of peak, binding limit after the step); T5 wide column = JSON chain[i].wide; binding limit =
# JSON chain[i].binding_wide (issue-slot accounting of rt-t4x4-b8x1-k16-gl-wa1-wb4 on that core, T4)
CHAIN = [
    # nt8-w4-iw1-wide, rt-t4x4-b8x1-k8-gl-wa1-wb2: 5.98 (37.4); binds: FPU dispatch credits 28.2 % of issue-slot cycles
    ("Reference", 5.98, 37.4, "credits"),
    # nt8-w16-iw1-wide, rt-t4x4-b8x4-k16-gl-wa1-wb4: 7.20 (45.0); binds: register-bank conflicts 36.4 %
    ("16 warps", 7.20, 45.0, "reg. banks"),
    # nt8-w16-iw1-gpr8-wide, rt-t4x4-b16x2-k16-gl-wa1-wb4: 8.79 (54.95 -> 55.0); binds: register-bank conflicts 21.8 %
    ("+ 8 register banks", 8.79, 55.0, "reg. banks"),
    # nt8-w16-iw1-gpr16-wide, rt-t4x4-b8x1-k16-gl-wa1-wb4: 9.69 (60.5); issue-bound: issued 85.6 % of issue-slot cycles
    # (largest stall LSU dispatch credits 9.6 %, bank conflicts 3.6 %)
    ("+ 16 register banks", 9.69, 60.5, "issue"),
]
# Ideal SIMT cap [D]: 5.662 MACs per warp instruction of the tuned-core kernel (T5, T8 4x4 wide) at IPC 1
# -> 2 * 5.662 / 16 = 70.8 % of peak, printed 71.
MACS_PER_WARP_INSTR = 5.662
IDEAL = 2 * MACS_PER_WARP_INSTR / PEAK * 100
assert round(IDEAL) == 71
for _, flop, pct, _ in CHAIN:
    assert abs(flop / PEAK * 100 - pct) < 0.1, (flop, pct)
# Text claims (mot-setting, mot-tuned-baseline): 37 % -> 61 % of the peak (tuned link 60.547 % in the JSON, printed 60.5
# in the bar and 61 in the text)
PCT_TUNED = 60.547
assert round(CHAIN[0][2]) == 37 and round(PCT_TUNED) == 61 and round(PCT_TUNED, 1) == CHAIN[-1][2]

# ---- (b) share of warp instructions by role against the thread tile, GEMM 128x128x512 -----------------------
# T8 rows nt8-w16-iw1-gpr16-wide (fastest kernel per tile on the tuned core; DEBUG=2 traces, MACs = 8,388,608);
# JSON fig1["nt8-w16-iw1-gpr16-wide|t<tile>|<kind>"].shares (% of warp instructions) and .macs_per_warp_instr.
# Shared loads/stores are 0 in all five kernels (T8).
ROLES = ["FMA", "global load", "integer/address", "spill/fill", "control/other"]  # bottom to top
TILES = ["1×1", "2×2", "4×4", "8×4", "8×8"]
TILE_KEYS = ["1x1", "2x2", "4x4", "8x4", "8x8"]
KIND = {"1x1": "scalar", "2x2": "scalar", "4x4": "wide", "8x4": "wide", "8x8": "wide"}
SHARES = {  # tile: (% of warp instructions in ROLES order, MACs per warp instruction)
    "1x1": ([21.21, 42.63, 30.24, 0.0, 5.92], 1.6967),   # rt-t1x1-b8x4-k8-gl
    "2x2": ([41.58, 41.68, 14.97, 0.0, 1.77], 3.3266),   # rt-t2x2-b8x4-k8-gl
    "4x4": ([70.77, 22.16, 6.28, 0.01, 0.79], 5.6616),   # rt-t4x4-b8x1-k16-gl-wa1-wb4 (the tuned-core GEMM, 60.5 %)
    "8x4": ([44.75, 12.6, 3.33, 36.78, 2.54], 3.5802),   # rt-t8x4-b8x1-k8-gl-wa1-wb4
    "8x8": ([35.93, 5.62, 1.9, 56.12, 0.43], 2.8744),    # rt-t8x8-b8x1-k8-gl-wa1-wb4
}
for key, (sh, mpi) in SHARES.items():
    assert abs(sum(sh) - 100) < 0.05, (key, sum(sh))
    # every FMA runs on all 8 lanes (no divergence), so FMA share x 8 = MACs per warp instruction
    assert abs(sh[0] / 100 * 8 - mpi) < 0.002, (key, sh[0], mpi)
FMA_PCT = [SHARES[k][0][0] for k in TILE_KEYS]
assert [round(v) for v in FMA_PCT] == [21, 42, 71, 45, 36]
# Text claims (mot-work-per-instr): the 4x4 tile has the highest FMA share; 29 % of its instructions perform no MAC;
# 5.7 MACs per warp instruction; at most 71 % of the peak at one instruction per cycle.
assert FMA_PCT.index(max(FMA_PCT)) == 2 and round(100 - max(FMA_PCT)) == 29
assert round(SHARES["4x4"][1], 1) == 5.7 and round(2 * SHARES["4x4"][1] / PEAK * 100) == 71

# ---- register-file reads and words loaded against the thread tile (direct-load kernels, best CTA per tile) --------------
# Not drawn; the text prints these values. T8 tuned-core rows, same kernels as (b); JSON fig1[...].ideal_words_per_mac (= (r+c)/(r*c) [S]; measured global words
# per MAC within 0.5 %) and .gpr_lane_reads_per_mac (acctb3 instrumented SimX). FMA floor 3 [S; measured 3.007, acct].
WORDS = [2.0, 1.0, 0.5, 0.375, 0.25]
GPR_READS = [7.9649, 4.6924, 3.4871, 4.7615, 5.6023]
FMA_FLOOR = 3.0
for key, w in zip(TILE_KEYS, WORDS):
    r, c = (int(v) for v in key.split("x"))
    assert abs((r + c) / (r * c) - w) < 1e-9
assert min(GPR_READS) > FMA_FLOOR and GPR_READS.index(min(GPR_READS)) == 2
assert round(min(GPR_READS), 1) == 3.5
# Text claims (mot-register-budget): r of A + c of B per K step for rc MACs, 2 words per MAC at 1x1 to 0.5 at 4x4 (0.25 at 8x8
# not printed); reads per MAC fall from 8.0 at 1x1 to 3.5 at 4x4 and rise to 4.8 at 8x4 and 5.6 at 8x8, never reaching the floor 3.
assert round(GPR_READS[0], 1) == 8.0 and round(GPR_READS[3], 1) == 4.8 and round(GPR_READS[-1], 1) == 5.6
assert GPR_READS[-1] > GPR_READS[3] > GPR_READS[2]
assert WORDS[0] == 2 and WORDS[2] == 0.5 and WORDS[-1] == 0.25
# Text claims (mot-register-budget): the 32 accumulators of the 8x4 tile [D, r*c] fill the 32 FP registers (4x4: 16); at 8x4
# (rt-t8x4-b8x1-k8-gl-wa1-wb4, the 8x4 bar of (b)) spills and fills take 37 % (36.78) of the warp instructions, and the words loaded
# per MAC (all loads, stack fills included) are 0.79 (T8 0.786) against the ideal 0.375. JSON fig1[...].load_words_per_mac.
LOAD_WORDS_ALL_8X4 = 0.7862
assert 8 * 4 == 32 and 4 * 4 < 32
assert round(SHARES["8x4"][0][3]) == 37 and round(LOAD_WORDS_ALL_8X4, 2) == 0.79 and WORDS[3] == 0.375
# Text claim (mot-tuned-baseline): the tuned core issues an instruction in 85.6 % of the issue-slot cycles, printed 86;
# FPU-credit waits 28 % at the reference, bank waits 36 % at 16 warps and 4 % (3.6) on the tuned core (JSON acct).
ISSUED_TUNED = 85.6
assert round(ISSUED_TUNED) == 86

# ---- optional cross-check against the evidence JSON --------------------------------------------------------
if EVIDENCE.exists():
    ev = json.loads(EVIDENCE.read_text())
    for (label, flop, pct, _), e in zip(CHAIN, ev["chain"]):
        w = e["wide"]
        assert round(w["flop_per_cycle"], 2) == flop and round(w["pct_peak"], 1) == pct, label
    assert [e["config"] for e in ev["chain"]] == ["nt8-w4-iw1-wide", "nt8-w16-iw1-wide", "nt8-w16-iw1-gpr8-wide",
                                                 "nt8-w16-iw1-gpr16-wide"]
    assert round(ev["chain"][-1]["wide"]["pct_peak"], 3) == PCT_TUNED
    assert round(ev["chain"][-1]["wide"]["macs_per_instr"], 3) == MACS_PER_WARP_INSTR
    assert round(ev["chain"][-1]["wide"]["ideal_cap_pct"], 1) == round(IDEAL, 1)
    bind = [e["binding_wide"][0] for e in ev["chain"]]
    assert [b["category"] for b in bind[:3]] == ["credit_fpu", "opc_full", "opc_full"]
    assert [round(b["pct"], 1) for b in bind[:3]] == [28.2, 36.4, 21.8] and round(bind[3]["issued_pct"], 1) == ISSUED_TUNED
    for key, w, g in zip(TILE_KEYS, WORDS, GPR_READS):
        e = ev["fig1"][f"nt8-w16-iw1-gpr16-wide|t{key}|{KIND[key]}"]
        sh, mpi = SHARES[key]
        assert [round(e["shares"][r], 2) for r in ROLES] == sh, key
        assert e["shares"]["shared load/store"] == 0.0, key
        assert round(e["macs_per_warp_instr"], 4) == mpi, key
        assert e["ideal_words_per_mac"] == w and round(e["gpr_lane_reads_per_mac"], 4) == g, key
    e84 = ev["fig1"]["nt8-w16-iw1-gpr16-wide|t8x4|wide"]
    assert round(e84["load_words_per_mac"], 4) == LOAD_WORDS_ALL_8X4 and e84["global_load_words_per_mac"] < 0.376, e84["load_words_per_mac"]
    print("cross-checked against", EVIDENCE)

# ---- style (LazyDP system: luminance ramp, four spines, hatches when the ramp runs out) --------------------
# One column (\columnwidth = 252 pt = 3.5 in), placed at its natural size, so the type sizes below are the printed sizes.
# DejaVu Sans at 7 pt has an x-height (3.8 pt) above that of the 8 pt Times caption (3.6 pt).
GRAY1, GRAY2, GRAY3 = "#E8E8E8", "#BFBFBF", "#808080"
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


# (a) horizontal bars, top to bottom in chain order; short link names, value inside the bar end
LABELS_A = ["Reference", "16 warps", "+8 banks", "+16 banks"]
n = len(CHAIN)
ys = list(range(n))[::-1]
for y, (label, _, pct, _) in zip(ys, CHAIN):
    face = GRAY3 if label.startswith("+ 16") else GRAY2
    ax_a.barh(y, pct, height=0.64, color=face, edgecolor="black", linewidth=0.5, zorder=2)
    # value inside the bar end, so the dashed ideal line never crosses it
    ax_a.text(pct - 1.0, y, f"{pct:.1f}", va="center", ha="right", fontsize=FS, zorder=3)
ax_a.axvline(IDEAL, color="black", ls="--", lw=0.8, zorder=1)
# ideal-SIMT label right of the shortest bar, left of the dashed line (hangs into the second row, past its 45.0 bar end)
ax_a.text(IDEAL - 1.5, ys[0] - 0.2, f"ideal\nSIMT\n{IDEAL:.0f}", va="center", ha="right", fontsize=FS, linespacing=0.95)
ax_a.set_yticks(ys)
ax_a.set_yticklabels(LABELS_A)
ax_a.set_ylim(-0.55, n - 0.45)
ax_a.set_xlim(0, 80)
ax_a.set_xticks([0, 20, 40, 60, 80])
ax_a.set_xlabel("% of lane peak", labelpad=1)
frame(ax_a, "x")
panel_letter("a", 0.0)

# (b) 100 % stacked bars: share of warp instructions by role per thread tile; FMA share printed in the FMA segment
STYLE = {  # role: (face, hatch, legend label); FMA darkest, then the ramp, a hatch where the ramp runs out
    "FMA": ("black", None, "FMA"),
    "global load": (GRAY3, None, "load"),
    "integer/address": (GRAY2, None, "address"),
    "spill/fill": ("white", "xxxx", "spill/fill"),
    "control/other": (GRAY1, None, "control"),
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
ax_b.set_xlabel("thread tile", labelpad=1)
ax_b.set_ylabel("% of instr.", labelpad=1)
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
