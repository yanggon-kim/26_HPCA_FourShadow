#!/usr/bin/env python3
"""Column-width WGMMA figure: (a) the warpgroup datapath, (b) synchronous vs. asynchronous WGMMA over time.

An abstracted model of the perf/wgmma design (vortex docs/designs/tensor_core_wgmma_engine.md, sections 3.4-3.5
and 4.13, TCU_ASYNC_ENABLE): one tensor block and one A buffer per issue slot, one shared B buffer that broadcasts,
a turn gate that grants one warpgroup at a time and fires its blocks together (gang fire), and the
WG_ARRIVE / async WGMMA / WG_WAIT sequence with which two warpgroups of a CTA alternate on the tensor core (ping-pong)
while DXA copies the next tiles. The streaming tile buffers (TCU_STREAM_ENABLE) are not drawn: the evaluated
kernel does not enable them.

Emits wgmma_operation.drawio (editable), wgmma_operation.pdf and wgmma_operation.svg next to this script from one
scene description. Coordinates are in points; the page is one IEEE column (250 pt).
"""
import xml.sax.saxutils as sx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon

W, H = 250, 231

C = {  # fill, stroke, text: the palette of Fig. 3 (fourshadow_uarch_v3)
    "logic":   ("#fad6ab", "#b46504", "#000000"),   # tensor blocks, WGMMA: the FEDP array's orange
    "buffer":  ("#ffffff", "#000000", "#000000"),   # tile buffers, tiles: white boxes, black outline
    "reg":     ("#ffffff", "#000000", "#000000"),
    "control": ("#cce4ff", "#2a5ea7", "#000000"),   # DXA, turn gate, copies: the metadata AGU's blue
    "mark":    ("#000000", "#000000", "#ffffff"),   # WG_ARRIVE / WG_WAIT: the black metadata bits
    "plain":   ("#ffffff", "#000000", "#000000"),
    "idle":    ("#e7e7e7", "#808080", "#4d4d4d"),   # waiting: the core's grey
    "panel":   ("#ffffff", "#000000", "#000000"),
    "smem":    ("#e7e7e7", "#000000", "#000000"),   # shared memory: grey like the core
    "subsys":  ("#cfe2f2", "#2a5ea7", "#000000"),   # tile-buffer subsystem: light blue container
}

boxes, texts, edges, clocks = [], [], [], []


def attr(s):
    return sx.escape(s, {'"': "&quot;"})


def box(x, y, w, h, text="", kind="plain", fs=6.5, bold=True, stroke_w=0.8, color=None, text_dy=0.0, text_dx=0.0):
    boxes.append(dict(x=x, y=y, w=w, h=h, text=text, kind=kind, fs=fs, bold=bold, sw=stroke_w,
                      color=color or C[kind][2], dy=text_dy, dx=text_dx))


def label(x, y, text, fs=6.5, bold=True, align="left", color="#000000"):
    texts.append(dict(x=x, y=y, text=text, fs=fs, bold=bold, align=align, color=color))


def clock(x_left, y, w=4.0, h=6.0):
    """Register clock pin: a triangle on the box's left edge, centred at y, pointing in."""
    clocks.append(dict(x=x_left, y=y, w=w, h=h))


def edge(pts, arrow=True, dashed=False, color="#222222", width=0.8):
    edges.append(dict(pts=pts, arrow=arrow, dashed=dashed, color=color, width=width))


# ------------------------------------------------------------ (a) datapath
PA_H = 140
box(2, 2, W - 4, PA_H, kind="panel", stroke_w=0.6)
label(5, 5, "(a) Warpgroup Datapath, Issue Width 4", fs=7, bold=True)

CW, GAP = 45, 2.0                               # one column per tensor block, then the B column
AX = [5 + (CW + GAP) * b for b in range(4)]
BX = AX[3] + CW + 4
BW = W - 5 - BX
AC = [x + CW / 2 for x in AX]
BC = BX + BW / 2

box(W - 5 - 90, 4, 90, 10, "DXA Copies from DRAM", kind="control", fs=6.3)
y_sm = 21
box(3.5, y_sm, W - 7, 30, kind="smem", stroke_w=0.7)
label(6, y_sm + 2, "Shared Memory", fs=6.5, bold=True)
edge([(BC, 14), (BC, y_sm)])
y_t = y_sm + 13
for b in range(4):
    box(AX[b], y_t, CW, 13, f"A: Warp {b}", kind="buffer", fs=6.5)
box(BX, y_t, BW, 13, "B: All Warps", kind="buffer", fs=6.5)

y_buf = y_sm + 41
box(3.5, y_buf - 3, W - 7, 19, kind="subsys", stroke_w=0.8)   # Warp-Group Tile Buffer Subsystem
for b in range(4):
    edge([(AC[b], y_t + 13), (AC[b], y_buf)])
    box(AX[b], y_buf, CW, 13, f"A Buf {b}", kind="buffer", fs=6.5)
edge([(BC, y_t + 13), (BC, y_buf)])
box(BX, y_buf, BW, 13, "B Buf (Shared)", kind="buffer", fs=6.0)

y_tb = y_buf + 31
y_bc = y_tb - 11                                # B broadcast bus
edge([(BC, y_buf + 13), (BC, y_bc), (AX[0] + CW - 9, y_bc)], arrow=False, dashed=True, color="#000000")
for b in range(4):
    edge([(AX[b] + 12, y_buf + 13), (AX[b] + 12, y_tb)])
    edge([(AX[b] + CW - 9, y_bc), (AX[b] + CW - 9, y_tb)], dashed=True, color="#000000")
    box(AX[b], y_tb, CW, 20, f"Tensor Core {b}\nWarp {b}", kind="logic", fs=6.3)
label(BC, y_bc + 1.5, "B Broadcast", fs=6.3, align="center")
box(BX, y_tb, BW, 20, "Turn Gate\nGang Fire", kind="control", fs=6.5)
edge([(BX, y_tb + 10), (AX[3] + CW, y_tb + 10)])

y_acc = y_tb + 28
for b in range(4):
    edge([(AC[b], y_tb + 20), (AC[b], y_acc)])
    box(AX[b], y_acc, CW, 14, f"Warp {b} Acc.", kind="reg", fs=6.5, text_dx=2.0)
    clock(AX[b], y_acc + 7, w=3.5, h=5.5)
label(BX + 1, y_acc - 0.5, "Accumulators", fs=6.3)
label(BX + 1, y_acc + 7, "(Register File)", fs=6.3)

# ------------------------------------------------------------ (b) timeline
PB = PA_H + 5
box(2, PB, W - 4, H - PB - 2, kind="panel", stroke_w=0.6)
label(5, PB + 3, "(b) Synchronous vs. Asynchronous WGMMA over Time", fs=7, bold=True)

X0, RH = 47, 11                                  # timeline origin, row height; t in [0, 196] -> x = X0 + t


def seg(row_y, t0, t1, text, kind, fs=6.0):
    box(X0 + t0, row_y, t1 - t0, RH, text, kind=kind, fs=fs, stroke_w=0.6,
        color=None)


T_END = W - 6 - X0
rows = {"Sync WG": PB + 15, "Async WG 0": PB + 33, "Async WG 1": PB + 47, "DXA": PB + 61}
for name, y in rows.items():
    label(5, y + 2.5, name, fs=6.5)

MMA = 44
y = rows["Sync WG"]                              # copy and barrier, then WGMMA, never overlapped
seg(y, 0, 42, "Wait for Copy", "idle")
seg(y, 42, 42 + MMA, "WGMMA", "logic")
seg(y, 86, 128, "Wait for Copy", "idle")
seg(y, 128, 128 + MMA, "WGMMA", "logic")
seg(y, 172, T_END, "", "idle")

# ping-pong: WG 0 and WG 1 alternate WGMMA batches back to back
y0, y1 = rows["Async WG 0"], rows["Async WG 1"]
seg(y0, 0, 6, "A", "mark")
seg(y0, 6, 50, "WGMMA", "logic")
seg(y0, 50, 56, "W", "mark")
seg(y0, 56, 88, "Epilogue", "plain")
seg(y0, 88, 94, "A", "mark")
seg(y0, 94, 138, "WGMMA", "logic")
seg(y0, 138, 144, "W", "mark")
seg(y0, 144, 176, "Epilogue", "plain")
seg(y0, 176, 182, "A", "mark")
seg(y0, 182, T_END, "", "logic")

seg(y1, 0, 6, "A", "mark")
seg(y1, 6, 50, "Wait for Turn", "idle")
seg(y1, 50, 94, "WGMMA", "logic")
seg(y1, 94, 100, "W", "mark")
seg(y1, 100, 132, "Epilogue", "plain")
seg(y1, 132, 138, "A", "mark")
seg(y1, 138, 182, "WGMMA", "logic")
seg(y1, 182, 188, "W", "mark")
seg(y1, 188, T_END, "", "plain")

y = rows["DXA"]
for t0, t1 in [(0, 50), (50, 94), (94, 138), (138, 182)]:
    seg(y, t0, t1, "Copy Next Tiles", "control", fs=5.6)
seg(y, 182, T_END, "", "control")

y_leg = rows["DXA"] + RH + 4
label(5, y_leg, "A: WG_ARRIVE    W: WG_WAIT", fs=6.5)
edge([(W - 52, y_leg + 3.5), (W - 8, y_leg + 3.5)], width=0.7)
label(W - 54, y_leg, "Time", fs=6.5, align="right")

# ------------------------------------------------------------- draw.io out


def drawio():
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    n = 2
    for b in boxes:
        fill, stroke, _ = C[b["kind"]]
        html = sx.escape(b["text"]).replace("\n", "<br>")
        if b["bold"]:
            html = f"<b>{html}</b>"
        html = f'<font style="font-size: {b["fs"]}px">{html}</font>'
        style = (f"rounded=0;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
                 f"strokeWidth={b['sw']};fontFamily=Helvetica;fontSize={b['fs']};fontColor={b['color']};"
                 f"align=center;verticalAlign={'top' if b['kind'] in ('panel', 'smem', 'subsys') else 'middle'};spacing=0;")
        cells.append(f'<mxCell id="{n}" value="{attr(html)}" style="{style}" vertex="1" parent="1">'
                     f'<mxGeometry x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" as="geometry"/></mxCell>')
        n += 1
    for t in texts:
        html = sx.escape(t["text"])
        if t["bold"]:
            html = f"<b>{html}</b>"
        w = max(20, int(len(t["text"]) * t["fs"] * 0.55))
        x = t["x"] - {"left": 0, "right": w, "center": w / 2}[t["align"]]
        style = (f"text;html=1;strokeColor=none;fillColor=none;align={t['align']};verticalAlign=top;"
                 f"whiteSpace=nowrap;fontFamily=Helvetica;fontSize={t['fs']};fontColor={t['color']};spacing=0;")
        cells.append(f'<mxCell id="{n}" value="{attr(html)}" style="{style}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{t["y"] - 1}" width="{w}" height="{t["fs"] + 3}" as="geometry"/></mxCell>')
        n += 1
    for k in clocks:
        style = "triangle;direction=east;html=1;fillColor=#ffffff;strokeColor=#000000;strokeWidth=0.7;"
        cells.append(f'<mxCell id="{n}" value="" style="{style}" vertex="1" parent="1">'
                     f'<mxGeometry x="{k["x"]}" y="{k["y"] - k["h"] / 2}" width="{k["w"]}" height="{k["h"]}" '
                     f'as="geometry"/></mxCell>')
        n += 1
    for e in edges:
        pts = e["pts"]
        style = (f"edgeStyle=none;html=1;strokeColor={e['color']};strokeWidth={e['width']};"
                 f"endArrow={'block' if e['arrow'] else 'none'};endFill=1;endSize=3;"
                 f"{'dashed=1;' if e['dashed'] else ''}")
        mid = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts[1:-1])
        cells.append(f'<mxCell id="{n}" style="{style}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                     f'<mxPoint x="{pts[0][0]}" y="{pts[0][1]}" as="sourcePoint"/>'
                     f'<mxPoint x="{pts[-1][0]}" y="{pts[-1][1]}" as="targetPoint"/>'
                     f'<Array as="points">{mid}</Array></mxGeometry></mxCell>')
        n += 1
    body = "\n".join(cells)
    return (f'<mxfile host="Electron" type="device"><diagram id="wgmma-col" name="WGMMA column">'
            f'<mxGraphModel dx="{W}" dy="{H}" grid="1" gridSize="1" guides="1" tooltips="1" connect="1" arrows="1" '
            f'fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0"><root>\n{body}\n'
            f'</root></mxGraphModel></diagram></mxfile>\n')


# ------------------------------------------------------------- matplotlib


def render(path_pdf, path_svg):
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Nimbus Sans", "Nimbus Sans L", "Arial", "Liberation Sans", "DejaVu Sans"],
        "pdf.fonttype": 42, "svg.fonttype": "none",
    })
    fig = plt.figure(figsize=(W / 72, H / 72))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    for b in boxes:
        fill, stroke, _ = C[b["kind"]]
        ax.add_patch(Rectangle((b["x"], b["y"]), b["w"], b["h"], facecolor=fill, edgecolor=stroke,
                               linewidth=b["sw"], zorder={"panel": 0, "smem": 1, "subsys": 1}.get(b["kind"], 2)))
        if b["text"]:
            ax.text(b["x"] + b["w"] / 2 + b["dx"], b["y"] + b["h"] / 2 + b["dy"], b["text"], fontsize=b["fs"], color=b["color"],
                    ha="center", va="center", fontweight="bold" if b["bold"] else "normal",
                    linespacing=1.15, zorder=4)
    for k in clocks:
        ax.add_patch(Polygon([(k["x"], k["y"] - k["h"] / 2), (k["x"], k["y"] + k["h"] / 2), (k["x"] + k["w"], k["y"])],
                             closed=True, facecolor="white", edgecolor="black", linewidth=0.7, zorder=5))
    for t in texts:
        ax.text(t["x"], t["y"], t["text"], fontsize=t["fs"], ha=t["align"], va="top", color=t["color"],
                fontweight="bold" if t["bold"] else "normal", zorder=4)
    for e in edges:
        pts = e["pts"]
        ls = (0, (2, 1.5)) if e["dashed"] else "-"
        for (x1, y1), (x2, y2) in zip(pts[:-2], pts[1:-1]):
            ax.plot([x1, x2], [y1, y2], color=e["color"], linewidth=e["width"], linestyle=ls, zorder=3,
                    solid_capstyle="butt")
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        if e["arrow"]:
            ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=5,
                                         color=e["color"], linewidth=e["width"], linestyle=ls,
                                         shrinkA=0, shrinkB=0, zorder=3))
        else:
            ax.plot([x1, x2], [y1, y2], color=e["color"], linewidth=e["width"], linestyle=ls, zorder=3)
    fig.savefig(path_pdf)
    fig.savefig(path_svg)


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "wgmma_operation.drawio"), "w") as f:
        f.write(drawio())
    render(os.path.join(here, "wgmma_operation.pdf"), os.path.join(here, "wgmma_operation.svg"))
    print(f"min font {min([b['fs'] for b in boxes if b['text']] + [t['fs'] for t in texts])} pt, page {W}x{H} pt")
