"""Fig. wg_nt (Section VII-A1): warp-group MMA throughput per thread against threads per warp, FourShadow alone.

Back-to-back FP16 warp-group MMAs at (IW-4, NW-4), FEDP 1K, stream kernel; dense MACs per cycle divided by the
IW x NT threads of the warpgroup, one line per operand-staging mode (SS solid, RS dashed) and accumulator count NRC.
This is panel (a) of the earlier two-panel figure fig/paper_q2_nt_iw.pdf (part4 scripts/paper_h100.py figure_q2) with the
same values and series, redrawn as one panel without the NVIDIA design-point marker.

Values are hard-coded [measured slopes, derived per-thread rate] from Part 4 (read-only, part4-owner):
  00_doc/vortex-wgdxa2k/results/paper_numbers.json -> h100_bfix.q2.per_lane.<mode>_nrc<NRC>_nt<NT>.value
  (source file results/h100_numbers_extra_bfix.json -> table, config wg-w4-iw4, fedp 1K, kernel stream,
   dense.macs_per_cycle_per_lane; run ids h100-wgsp-grid-wg-w4-iw4-nt{8,32}-bfix20261004 and
   h100-x-nt-wg-w4-iw4-nt16-dense-stream-bfix20261004).
If the JSON is reachable, the script cross-checks every hard-coded value against it.

Run from the paper repo root:
    python3 hpca2027-latex-template/fig/src/wg_nt.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator

OUT = Path(__file__).parents[1] / "wg_nt.pdf"
EVIDENCE = Path("/home/yanggon/00_sparse/01_ISPASS/00_doc/vortex-wgdxa2k/results/paper_numbers.json")

NTS = (8, 16, 32)
# (mode, NRC) -> MACs per cycle per thread at NT 8, 16, 32 (copied from paper_numbers.json h100_bfix.q2.per_lane)
PER_LANE = {
    ("ss", 32): (2.226086956521739, 3.4829931972789114, 3.1411042944785277),
    ("ss", 16): (1.6, 2.56, 2.206896551724138),
    ("ss", 8): (0.9142857142857143, 1.5238095238095237, 1.28),
    ("rs", 16): (1.6842105263157894, 2.909090909090909, 2.909090909090909),
    ("rs", 8): (1.0158730158730158, 1.855072463768116, 1.855072463768116),
}

# printed in the text (VII-A1): 3.48 vs 3.14 at SS NRC 32; 16 threads 11-19 % ahead of 32 in SS; level in RS
assert f"{PER_LANE[('ss', 32)][1]:.2f}" == "3.48" and f"{PER_LANE[('ss', 32)][2]:.2f}" == "3.14"
ahead = [PER_LANE[("ss", n)][1] / PER_LANE[("ss", n)][2] - 1 for n in (8, 16, 32)]
assert round(min(ahead) * 100) == 11 and round(max(ahead) * 100) == 19, ahead
for n in (8, 16):
    assert PER_LANE[("rs", n)][1] == PER_LANE[("rs", n)][2]

if EVIDENCE.exists():
    P = json.loads(EVIDENCE.read_text())["h100_bfix"]["q2"]["per_lane"]
    for (mode, nrc), ys in PER_LANE.items():
        for nt, y in zip(NTS, ys):
            v = P[f"{mode}_nrc{nrc}_nt{nt}"]["value"]
            assert abs(v - y) < 1e-12, (mode, nrc, nt, v, y)
    print(f"cross-checked {sum(len(v) for v in PER_LANE.values())} values against {EVIDENCE}")
else:
    print(f"evidence JSON not reachable ({EVIDENCE}); hard-coded values used unchecked")

# house style (architecture-paper-writing 02 section 3): four black spines, dotted horizontal grid, FourShadow series in
# the red accent, SS solid with circles, RS dashed with squares, marker fill = NRC (white 8, light 16, full 32)
BLACK, G3 = "#000000", "#808080"
OURS, OURS_FILL = "#E03127", "#F7B0A0"
FILL = {8: "white", 16: OURS_FILL, 32: OURS}
LABEL_DY = {("ss", 32): 0.07, ("rs", 16): -0.07, ("ss", 16): 0.04, ("rs", 8): -0.04}  # end labels of near-equal series

rc = {"font.size": 7.5, "axes.labelsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7, "pdf.fonttype": 42,
      "ps.fonttype": 42, "font.family": "DejaVu Sans", "axes.linewidth": 0.8, "xtick.major.width": 0.6,
      "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5}
with plt.rc_context(rc):
    fig, ax = plt.subplots(figsize=(3.4, 1.45), facecolor="white")
    ax.set_facecolor("white")
    for s in ax.spines.values():
        s.set_visible(True); s.set_color(BLACK); s.set_linewidth(0.8)
    ax.yaxis.grid(True, linestyle=":", linewidth=0.5, color=G3); ax.set_axisbelow(True)
    x = [0, 1, 2]
    for (mode, nrc), y in PER_LANE.items():
        ax.plot(x, y, color=OURS, linewidth=1.0, linestyle="-" if mode == "ss" else (0, (3, 1.5)),
                marker="o" if mode == "ss" else "s", markersize=3.4, markerfacecolor=FILL[nrc],
                markeredgewidth=0.8, zorder=3)
        ax.text(2.1, y[-1] + LABEL_DY.get((mode, nrc), 0.0), f"{mode.upper()}, NRC {nrc}", fontsize=7,
                va="center", ha="left", color=BLACK)
    ax.set_xticks(x); ax.set_xticklabels([str(t) for t in NTS]); ax.set_xlim(-0.2, 2.75)
    ax.set_ylim(0.6, 3.75); ax.yaxis.set_major_locator(FixedLocator([1.0, 1.5, 2.0, 2.5, 3.0, 3.5]))
    ax.set_xlabel("Threads per warp", labelpad=1); ax.set_ylabel("MAC/cycle per thread", labelpad=2)
    fig.subplots_adjust(left=0.115, right=0.99, top=0.975, bottom=0.215)
    fig.savefig(OUT, facecolor="white")
    plt.close(fig)
print(OUT)
