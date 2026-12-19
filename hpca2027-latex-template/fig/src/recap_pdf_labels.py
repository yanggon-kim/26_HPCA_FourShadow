"""Re-letter label spans of a figure PDF in place: remove the span's glyphs (no graphics touched) and redraw the new
string at the same baseline, size, colour and angle. align: 'l' keeps the start, 'c' keeps the centre."""
import math, sys, pymupdf
FONTS = {"regular": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
         "bold": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"}

def recap(src, dst, repl):
    doc = pymupdf.open(src); page = doc[0]
    todo = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["text"] in repl:
                    todo.append((s, l["dir"]))
    found = {s["text"] for s, _ in todo}
    assert found == set(repl), set(repl) - found
    for s, _ in todo:
        r = pymupdf.Rect(s["bbox"]); page.add_redact_annot(r + (0.3, 0.3, -0.3, -0.3))
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    for s, d in todo:
        new, align = repl[s["text"]]
        kind = "bold" if "Bold" in s["font"] else "regular"
        font = pymupdf.Font(fontfile=FONTS[kind]); fs = s["size"]
        shift = (font.text_length(new, fs) - font.text_length(s["text"], fs)) / 2 if align == "c" else 0.0
        o = pymupdf.Point(s["origin"]) - pymupdf.Point(d) * shift
        ang = -math.degrees(math.atan2(d[1], d[0]))          # PyMuPDF dir is y-down; morph angle is counter-clockwise
        c = s["color"]; rgb = ((c >> 16) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255)
        page.insert_text(o, new, fontsize=fs, fontname="F" + kind, fontfile=FONTS[kind], color=rgb,
                         morph=(o, pymupdf.Matrix(ang)) if ang else None)
    doc.save(dst, garbage=3, deflate=True)
