#!/usr/bin/env python3
"""Build the treeio / tidytree / ggtree overview diagram.

Outputs:
  img/treeio-diagram.svg     vector figure for HTML / Markdown
  img/treeio-diagram.drawio  editable source for diagrams.net / draw.io

The SVG is rendered to PNG/PDF by tools/build-treeio-diagram.sh
(rsvg-convert), so both the editable source and the book assets come
from this single layout spec.
"""

from __future__ import annotations

import html
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "img"

ARIAL = "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf"
ARIAL_BOLD = "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf"

# ---------------------------------------------------------------------------
# palette
# ---------------------------------------------------------------------------
INK = "#1F2A33"
ARROW = "#5C6773"

STYLE = {
    "input": dict(fill="#dae8fc", stroke="#6c8ebf", title="#1f446b",
                  sub_fill="#eef5fd", sub_stroke="#9dbde0"),
    "tidy": dict(fill="#d5e8d4", stroke="#82b366", title="#2f5a22",
                 sub_fill="#eef6ed", sub_stroke="#a9cf99"),
    "output": dict(fill="#dae8fc", stroke="#6c8ebf", title="#1f446b",
                   sub_fill="#eef5fd", sub_stroke="#9dbde0"),
    "ggtree": dict(fill="#fff2cc", stroke="#d6b656", title="#7a5200",
                   sub_fill="#fff9e6", sub_stroke="#e6cf8b"),
    "extra": dict(fill="#e1d5e7", stroke="#9673a6", title="#432c6c",
                  sub_fill="#f1eaf5", sub_stroke="#b9a3c7"),
    "neutral": dict(fill="#f7f7f7", stroke="#b3b3b3", title="#444444",
                    sub_fill="#ffffff", sub_stroke="#cccccc"),
    "treedata": dict(fill="#d5e8d4", stroke="#82b366", title="#2f5a22",
                     sub_fill="#eef6ed", sub_stroke="#a9cf99"),
    "phylo": dict(fill="#eef6ed", stroke="#82b366", title="#2f5a22",
                  sub_fill="#eef6ed", sub_stroke="#a9cf99"),
}

# Shared semantic legend (same labels and colours as the other book diagrams)
LEGEND = [
    ("input", "Data / file I/O"),
    ("tidy", "Tree object / data model"),
    ("ggtree", "ggtree / visualization"),
    ("extra", "Extension / specialized view"),
    ("neutral", "External R ecosystem"),
]

# ---------------------------------------------------------------------------
# layout spec
# ---------------------------------------------------------------------------
# Every box: id, x, y, w, h, style key, title, lines, optional title/body size,
# optional first-line offset and line height.
BOXES = []


def box(in_id, x, y, w, h, style, title, lines, **kw):
    d = dict(id=in_id, x=x, y=y, w=w, h=h, style=style, title=title,
             lines=list(lines))
    d.update(kw)
    BOXES.append(d)
    return d


# ---- Input panel ----------------------------------------------------------
box("panel_input", 20, 20, 330, 920, "input",
    "Input formats — treeio::read.*()", [], panel=True)
box("box_input_tree", 36, 66, 298, 250, "input", "Tree & sequence files", [
    "Newick, NEXUS",
    "NHX (PHYLDOG, RevBayes)",
    "phyloXML",
    "Phylip (MSA + tree)",
    "jtree (JSON)",
    "jplace (EPA / pplacer)",
    "BEAST-style Newick",
    "eNewick (→ tidynetwork)",
    "TreeQZA (QIIME 2)",
    "FASTA (sequences)",
], sub=True, line_start=50, line_h=20)

box("box_input_software", 36, 330, 298, 386, "input",
    "Software outputs (tree + analysis)", [
        "ASTRAL",
        "BaseML / CodeML (PAML)",
        "BEAST / BEAST2",
        "EPA",
        "HyPhy",
        "IQ-TREE",
        "MCMCTree",
        "MEGA (NEXUS / tabular)",
        "MrBayes",
        "Nextstrain JSON",
        "PHYLDOG",
        "pplacer",
        "r8s",
        "RAxML",
        "RevBayes",
        "TreeTime",
    ], sub=True, line_start=50, line_h=21)

box("box_input_external", 36, 730, 298, 180, "input",
    "External data (user tables)", [
        "sampling metadata, traits,",
        "taxonomy, clinical and",
        "experimental data, ...",
        "",
        "Attach with full_join()",
        "or the %<+% operator",
    ], sub=True, line_start=50, line_h=20)

# ---- tidytree panel -------------------------------------------------------
box("panel_tidy", 850, 20, 520, 260, "tidy", "tidytree", [], panel=True)
box("box_tidy_data", 866, 66, 488, 88, "tidy",
    "tidy tree data frame (tbl_tree)", [
        "one row per node: node, parent, label, branch.length + data",
        "as_tibble() · full_join() · filter() · mutate() · arrange()",
    ], sub=True, line_start=46, line_h=20)
box("box_tidy_manip", 866, 166, 488, 100, "tidy",
    "tree manipulation and navigation", [
        "tree_subset() · drop.tip() · root() · groupOTU() · groupClade()",
        "MRCA() · ancestor() · child() · offspring() · get.data()",
        "also: tidynetwork (nodes + edges) for phylogenetic networks",
    ], sub=True, line_start=46, line_h=20)

# ---- Output panel ---------------------------------------------------------
box("panel_output", 850, 320, 520, 320, "output",
    "Output — treeio::write.*()", [],
    panel=True)
box("box_output_tree", 866, 372, 488, 78, "output",
    "Tree structure only", [
        "Newick — write.tree()",
        "NEXUS — write.nexus()",
    ], sub=True, line_start=46, line_h=20)
box("box_output_data", 866, 460, 488, 118, "output",
    "Tree with associated data", [
        "BEAST NEXUS — write.beast()",
        "BEAST-style Newick — write.beast.newick()",
        "jtree (JSON) — write.jtree()",
        "jplace (JSON) — write.jplace()",
    ], sub=True, line_start=46, line_h=20)
box("box_output_net", 866, 588, 488, 44, "output", "", [
    "Phylogenetic networks: eNewick — write_enewick() (tidynetwork)",
], sub=True, line_start=27)

# ---- ggtree panel ---------------------------------------------------------
box("panel_ggtree", 850, 670, 520, 340, "ggtree",
    "ggtree & ggtreeExtra", [], panel=True)
box("box_ggtree_plot", 866, 722, 488, 84, "ggtree",
    "ggtree — grammar-of-graphics tree plots", [
        "ggtree(tree) + geom_*() layers: layouts, annotation, facets, scales",
        "geom_tippoint() · geom_tiplab() · geom_hilight() · geom_facet()",
    ], sub=True, line_start=46, line_h=20)
box("box_ggtree_extra", 866, 816, 488, 84, "extra",
    "ggtreeExtra — external data layers", [
        "geom_fruit() · geom_fruit_list() add layers to a ggtree plot",
        "data rings on circular / fan trees; side panels on rectangular trees",
    ], sub=True, line_start=46, line_h=20)
box("box_ggtree_net", 866, 910, 488, 84, "ggtree",
    "Phylogenetic networks", [
        "ggnetwork(tidynetwork) · explicit (eNewick) and split networks",
        "tidynetwork ← read_enewick(), as.tidynetwork(evonet / networx)",
    ], sub=True, line_start=46, line_h=20)

# ---- central objects ------------------------------------------------------
box("node_treedata", 470, 430, 280, 140, "treedata", "treedata (S4)", [
    "phylo + node / branch data",
    "class defined in tidytree",
    "subclass jplace: placements",
], node=True, title_size=19, body_size=13,
    line_start=66, line_h=22)
box("box_treedata_helpers", 475, 590, 240, 70, "treedata",
    "treeio", [
        "merge_tree() · rescale_tree()",
        "as.treedata() / as.phylo()",
    ], sub=True, line_start=36, line_h=17, title_size=13, body_size=11.5)
box("node_phylo", 390, 150, 180, 80, "phylo", "phylo (ape)", [
    "tree structure only",
], node=True, title_size=16, body_size=12, line_start=52)

box("box_other", 390, 740, 340, 200, "neutral", "Other tree objects", [
    "multiPhylo (ape)",
    "phylo4, phylo4d (phylobase)",
    "phylog (ade4) · phyloseq",
    "obkData (OutbreakTools)",
    "hclust, dendrogram (stats)",
    "pvclust · igraph · dendro · pml",
], other=True, subtitle="convert with as.treedata() / as.phylo()",
    line_start=78, line_h=19.5, title_size=15, body_size=12)

# ---------------------------------------------------------------------------
# arrows: id, source box id, target box id, SVG path, drawio ports/waypoints
# ---------------------------------------------------------------------------
ARROWS = [
    dict(id="e_tree_phylo", src="box_input_tree", dst="node_phylo",
         path="M 334 190 L 390 190",
         exit=(1, (190 - 66) / 250), entry=(0, 0.5),
         waypoints=[], both=False),
    dict(id="e_tree_tdata", src="box_input_tree", dst="node_treedata",
         path="M 334 280 C 400 280 400 465 470 465",
         exit=(1, (280 - 66) / 250), entry=(0, (465 - 430) / 140),
         waypoints=[(400, 280), (400, 465)], both=False),
    dict(id="e_soft_tdata", src="box_input_software", dst="node_treedata",
         path="M 334 520 C 400 520 400 500 470 500",
         exit=(1, (520 - 330) / 386), entry=(0, (500 - 430) / 140),
         waypoints=[(400, 520), (400, 500)], both=False),
    dict(id="e_ext_tdata", src="box_input_external", dst="node_treedata",
         path="M 334 800 C 400 800 400 540 470 540",
         exit=(1, (800 - 730) / 180), entry=(0, (540 - 430) / 140),
         waypoints=[(360, 800), (360, 540)], both=False),
    dict(id="e_phylo_tdata", src="node_phylo", dst="node_treedata",
         path="M 480 230 C 480 330 540 330 540 430",
         exit=(0.5, 1), entry=(0.25, 0),
         waypoints=[(480, 330), (540, 330)], both=True),
    dict(id="e_tdata_tidy", src="node_treedata", dst="panel_tidy",
         path="M 750 450 C 800 450 800 240 850 240",
         exit=(1, (450 - 430) / 140), entry=(0, (240 - 20) / 260),
         waypoints=[(800, 450), (800, 240)], both=True),
    dict(id="e_tdata_output", src="node_treedata", dst="panel_output",
         path="M 750 500 L 850 500",
         exit=(1, (500 - 430) / 140), entry=(0, (500 - 320) / 320),
         waypoints=[], both=False),
    dict(id="e_tdata_ggtree", src="node_treedata", dst="panel_ggtree",
         path="M 720 570 C 800 570 800 760 850 760",
         exit=((720 - 470) / 280, 1), entry=(0, (760 - 670) / 340),
         waypoints=[(800, 570), (800, 760)], both=False),
    dict(id="e_other_ggtree", src="box_other", dst="panel_ggtree",
         path="M 730 850 L 850 850",
         exit=(1, (850 - 740) / 200), entry=(0, (850 - 670) / 340),
         waypoints=[], both=False),
]

# label cells placed on top of arrows: id, cx, cy, text lines, font size
LABELS = [
    dict(id="lbl_phylo_tdata", cx=510, cy=318,
         lines=["as.treedata() / as.phylo()"], size=11.5),
    dict(id="lbl_model_tidy", cx=795, cy=345,
         lines=["as_tibble()", "as.treedata()"], size=11.5),
    dict(id="lbl_write", cx=800, cy=486,
         lines=["write.*()"], size=11.5),
]
FREE_TEXT = []

# ---------------------------------------------------------------------------
# text metric checks
# ---------------------------------------------------------------------------
_font_cache = {}


def _font(bold, size):
    key = (bold, int(round(size * 4)))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(ARIAL_BOLD if bold else ARIAL,
                                             int(round(size * 4)))
    return _font_cache[key]


def text_width(s, size, bold=False):
    f = _font(bold, size)
    return f.getlength(s) / 4.0


def check_fit():
    problems = []
    for b in BOXES:
        if b.get("panel"):
            w = text_width(b["title"], 17, bold=True)
            if w > b["w"] - 32:
                problems.append(
                    f"{b['id']} panel title too wide: {w:.1f} > {b['w'] - 32}")
            continue
        margin = 14 if b.get("sub") else 16
        avail = b["w"] - 2 * margin
        tsize = b.get("title_size", 14 if b.get("sub") else 16)
        if b["title"]:
            w = text_width(b["title"], tsize, bold=True)
            if w > avail:
                problems.append(f"{b['id']} title too wide: {w:.1f} > {avail}")
        bsize = b.get("body_size", 12 if b.get("sub") else 13)
        for line in b["lines"]:
            if not line:
                continue
            w = text_width(line, bsize, bold=False)
            if w > avail:
                problems.append(
                    f"{b['id']} line too wide ({w:.1f} > {avail}): {line!r}")
    for lab in LABELS:
        w = max(text_width(t, lab["size"]) for t in lab["lines"])
        lh = lab["size"] + 6
        h = len(lab["lines"]) * lh + 4
        x0 = lab["cx"] - w / 2 - 5
        x1 = lab["cx"] + w / 2 + 5
        y0 = lab["cy"] - h / 2
        y1 = lab["cy"] + h / 2
        lab["w"], lab["h"] = w + 10, h
        # keep labels out of the right-hand panels (start at x=850)
        if x1 > 848 and y1 > 320 and y0 < 1010:
            problems.append(
                f"{lab['id']} label reaches x={x1:.1f} (right panel starts 850)")
    return problems


# ---------------------------------------------------------------------------
# SVG output
# ---------------------------------------------------------------------------
def esc(s):
    return html.escape(s, quote=True)


def svg_text(x, y, s, size=13, bold=False, fill=INK, anchor="start",
             italic=False):
    style = []
    if bold:
        style.append('font-weight="bold"')
    if italic:
        style.append('font-style="italic"')
    attrs = " ".join(style)
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}" {attrs}>{esc(s)}</text>')


def svg_box(b):
    st = STYLE[b["style"]]
    out = []
    x, y, w, h = b["x"], b["y"], b["w"], b["h"]
    if b.get("panel"):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" ry="12" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.6"/>')
        out.append(svg_text(x + 16, y + 27, b["title"], 17, True, st["title"]))
        out.append(
            f'<line x1="{x + 14}" y1="{y + 38}" x2="{x + w - 14}" '
            f'y2="{y + 38}" stroke="{st["stroke"]}" stroke-opacity="0.35" '
            f'stroke-width="1"/>')
        return "\n".join(out)

    if b.get("node"):
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" ry="16" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="2"/>')
        cx = x + w / 2
        tsize = b.get("title_size", 16)
        out.append(svg_text(cx, y + 36, b["title"], tsize, True, st["title"],
                            anchor="middle"))
        bsize = b.get("body_size", 12)
        start = y + b.get("line_start", 60)
        lh = b.get("line_h", 20)
        for i, line in enumerate(b["lines"]):
            out.append(svg_text(cx, start + i * lh, line, bsize, False, INK,
                                anchor="middle"))
        return "\n".join(out)

    # subbox / other box
    sub_fill = st.get("sub_fill", st["fill"]) if b.get("sub") else st["fill"]
    sub_stroke = (st.get("sub_stroke", st["stroke"]) if b.get("sub")
                  else st["stroke"])
    out.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" ry="8" '
        f'fill="{sub_fill}" stroke="{sub_stroke}" stroke-width="1.2"/>')
    tsize = b.get("title_size", 14 if b.get("sub") else 15)
    if b["title"]:
        out.append(svg_text(x + 12, y + 23, b["title"], tsize, True,
                            st["title"]))
    if b.get("other"):
        out.append(
            f'<line x1="{x + 10}" y1="{y + 32}" x2="{x + w - 10}" '
            f'y2="{y + 32}" stroke="{sub_stroke}" stroke-opacity="0.6" '
            f'stroke-width="1"/>')
        out.append(svg_text(x + 12, y + 50, b["subtitle"], 11.5, False,
                            "#555555", italic=True))
    bsize = b.get("body_size", 13 if b.get("sub") else 12)
    start = y + b.get("line_start", 46)
    lh = b.get("line_h", 20)
    for i, line in enumerate(b["lines"]):
        if line:
            out.append(svg_text(x + 12, start + i * lh, line, bsize, False,
                                INK))
    return "\n".join(out)


def build_svg():
    W, H = 1400, 1090
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif">',
        '<rect width="100%" height="100%" fill="#FFFFFF"/>',
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{ARROW}"/></marker></defs>',
    ]
    # panels first, then subboxes, then nodes
    for b in BOXES:
        parts.append(svg_box(b))
    # arrows
    for a in ARROWS:
        mk = ' marker-start="url(#arrow)"' if a["both"] else ""
        parts.append(
            f'<path d="{a["path"]}" fill="none" stroke="{ARROW}" '
            f'stroke-width="1.7" stroke-linecap="round"{mk} '
            f'marker-end="url(#arrow)"/>')
    # labels
    for lab in LABELS:
        w, h = lab["w"], lab["h"]
        x0, y0 = lab["cx"] - w / 2, lab["cy"] - h / 2
        parts.append(
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" '
            f'height="{h:.1f}" rx="5" ry="5" fill="#FFFFFF" '
            f'fill-opacity="0.94" stroke="none"/>')
        lh = lab["size"] + 6
        for i, line in enumerate(lab["lines"]):
            baseline = y0 + 3 + (i + 1) * lh - 4
            parts.append(svg_text(lab["cx"], baseline, line, lab["size"],
                                  False, "#3A4650", anchor="middle"))
    for x, y, text, size, anchor, fill, italic in FREE_TEXT:
        parts.append(svg_text(x, y, text, size, False, fill, anchor=anchor,
                              italic=italic))
    # shared legend
    ly = 1058
    parts.append(
        f'<line x1="30" y1="{ly - 12}" x2="{W - 30}" y2="{ly - 12}" '
        f'stroke="#e0e0e0" stroke-width="1"/>')
    parts.append(svg_text(30, ly + 9, "Legend", 11, True, INK))
    xx = 84
    for cat, label in LEGEND:
        st = STYLE[cat]
        parts.append(
            f'<rect x="{xx:.1f}" y="{ly - 1}" width="13" height="13" '
            f'rx="3" ry="3" fill="{st["fill"]}" stroke="{st["stroke"]}" '
            f'stroke-width="1.3"/>')
        parts.append(svg_text(xx + 18, ly + 11, label, 11, False, "#333333"))
        xx += 18 + text_width(label, 11) + 20
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# draw.io output
# ---------------------------------------------------------------------------
def drawio_color(c):
    return c.lstrip("#")


def build_drawio():
    mxfile = ET.Element("mxfile", host="drawio", version="26.0.0")
    diagram = ET.SubElement(mxfile, "diagram", name="treeio-overview")
    model = ET.SubElement(diagram, "mxGraphModel", dx="1400", dy="1090",
                          grid="0", gridSize="10", guides="1", tooltips="1",
                          connect="1", arrows="1", fold="1", page="1",
                          pageScale="1", pageWidth="1400", pageHeight="1090",
                          math="0", shadow="0")
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")

    def add_rect(cid, x, y, w, h, fill, stroke, parent="1",
                 container=False, sw="1.2"):
        style = "rounded=1;whiteSpace=wrap;html=1;"
        if container:
            style += "container=1;pointerEvents=0;"
        style += (f"fillColor={drawio_color(fill)};"
                  f"strokeColor={drawio_color(stroke)};"
                  f"strokeWidth={sw};arcSize=8;")
        c = ET.SubElement(root, "mxCell", id=cid, value="", style=style,
                          vertex="1", parent=parent)
        ET.SubElement(c, "mxGeometry", x=str(x), y=str(y), width=str(w),
                      height=str(h), **{"as": "geometry"})

    def add_text(cid, parent, x, y, w, h, value, size=13, bold=False,
                 color=INK, align="left", fill="none"):
        style = (f"text;html=1;strokeColor=none;"
                 f"fillColor={drawio_color(fill)};align={align};"
                 f"verticalAlign=top;whiteSpace=wrap;rounded=0;"
                 f"fontSize={size};fontColor={drawio_color(color)};"
                 f"fontStyle={1 if bold else 0};spacing=0;")
        c = ET.SubElement(root, "mxCell", id=cid, value=value, style=style,
                          vertex="1", parent=parent)
        ET.SubElement(c, "mxGeometry", x=str(x), y=str(y), width=str(w),
                      height=str(h), **{"as": "geometry"})

    current_panel = None
    for b in BOXES:
        st = STYLE[b["style"]]
        cid = b["id"]
        x, y, w, h = b["x"], b["y"], b["w"], b["h"]
        if b.get("panel"):
            current_panel = b
            add_rect(cid, x, y, w, h, st["fill"], st["stroke"],
                     container=True, sw="1.6")
            add_text(cid + "_title", cid, 16, 8, w - 32, 24, b["title"],
                     17, True, st["title"])
            # divider as a thin line cell
            div = ET.SubElement(root, "mxCell", id=cid + "_rule", value="",
                                style=f"shape=line;strokeWidth=1;"
                                      f"strokeColor={drawio_color(st['stroke'])};"
                                      f"opacity=35;html=1;",
                                vertex="1", parent=cid)
            ET.SubElement(div, "mxGeometry", x="14",
                          y="38", width=str(w - 28), height="1",
                          **{"as": "geometry"})
            continue

        in_panel = (
            current_panel is not None
            and b["x"] >= current_panel["x"]
            and b["y"] >= current_panel["y"]
            and b["x"] + b["w"] <= current_panel["x"] + current_panel["w"]
            and b["y"] + b["h"] <= current_panel["y"] + current_panel["h"]
        )
        parent = current_panel["id"] if in_panel else "1"
        rx = b["x"] - current_panel["x"] if in_panel else b["x"]
        ry = b["y"] - current_panel["y"] if in_panel else b["y"]

        if b.get("node"):
            add_rect(cid, rx, ry, w, h, st["fill"], st["stroke"],
                     parent=parent, container=True, sw="2")
            add_text(cid + "_title", cid, 8, 12, w - 16, 28, b["title"],
                     b.get("title_size", 16), True, st["title"], "center")
            body = "<br>".join(esc(t) for t in b["lines"])
            body_y = max(b.get("line_start", 60) - 16, 12 + 28 + 2)
            add_text(cid + "_body", cid, 8, body_y,
                     w - 16, h - body_y - 8, body, b.get("body_size", 12),
                     False, INK,
                     "center")
            continue

        sub_fill = (st.get("sub_fill", st["fill"]) if b.get("sub")
                    else st["fill"])
        sub_stroke = (st.get("sub_stroke", st["stroke"]) if b.get("sub")
                      else st["stroke"])
        add_rect(cid, rx, ry, w, h, sub_fill, sub_stroke, parent=parent,
                 container=True)
        tsize = b.get("title_size", 14 if b.get("sub") else 15)
        if b["title"]:
            add_text(cid + "_title", cid, 12, 8, w - 24, tsize + 8,
                     b["title"], tsize, True, st["title"])
        if b.get("other"):
            add_text(cid + "_sub", cid, 12, 36, w - 24, 16,
                     esc(b["subtitle"]), 11, False, "#555555")
            body_y = b.get("line_start", 46) - 14
        else:
            body_y = b.get("line_start", 46) - 12
            if b["title"]:
                body_y = max(body_y, 8 + tsize + 8 + 2)
        body = "<br>".join(esc(t) for t in b["lines"])
        add_text(cid + "_body", cid, 12, body_y,
                 w - 24, h - body_y - 6, body,
                 b.get("body_size", 13 if b.get("sub") else 12), False, INK)

    edge_labels = {
        "e_phylo_tdata": "as.treedata() / as.phylo()",
        "e_tdata_tidy": "as_tibble()<br>as.treedata()",
        "e_tdata_output": "write.*()",
    }
    for a in ARROWS:
        src, dst = a["src"], a["dst"]
        style = ("edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;"
                 "jettySize=auto;html=1;"
                 "labelBackgroundColor=#FFFFFF;fontSize=11;"
                 "fontColor=#3A4650;labelBorderColor=none;"
                 f"strokeColor={drawio_color(ARROW)};strokeWidth=1.7;"
                 f"endArrow=block;endFill=1;"
                 f"startArrow={'block' if a['both'] else 'none'};"
                 f"startFill={1 if a['both'] else 0};"
                 f"exitX={a['exit'][0]:.4f};exitY={a['exit'][1]:.4f};"
                 f"exitDx=0;exitDy=0;"
                 f"entryX={a['entry'][0]:.4f};entryY={a['entry'][1]:.4f};"
                 f"entryDx=0;entryDy=0;")
        c = ET.SubElement(root, "mxCell", id=a["id"],
                          value=edge_labels.get(a["id"], ""), style=style,
                          edge="1", parent="1", source=src, target=dst)
        geo = ET.SubElement(c, "mxGeometry", relative="1",
                            **{"as": "geometry"})
        if a["waypoints"]:
            arr = ET.SubElement(geo, "Array", **{"as": "points"})
            for (px, py) in a["waypoints"]:
                ET.SubElement(arr, "mxPoint", x=str(px), y=str(py))

    for i, (x, y, text, size, anchor, fill, italic) in enumerate(FREE_TEXT):
        add_text(f"free_text_{i}", "1", x - 90 if anchor == "end" else x,
                 y - size, 90, 18, esc(text), size, False, fill, "right")

    # shared legend
    ly = 1058
    add_text("legend_title", "1", 28, 1056, 50, 16, "Legend", 11, True, INK)
    xx = 84
    for i, (cat, label) in enumerate(LEGEND, start=1):
        st = STYLE[cat]
        add_rect(f"legend_{i}", xx, ly - 1, 13, 13, st["fill"], st["stroke"],
                 parent="1", sw="1.3")
        add_text(f"legend_{i}_t", "1", xx + 16, 1055,
                 text_width(label, 11) + 8, 16, esc(label), 11, False,
                 "#333333")
        xx += 18 + text_width(label, 11) + 20

    ET.indent(mxfile, space="  ")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            + ET.tostring(mxfile, encoding="unicode") + "\n")


def main():
    problems = check_fit()
    if problems:
        print("TEXT FIT PROBLEMS:")
        for p in problems:
            print(" -", p)
        raise SystemExit(1)
    IMG.mkdir(exist_ok=True)
    (IMG / "treeio-diagram.svg").write_text(build_svg(), encoding="utf-8")
    (IMG / "treeio-diagram.drawio").write_text(build_drawio(),
                                               encoding="utf-8")
    print("wrote", IMG / "treeio-diagram.svg")
    print("wrote", IMG / "treeio-diagram.drawio")


if __name__ == "__main__":
    main()
