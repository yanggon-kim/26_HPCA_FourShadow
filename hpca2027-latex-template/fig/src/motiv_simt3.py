"""Fig. motiv_simt, three-panel version (Section III, Motivation): SIMT-only Vortex, tensor core off, 8 threads per warp.

(a) GEMM 128x128x512 share of the 16 FLOP/cycle lane peak as SIMT limits are removed one at a time (best kernel of
    each link), with the limit that binds after each step and the ideal-SIMT cap (IPC 1) as a dashed line.
(b) Work per instruction: share of warp instructions by role (100 % stacked) against the thread tile, fastest kernel per
    tile on the tuned core (same x-axis and kernels as (c)), FMA share printed in each bar.
(c) Register-file reads: operand words loaded into registers per MAC and GPR lane-reads per MAC against the thread tile,
    with the FMA floor of three reads per MAC.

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

# ---- (c) register-file reads against the thread tile (direct-load kernels, best CTA per tile) --------------
# T8 tuned-core rows, same kernels as (b); JSON fig1[...].ideal_words_per_mac (= (r+c)/(r*c) [S]; measured global words
# per MAC within 0.5 %) and .gpr_lane_reads_per_mac (acctb3 instrumented SimX). FMA floor 3 [S; measured 3.007, acct].
WORDS = [2.0, 1.0, 0.5, 0.375, 0.25]
GPR_READS = [7.9649, 4.6924, 3.4871, 4.7615, 5.6023]
FMA_FLOOR = 3.0
for key, w in zip(TILE_KEYS, WORDS):
    r, c = (int(v) for v in key.split("x"))
    assert abs((r + c) / (r * c) - w) < 1e-9
assert min(GPR_READS) > FMA_FLOOR and GPR_READS.index(min(GPR_READS)) == 2
assert round(min(GPR_READS), 1) == 3.5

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
    assert [round(b["pct"], 1) for b in bind[:3]] == [28.2, 36.4, 21.8] and round(bind[3]["issued_pct"], 1) == 85.6
    for key, w, g in zip(TILE_KEYS, WORDS, GPR_READS):
        e = ev["fig1"][f"nt8-w16-iw1-gpr16-wide|t{key}|{KIND[key]}"]
        sh, mpi = SHARES[key]
        assert [round(e["shares"][r], 2) for r in ROLES] == sh, key
        assert e["shares"]["shared load/store"] == 0.0, key
        assert round(e["macs_per_warp_instr"], 4) == mpi, key
        assert e["ideal_words_per_mac"] == w and round(e["gpr_lane_reads_per_mac"], 4) == g, key
    print("cross-checked against", EVIDENCE)

# ---- style (LazyDP system: luminance ramp, four spines, hatches when the ramp runs out) --------------------
GRAY1, GRAY2, GRAY3 = "#E8E8E8", "#BFBFBF", "#808080"
plt.rcParams.update({
    "font.size": 7,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "axes.linewidth": 0.8,
    "hatch.linewidth": 0.5,
})
FS_SMALL = 6.5

W, H = 7.14, 1.36  # \textwidth = 516 pt
fig = plt.figure(figsize=(W, H))
BOT, TOP = 0.255, 0.95
ax_a = fig.add_axes([0.135, BOT, 0.172, TOP - BOT])
ax_b = fig.add_axes([0.468, BOT, 0.150, TOP - BOT])
ax_c = fig.add_axes([0.808, BOT, 0.184, TOP - BOT])


def panel_letter(letter, x):
    fig.text(x, 0.99, f"({letter})", fontsize=7.5, fontweight="bold", va="top", ha="left")


def frame(ax, grid_axis):
    ax.tick_params(length=2, pad=1.5)
    ax.grid(axis=grid_axis, ls=":", lw=0.5, color=GRAY3, zorder=0)
    ax.set_axisbelow(True)


# (a) horizontal bars, top to bottom in chain order
n = len(CHAIN)
ys = list(range(n))[::-1]
for y, (label, _, pct, _) in zip(ys, CHAIN):
    face = GRAY3 if label.startswith("+ 16") else GRAY2
    ax_a.barh(y, pct, height=0.62, color=face, edgecolor="black", linewidth=0.5, zorder=2)
    # value inside the bar end, so the dashed ideal line never crosses it
    ax_a.text(pct - 0.8, y, f"{pct:.1f}", va="center", ha="right", fontsize=FS_SMALL, zorder=3)
ax_a.axvline(IDEAL, color="black", ls="--", lw=0.8, zorder=1)
ax_a.text(IDEAL - 0.8, ys[0] - 0.3, f"ideal\nSIMT\n{IDEAL:.0f}", va="center", ha="right", fontsize=FS_SMALL,
          linespacing=0.9)
ax_a.set_yticks(ys)
ax_a.set_yticklabels([c[0] for c in CHAIN], fontsize=FS_SMALL)
ax_a.set_ylim(-0.55, n - 0.45)
ax_a.set_xlim(0, 80)
ax_a.set_xticks([0, 20, 40, 60, 80])
ax_a.set_xlabel("% of lane peak", labelpad=1)
frame(ax_a, "x")
ax_r = ax_a.twinx()
ax_r.set_ylim(ax_a.get_ylim())
ax_r.set_yticks(ys)
ax_r.set_yticklabels([c[3] for c in CHAIN], fontsize=FS_SMALL)
ax_r.tick_params(length=2, pad=1.5)
ax_r.set_ylabel("binding limit", labelpad=2, fontsize=FS_SMALL)
panel_letter("a", 0.002)

# (b) 100 % stacked bars: share of warp instructions by role per thread tile; FMA share printed in the FMA segment
STYLE = {  # role: (face, hatch); FMA darkest, then the ramp, a hatch where the ramp runs out
    "FMA": ("black", None),
    "global load": (GRAY3, None),
    "integer/address": (GRAY2, None),
    "spill/fill": ("white", "xxxx"),
    "control/other": (GRAY1, None),
}
xb = list(range(len(TILES)))
for x, key in zip(xb, TILE_KEYS):
    bottom = 0.0
    for role, v in zip(ROLES, SHARES[key][0]):
        if v == 0:
            continue
        face, hatch = STYLE[role]
        ax_b.bar(x, v, 0.68, bottom=bottom, color=face, hatch=hatch, edgecolor="black", linewidth=0.5, zorder=2)
        bottom += v
    fma = SHARES[key][0][0]
    ax_b.text(x, fma / 2, f"{fma:.0f}", ha="center", va="center", fontsize=FS_SMALL, color="white", zorder=3)
ax_b.set_xticks(xb)
ax_b.set_xticklabels(TILES, fontsize=FS_SMALL)
ax_b.set_xlim(-0.5, len(TILES) - 0.5)
ax_b.set_ylim(0, 100)
ax_b.set_yticks([0, 25, 50, 75, 100])
ax_b.set_xlabel("thread tile", labelpad=1)
ax_b.set_ylabel("% of warp\ninstructions", labelpad=1, linespacing=0.9)
frame(ax_b, "y")
handles = [Patch(facecolor=STYLE[r][0], hatch=STYLE[r][1], edgecolor="black", lw=0.5, label=r) for r in ROLES][::-1]
ax_b.legend(handles=handles, loc="center left", bbox_to_anchor=(1.03, 0.5), frameon=False, fontsize=FS_SMALL,
            handlelength=1.3, handleheight=0.9, handletextpad=0.4, labelspacing=0.3, borderaxespad=0.0)
panel_letter("b", 0.392)

# (c) words loaded and GPR reads per MAC against the thread tile, log2 y
xt = list(range(len(TILES)))
ax_c.plot(xt, GPR_READS, color="black", marker="o", ms=3.2, lw=1.0, zorder=3)
ax_c.plot(xt, WORDS, color=GRAY3, marker="s", ms=3.0, lw=1.0, mfc="white", mec=GRAY3, zorder=3)
ax_c.axhline(FMA_FLOOR, color="black", ls="--", lw=0.8, zorder=2)
ax_c.text(4.2, FMA_FLOOR * 0.9, "FMA: 3 reads/MAC", ha="right", va="top", fontsize=FS_SMALL - 0.5)
for x, g in zip(xt, GPR_READS):
    ax_c.text(x, g * 1.17, f"{g:.1f}", ha="center", va="bottom", fontsize=FS_SMALL - 0.5)
for x, w in ((0, WORDS[0]), (4, WORDS[4])):
    ax_c.text(x + (0.18 if x == 0 else -0.18), w * 0.82, f"{w:g}", ha="left" if x == 0 else "right", va="top",
              fontsize=FS_SMALL - 0.5, color="black")
ax_c.text(2.15, 0.62, "words loaded", ha="left", va="bottom", fontsize=FS_SMALL - 0.5, color="black")
ax_c.text(2.0, 10.8, "register reads", ha="center", va="center", fontsize=FS_SMALL - 0.5)
ax_c.set_yscale("log", base=2)
ax_c.set_ylim(0.125, 16)
ax_c.set_yticks([0.25, 1, 4, 16])
ax_c.set_yticklabels(["0.25", "1", "4", "16"])
ax_c.minorticks_off()
ax_c.set_xticks(xt)
ax_c.set_xticklabels(TILES, fontsize=FS_SMALL)
ax_c.set_xlim(-0.35, len(TILES) - 0.65)
ax_c.set_xlabel("thread tile", labelpad=1)
ax_c.set_ylabel("per MAC", labelpad=1)
frame(ax_c, "y")
panel_letter("c", 0.752)

fig.savefig(OUT)
print(f"wrote {OUT}")
