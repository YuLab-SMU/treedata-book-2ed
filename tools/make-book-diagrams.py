#!/usr/bin/env python3
"""Generate the conceptual diagrams of the book.

Every figure is written twice from the same layout spec:

  img/<name>.svg     vector figure for HTML / Markdown
  img/<name>.drawio  editable source for diagrams.net / draw.io

PNG and PDF are rendered from the SVG with rsvg-convert, e.g.

  rsvg-convert -z 2 img/<name>.svg -o img/<name>.png
  rsvg-convert -f pdf img/<name>.svg -o img/<name>.pdf

All figures share one palette and one legend, so the same colour means the
same kind of thing in every diagram of the book.
"""

from __future__ import annotations

import html
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "img"

ARIAL = "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf"
ARIAL_BOLD = "/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf"

INK = "#222222"
BODY = "#333333"
MUTED = "#555555"
ARROW = "#7f7f7f"

# ---------------------------------------------------------------------------
# shared visual language
# ---------------------------------------------------------------------------
PALETTE = {
    "input": dict(fill="#dae8fc", stroke="#6c8ebf", title="#1f446b",
                  sub_fill="#eef5fd", sub_stroke="#9dbde0"),
    "object": dict(fill="#d5e8d4", stroke="#82b366", title="#2f5a22",
                   sub_fill="#eef6ed", sub_stroke="#a9cf99"),
    "core": dict(fill="#fff2cc", stroke="#d6b656", title="#7a5200",
                 sub_fill="#fff9e6", sub_stroke="#e6cf8b"),
    "ext": dict(fill="#e1d5e7", stroke="#9673a6", title="#432c6c",
                sub_fill="#f1eaf5", sub_stroke="#b9a3c7"),
    "app": dict(fill="#ffe6cc", stroke="#d79b00", title="#7a4a00",
                sub_fill="#fff2e0", sub_stroke="#e0ad55"),
    "eco": dict(fill="#f7f7f7", stroke="#b3b3b3", title="#444444",
                sub_fill="#ffffff", sub_stroke="#cccccc"),
    "task": dict(fill="#ffffff", stroke="#999999", title="#222222",
                 sub_fill="#ffffff", sub_stroke="#cccccc"),
}

LEGEND = [
    ("input", "Data / file I/O"),
    ("object", "Tree object / data model"),
    ("core", "ggtree / visualization"),
    ("ext", "Extension / specialized view"),
    ("app", "Interactive application"),
    ("eco", "External R ecosystem"),
]

# ---------------------------------------------------------------------------
# text metrics
# ---------------------------------------------------------------------------
_font_cache = {}


def _font(bold, size):
    key = (bold, int(round(size * 4)))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(
            ARIAL_BOLD if bold else ARIAL, int(round(size * 4)))
    return _font_cache[key]


def text_width(s, size, bold=False):
    f = _font(bold, size)
    return f.getlength(s) / 4.0


def esc(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------------------
# drawing surface
# ---------------------------------------------------------------------------
class Fig:
    def __init__(self, name, width, height):
        self.name = name
        self.W = width
        self.H = height
        self.svg_ops = []
        self.boxes = {}
        self.problems = []
        self._n = 0
        self.dio_vertices = []
        self.dio_edges = []
        self.dio_texts = []
        self.dio_page = (width, height)

    # -- low level helpers -------------------------------------------------
    def _uid(self, prefix):
        self._n += 1
        return f"{prefix}{self._n}"

    def svg_text(self, x, y, s, size=11.5, bold=False, color=BODY,
                 anchor="start", italic=False):
        style = []
        if bold:
            style.append('font-weight="bold"')
        if italic:
            style.append('font-style="italic"')
        attrs = " ".join(style)
        self.svg_ops.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" '
            f'fill="{color}" text-anchor="{anchor}" {attrs}>{esc(s)}</text>')

    def text(self, x, y, s, size=11.5, color=MUTED, bold=False,
             anchor="start", italic=False):
        """Free text; y is the SVG baseline."""
        self.svg_text(x, y, s, size, bold, color, anchor, italic)
        w = text_width(s, size, bold) + 8
        if anchor == "start":
            x0, align = x - 2, "left"
        elif anchor == "middle":
            x0, align = x - w / 2, "center"
        else:
            x0, align = x - w, "right"
        style = ("text;html=1;strokeColor=none;fillColor=none;"
                 f"align={align};verticalAlign=top;whiteSpace=nowrap;"
                 f"fontSize={size};fontColor={color[1:]};"
                 f"fontStyle={1 if bold else 0};"
                 f"fontFamily=Helvetica;")
        self.dio_texts.append(dict(
            id=self._uid("txt"), x=x0, y=y - size * 0.92, w=w,
            h=size * 1.5, style=style, value=esc(s)))

    def rect(self, x, y, w, h, fill, stroke="none", sw=1.2, rx=0,
             dash=None, opacity=None):
        attrs = ""
        if dash:
            attrs += f' stroke-dasharray="{dash}"'
        if opacity is not None:
            attrs += f' opacity="{opacity}"'
        r = f' rx="{rx}" ry="{rx}"' if rx else ""
        self.svg_ops.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"'
            f'{r} fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{attrs}/>')
        style = ("rounded=0;whiteSpace=wrap;html=1;"
                 f"fillColor={fill[1:]};strokeColor={stroke[1:]};"
                 f"strokeWidth={sw};")
        if rx:
            style = ("rounded=1;whiteSpace=wrap;html=1;"
                     f"arcSize={min(60, int(100 * min(12, rx) / max(1, min(w, h))))};"
                     f"fillColor={fill[1:]};strokeColor={stroke[1:]};"
                     f"strokeWidth={sw};")
        if dash:
            style += "dashed=1;dashPattern=5 4;"
        if opacity is not None:
            style += f"opacity={int(opacity * 100)};"
        self.dio_vertices.append(dict(
            id=self._uid("rect"), x=x, y=y, w=w, h=h, style=style,
            value=""))

    def circle(self, cx, cy, r, fill, stroke="none", sw=1.2, opacity=None):
        attrs = f' opacity="{opacity}"' if opacity is not None else ""
        self.svg_ops.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{attrs}/>')
        style = ("ellipse;html=1;"
                 f"fillColor={fill[1:] if fill.startswith('#') else fill};"
                 f"strokeColor={stroke[1:] if stroke.startswith('#') else stroke};"
                 f"strokeWidth={sw};")
        if opacity is not None:
            style += f"opacity={int(opacity * 100)};"
        self.dio_vertices.append(dict(
            id=self._uid("ell"), x=cx - r, y=cy - r, w=2 * r, h=2 * r,
            style=style, value=""))

    def path(self, points, color=ARROW, sw=1.6, dash=None, arrow_end=False,
             arrow_start=False, opacity=None, fill="none"):
        """Polyline through points."""
        d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in points)
        attrs = ""
        if dash:
            attrs += f' stroke-dasharray="{dash}"'
        if opacity is not None:
            attrs += f' opacity="{opacity}"'
        mk = ""
        if arrow_start:
            mk += ' marker-start="url(#arrow)"'
        if arrow_end:
            mk += ' marker-end="url(#arrow)"'
        self.svg_ops.append(
            f'<path d="{d}" fill="{fill}" stroke="{color}" '
            f'stroke-width="{sw}" stroke-linejoin="round" '
            f'stroke-linecap="round"{attrs}{mk}/>')
        # draw.io free edge
        style = ("edgeStyle=none;html=1;rounded=0;"
                 f"strokeColor={color[1:]};strokeWidth={sw};"
                 f"endArrow={'block' if arrow_end else 'none'};"
                 f"startArrow={'block' if arrow_start else 'none'};"
                 f"endFill={1 if arrow_end else 0};"
                 f"startFill={1 if arrow_start else 0};")
        if dash:
            style += "dashed=1;dashPattern=5 4;"
        if opacity is not None:
            style += f"opacity={int(opacity * 100)};"
        self.dio_edges.append(dict(
            id=self._uid("edge"), style=style, points=points,
            src=None, dst=None, exit=None, entry=None))

    # -- boxes -------------------------------------------------------------
    def box(self, key, x, y, w, h, cat, title, lines=(), tsize=14,
            bsize=11.5, align="left", dashed=False, pad=14, title_color=None,
            fill=None, stroke=None):
        st = PALETTE[cat]
        fill = fill or st["fill"]
        stroke = stroke or st["stroke"]
        tc = title_color or st["title"]
        self.boxes[key] = dict(x=x, y=y, w=w, h=h)
        # fit checks
        avail = w - 2 * pad
        if title:
            tw = text_width(title, tsize, True)
            if tw > avail:
                self.problems.append(
                    f"{self.name}:{key} title too wide ({tw:.0f}>{avail}): {title!r}")
        for line in lines:
            lw = text_width(line, bsize)
            if lw > avail:
                self.problems.append(
                    f"{self.name}:{key} line too wide ({lw:.0f}>{avail}): {line!r}")
        needed = pad + (tsize + 6 if title else 0) + bsize * 1.55 * len(lines) + 8
        if needed > h:
            self.problems.append(
                f"{self.name}:{key} not tall enough ({needed:.0f}>{h})")

        dash = ' stroke-dasharray="5 4"' if dashed else ""
        self.svg_ops.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" ry="10" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.6"{dash}/>')
        anchor = "start" if align == "left" else "middle"
        tx = x + pad if align == "left" else x + w / 2
        y_cur = y + pad
        if title:
            self.svg_text(tx, y_cur + tsize - 2, title, tsize, True, tc, anchor)
            y_cur += tsize + 6
        for line in lines:
            y_cur += bsize * 1.55
            self.svg_text(tx, y_cur - bsize * 0.35, line, bsize, False,
                          BODY, anchor)

        html_val = ""
        if title:
            html_val += f"<b>{esc(title)}</b>"
        if lines:
            if html_val:
                html_val += "<br>"
            html_val += (f'<span style="font-size:{bsize}px;color:#333333">'
                         + "<br>".join(esc(l) for l in lines) + "</span>")
        style = ("rounded=1;whiteSpace=wrap;html=1;arcSize=10;"
                 f"fillColor={fill[1:]};strokeColor={stroke[1:]};"
                 f"strokeWidth=1.6;fontFamily=Helvetica;fontSize={tsize};"
                 f"fontColor={tc[1:]};align={align};verticalAlign=top;"
                 f"spacingLeft={pad};spacingRight={pad};spacingTop={pad};"
                 f"spacingBottom=4;")
        if dashed:
            style += "dashed=1;dashPattern=5 4;"
        self.dio_vertices.append(dict(
            id=key, x=x, y=y, w=w, h=h, style=style, value=html_val))

    def panel(self, key, x, y, w, h, cat, title, tsize=13, opacity=None):
        """A container panel with a coloured header and no body."""
        st = PALETTE[cat]
        self.boxes[key] = dict(x=x, y=y, w=w, h=h)
        self.rect(x, y, w, h, st["fill"], st["stroke"], sw=1.6, rx=12,
                  opacity=opacity)
        self.text(x + 14, y + 22, title, tsize, st["title"], bold=True)

    # -- arrows between boxes ---------------------------------------------
    def arrow(self, key, src, dst, points, label=None, label_xy=None,
              both=False, dashed=False, lsize=10.5):
        sb, db = self.boxes[src], self.boxes[dst]
        sx, sy = points[0]
        ex, ey = points[-1]
        exit = ((sx - sb["x"]) / sb["w"], (sy - sb["y"]) / sb["h"])
        entry = ((ex - db["x"]) / db["w"], (ey - db["y"]) / db["h"])
        self.path(points, color=ARROW, sw=1.6, dash="5 4" if dashed else None,
                  arrow_end=True, arrow_start=both)
        # replace last drawio free edge by a connected edge
        self.dio_edges.pop()
        style = ("edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;"
                 "jettySize=auto;html=1;"
                 f"strokeColor={ARROW[1:]};strokeWidth=1.6;"
                 "endArrow=block;endFill=1;"
                 f"startArrow={'block' if both else 'none'};"
                 f"startFill={1 if both else 0};"
                 f"exitX={exit[0]:.4f};exitY={exit[1]:.4f};exitDx=0;exitDy=0;"
                 f"entryX={entry[0]:.4f};entryY={entry[1]:.4f};"
                 "entryDx=0;entryDy=0;")
        if dashed:
            style += "dashed=1;dashPattern=5 4;"
        self.dio_edges.append(dict(
            id=key, style=style, points=points, src=src, dst=dst,
            exit=exit, entry=entry))
        if label:
            if label_xy is None:
                mx = (points[0][0] + points[-1][0]) / 2
                my = (points[0][1] + points[-1][1]) / 2
                label_xy = (mx, my)
            self.label(label_xy[0], label_xy[1], label, lsize)

    def label(self, cx, cy, s, size=10.5, color="#3A4650"):
        """Text on a white patch, used on top of arrows."""
        w = text_width(s, size) + 10
        h = size + 6
        self.rect(cx - w / 2, cy - h / 2, w, h, "#ffffff", "none",
                  sw=0, rx=4, opacity=0.94)
        # rect above registered a drawio vertex; move it to text list instead
        self.dio_vertices.pop()
        self.svg_text(cx, cy + size * 0.35, s, size, False, color, "middle")
        style = ("text;html=1;strokeColor=none;fillColor=#ffffff;"
                 "align=center;verticalAlign=middle;whiteSpace=nowrap;"
                 f"fontSize={size};fontColor={color[1:]};fontFamily=Helvetica;")
        self.dio_texts.append(dict(
            id=self._uid("lbl"), x=cx - w / 2, y=cy - h / 2, w=w, h=h,
            style=style, value=esc(s)))

    # -- legend ------------------------------------------------------------
    def legend(self, y, x=30, size=11):
        self.svg_ops.append(
            f'<line x1="{x}" y1="{y - 12}" x2="{self.W - x}" y2="{y - 12}" '
            f'stroke="#e0e0e0" stroke-width="1"/>')
        self.text(x, y + size - 2, "Legend", size, INK, bold=True)
        xx = x + 54
        for cat, label in LEGEND:
            st = PALETTE[cat]
            self.rect(xx, y - 1, 13, 13, st["fill"], st["stroke"], sw=1.3, rx=3)
            self.text(xx + 18, y + size, label, size, BODY)
            xx += 18 + text_width(label, size) + 20

    # -- output ------------------------------------------------------------
    def save(self):
        IMG.mkdir(exist_ok=True)
        # SVG
        parts = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" '
            f'height="{self.H}" viewBox="0 0 {self.W} {self.H}" '
            'font-family="Arial, Helvetica, sans-serif">',
            '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
            'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{ARROW}"/></marker></defs>',
            f'<rect width="{self.W}" height="{self.H}" fill="#ffffff"/>',
        ]
        parts.extend(self.svg_ops)
        parts.append("</svg>")
        (IMG / f"{self.name}.svg").write_text(
            "\n".join(parts) + "\n", encoding="utf-8")

        # draw.io
        mxfile = ET.Element("mxfile", host="drawio", version="26.0.0")
        diagram = ET.SubElement(mxfile, "diagram", name=self.name)
        model = ET.SubElement(
            diagram, "mxGraphModel", dx=str(self.W), dy=str(self.H),
            grid="0", gridSize="10", guides="1", tooltips="1", connect="1",
            arrows="1", fold="1", page="1", pageScale="1",
            pageWidth=str(self.W), pageHeight=str(self.H), math="0",
            shadow="0")
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", id="0")
        ET.SubElement(root, "mxCell", id="1", parent="0")

        for v in self.dio_vertices:
            c = ET.SubElement(root, "mxCell", id=v["id"], value=v["value"],
                              style=v["style"], vertex="1", parent="1")
            ET.SubElement(c, "mxGeometry", x=f"{v['x']:.1f}",
                          y=f"{v['y']:.1f}", width=f"{v['w']:.1f}",
                          height=f"{v['h']:.1f}", **{"as": "geometry"})

        for e in self.dio_edges:
            c = ET.SubElement(root, "mxCell", id=e["id"], value="",
                              style=e["style"], edge="1", parent="1")
            if e["src"]:
                c.set("source", e["src"])
                c.set("target", e["dst"])
            geo = ET.SubElement(c, "mxGeometry", relative="1",
                                **{"as": "geometry"})
            pts = e["points"]
            if e["src"]:
                wps = pts[1:-1]
                if wps:
                    arr = ET.SubElement(geo, "Array", **{"as": "points"})
                    for (px, py) in wps:
                        ET.SubElement(arr, "mxPoint", x=f"{px:.1f}",
                                      y=f"{py:.1f}")
            else:
                ET.SubElement(geo, "mxPoint", x=f"{pts[0][0]:.1f}",
                              y=f"{pts[0][1]:.1f}", **{"as": "sourcePoint"})
                ET.SubElement(geo, "mxPoint", x=f"{pts[-1][0]:.1f}",
                              y=f"{pts[-1][1]:.1f}", **{"as": "targetPoint"})
                if len(pts) > 2:
                    arr = ET.SubElement(geo, "Array", **{"as": "points"})
                    for (px, py) in pts[1:-1]:
                        ET.SubElement(arr, "mxPoint", x=f"{px:.1f}",
                                      y=f"{py:.1f}")

        for t in self.dio_texts:
            c = ET.SubElement(root, "mxCell", id=t["id"], value=t["value"],
                              style=t["style"], vertex="1", parent="1")
            ET.SubElement(c, "mxGeometry", x=f"{t['x']:.1f}",
                          y=f"{t['y']:.1f}", width=f"{t['w']:.1f}",
                          height=f"{t['h']:.1f}", **{"as": "geometry"})

        ET.indent(mxfile, space="  ")
        (IMG / f"{self.name}.drawio").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            + ET.tostring(mxfile, encoding="unicode") + "\n",
            encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 1. One tree, four representations
# ---------------------------------------------------------------------------
def fig_tree_representations():
    f = Fig("tree-representations", 1200, 800)

    f.box("file", 50, 50, 260, 120, "input", "File / text", [
        "Newick, NEXUS, NHX,",
        "BEAST, jtree, ...",
        "tree + annotations",
    ])
    f.box("phylo", 420, 50, 230, 120, "object", "phylo (ape)", [
        "tree structure only",
        "edge list + branch lengths",
    ])
    f.box("treedata", 770, 50, 380, 130, "object", "treedata (S4)", [
        "@phylo + tip_data + node_data",
        "one row per node (tip or internal)",
        "data aligned by label or node ID",
    ])
    f.box("tbl_tree", 770, 280, 380, 130, "object", "tbl_tree (tidy data frame)", [
        "node · parent · branch.length · label · isTip",
        "one row per node + attached data columns",
        "dplyr: filter(), mutate(), left_join(), ...",
    ])
    f.box("coords", 430, 510, 720, 130, "core",
          "Node coordinates and ggplot layers", [
        "fortify() / ggtree() turns the tree into x, y, angle per node",
        "ggtree() + geom_tree() + geom_tippoint() + geom_facet() + ...",
        "result is a ggplot object: scales, themes and facets apply",
    ])

    # arrows
    f.arrow("e_file_phylo", "file", "phylo",
            [(310, 110), (420, 110)], "read.tree()", (365, 96))
    f.arrow("e_phylo_treedata", "phylo", "treedata",
            [(650, 95), (770, 95)], "as.treedata()", (710, 82))
    f.arrow("e_treedata_phylo", "treedata", "phylo",
            [(770, 140), (650, 140)], "as.phylo()", (710, 155))
    f.arrow("e_tbl_tree", "treedata", "tbl_tree",
            [(960, 180), (960, 280)], "as_tibble() / as.treedata()",
            (945, 230), both=True)
    f.arrow("e_treedata_gg", "treedata", "coords",
            [(770, 150), (700, 150), (700, 510)], "ggtree(treedata)",
            (700, 330))
    f.arrow("e_phylo_gg", "phylo", "coords",
            [(530, 170), (530, 510)], "ggtree(phylo)", (530, 330))

    f.text(50, 520, "External tables join the tree object via full_join().",
           12, MUTED, italic=True)
    f.text(50, 552, "Topology and data travel together; node coordinates",
           12, MUTED, italic=True)
    f.text(50, 574, "are computed only when the tree is plotted.",
           12, MUTED, italic=True)

    f.legend(765)
    return f


def fig_data_integration_map():
    f = Fig("data-integration-map", 1200, 930)

    f.box("start", 40, 60, 230, 120, "input",
          "Data to associate with the tree", [
              "a table keyed by tip label",
              "or node ID: traits, matrix,",
              "annotations, plots",
          ], bsize=11)

    rows = [
        ("r1", "object", "Keep it in the tree object", [
            "full_join() on a treedata / tbl_tree, or merge_tree() for several sources",
            "→ treedata: exportable and reusable",
        ], "Chapters 3–4"),
        ("r2", "core", "Map it onto the plot", [
            "%<+% attaches a table to the ggtree object; map its columns with aes()",
            "in geom_tippoint(), geom_tiplab(), geom_hilight(), ...",
        ], "Chapter 11.1"),
        ("r3", "core", "Add aligned data panels", [
            "geom_facet(panel, data, geom, mapping): data reordered by the tree",
            'shares tip y in rectangular layouts; align = "x" shares a time axis',
        ], "Chapter 11.2"),
        ("r4", "ext", "Add layers around circular or fan trees", [
            "ggtreeExtra::geom_fruit(): outer rings in polar layouts, beside a tree",
            "geom_facet() itself works only in Cartesian layouts",
        ], "Chapter 15"),
        ("r5", "core", "Show a matrix as a heatmap", [
            "gheatmap(): shortcut for a tree + matrix, rectangular to circular",
            "geom_facet() can also tile a matrix next to the tree",
        ], "Chapter 11.3"),
        ("r6", "core", "Combine plots or insert subplots", [
            "aplot / patchwork arrange whole plots; geom_inset() adds subplots",
            "or images at selected nodes",
        ], "Chapter 12"),
        ("r7", "eco", "Make the plot interactive", [
            "ggiraph: map tooltip and data_id aesthetics, then use interactive layers",
            "the plot can always be returned to static output",
        ], "Chapter 13"),
    ]

    y0, rh, step = 150, 78, 94
    centers = []
    for i, (key, cat, title, lines, chap) in enumerate(rows):
        y = y0 + i * step
        f.box(key, 330, y, 590, rh, cat, title, lines, tsize=13,
              bsize=11.5, pad=12)
        f.text(940, y + 44, chap, 11, MUTED)
        centers.append(y + rh / 2)

    # bus from the start box to every route
    f.path([(270, 120), (300, 120), (300, centers[-1])])
    for c in centers:
        f.path([(300, c), (330, c)], arrow_end=True)

    # key conventions, bottom-left column
    f.text(40, 230, "Key conventions", 12, INK, bold=True)
    f.text(40, 254, "Tip data: first column = tip label", 11, MUTED)
    f.text(40, 276, "Node data: a node column (internal nodes)", 11, MUTED)
    f.text(40, 298, "Matrices: rows = tips, columns = variables", 11, MUTED)
    f.text(40, 320, "The key must match tip labels / node IDs exactly", 11, MUTED)

    f.legend(890)
    return f


def _marker(f, cx, cy, num, r=11):
    f.circle(cx, cy, r, "#3a4650", "none")
    f.text(cx, cy + 4.5, str(num), 11.5, "#ffffff", bold=True,
           anchor="middle")


def fig_tree_anatomy_layers():
    f = Fig("tree-anatomy-layers", 1200, 830)

    # clade highlight behind the branches of A and B
    f.rect(244, 112, 268, 136, PALETTE["ext"]["fill"],
           PALETTE["ext"]["stroke"], sw=1.4, rx=8, dash="5 4", opacity=0.55)

    # a rectangular tree: (x, y) nodes and edges
    branch_color = "#4a4a4a"
    edges = [
        [(140, 180), (140, 450)],          # root vertical
        [(140, 180), (250, 180)],          # root -> a
        [(140, 450), (250, 450)],          # root -> b
        [(250, 130), (250, 230)],          # a vertical
        [(250, 130), (500, 130)],          # a -> A
        [(250, 230), (500, 230)],          # a -> B
        [(250, 350), (250, 520)],          # b vertical
        [(250, 350), (350, 350)],          # b -> c
        [(250, 520), (500, 520)],          # b -> E
        [(350, 310), (350, 390)],          # c vertical
        [(350, 310), (500, 310)],          # c -> C
        [(350, 390), (500, 390)],          # c -> D
    ]
    for seg in edges:
        f.path(seg, color=branch_color, sw=1.9)

    # plain nodes and tips (numbered ones are drawn as markers below)
    for cx, cy in [(250, 450), (350, 350)]:
        f.circle(cx, cy, 4, branch_color)
    for cx, cy in [(500, 130), (500, 230), (500, 390), (500, 520)]:
        f.circle(cx, cy, 4, branch_color)

    # tip labels
    for i, cy in enumerate([130, 230, 310, 390, 520]):
        f.text(522, cy + 4, "ABCDE"[i], 12, BODY)

    # numbered markers on the tree parts
    _marker(f, 370, 130, 1)     # branch
    _marker(f, 250, 180, 2)     # internal node
    _marker(f, 500, 310, 3)     # tip
    _marker(f, 548, 130, 4)     # tip label
    _marker(f, 470, 180, 5)     # clade
    _marker(f, 140, 315, 6)     # root
    _marker(f, 140, 590, 7)     # scale bar
    f.path([(160, 590), (310, 590)], color=branch_color, sw=2.2)
    f.text(235, 608, "0.1", 11, MUTED, anchor="middle")

    # right-hand cards
    f.text(610, 42, "Tree component → layer → data it reads", 12, INK,
           bold=True)
    cards = [
        ("1  Branch (edge)", "geom_tree(), geom_range()",
         "edge data: branch length, support, rate"),
        ("2  Internal node", "geom_nodepoint(), geom_nodelab()",
         "node data: one row per node ID"),
        ("3  Tip", "geom_tippoint()",
         "tip data: label + traits"),
        ("4  Tip label", "geom_tiplab(), geom_tiplab2()",
         "text, label box, image, phylopic or emoji"),
        ("5  Clade", "geom_hilight(), geom_cladelab(), geom_strip()",
         "selected node IDs"),
        ("6  Root", "geom_rootpoint(), geom_rootedge()",
         "root node / root edge"),
        ("7  Branch-length scale", "geom_treescale(), theme_tree2()",
         "units of the tree's x scale"),
    ]
    for i, (title, geoms, data) in enumerate(cards):
        y = 62 + i * 88
        f.box(f"card{i + 1}", 610, y, 560, 76, "core", title,
              [geoms, "reads " + data], tsize=13, bsize=11.5, pad=12)

    f.text(70, 700,
           "Every layer is a ggplot layer: add it to a ggtree() object with +.",
           12, MUTED, italic=True)
    f.legend(795)
    return f


def fig_ggtreeepi_overview():
    f = Fig("ggtreeEpi-overview", 1200, 875)
    purple = PALETTE["ext"]["title"]
    branch_color = "#4a4a4a"

    # -- tree panel --------------------------------------------------------
    f.rect(40, 60, 660, 300, "#fffdf5", PALETTE["core"]["stroke"],
           sw=1.4, rx=10)
    f.text(56, 84, "Time-scaled tree", 13, PALETTE["core"]["title"], bold=True)
    f.text(684, 84, "(tips coloured by region)", 10.5, MUTED, anchor="end")

    t_edges = [
        [(90, 160), (90, 290)],
        [(90, 160), (160, 160)],
        [(90, 290), (160, 290)],
        [(160, 120), (160, 190)],
        [(160, 120), (420, 120)],
        [(160, 190), (450, 190)],
        [(160, 250), (160, 330)],
        [(160, 250), (470, 250)],
        [(160, 330), (250, 330)],
        [(250, 300), (250, 350)],
        [(250, 300), (430, 300)],
        [(250, 350), (520, 350)],
    ]
    for seg in t_edges:
        f.path(seg, color=branch_color, sw=1.7)
    for cx, cy in [(160, 160), (160, 290), (250, 330)]:
        f.circle(cx, cy, 3.2, branch_color)
    tip_cols = ["#D55E00", "#0072B2", "#009E73", "#D55E00", "#0072B2"]
    for (cx, cy), c in zip([(420, 120), (450, 190), (470, 250),
                            (430, 300), (520, 350)], tip_cols):
        f.circle(cx, cy, 4.5, c)

    # on-tree layers
    f.path([(190, 190), (230, 172), (300, 165), (370, 172), (410, 190)],
           color="#0072B2", sw=2.2, arrow_end=True)
    f.text(190, 146, "geom_migration()", 10.5, purple, bold=True)
    f.label(330, 238, "S: D614G", 9, color="#555555")
    f.text(290, 214, "geom_mutation()", 10.5, purple, bold=True,
           anchor="middle")

    # -- facets sharing the tree x axis -----------------------------------
    grid_x = [110, 220, 330, 440, 550]
    for gx in grid_x:
        f.path([(gx, 360), (gx, 720)], color="#e4e4e4", sw=1, dash="2 3")

    # clade frequencies
    f.text(40, 382, "facet_clade_freq() — clade frequencies over time",
           11, purple, bold=True)
    f.rect(40, 392, 660, 52, "#faf8fc", PALETTE["ext"]["sub_stroke"],
           sw=1.2, rx=6)
    stacks = [
        [24, 10, 4], [18, 14, 8], [12, 14, 12], [8, 16, 16],
        [6, 12, 22], [5, 10, 24],
    ]
    for i, hs in enumerate(stacks):
        bx = 120 + i * 80
        y_top = 440
        for h, c in zip(hs, ["#D55E00", "#0072B2", "#009E73"]):
            y_top -= h
            f.rect(bx, y_top, 76, h, c, "none", sw=0, rx=0, opacity=0.85)

    # sampling
    f.text(40, 458, "facet_sampling() — sampled tips per bin",
           11, purple, bold=True)
    f.rect(40, 468, 660, 42, "#faf8fc", PALETTE["ext"]["sub_stroke"],
           sw=1.2, rx=6)
    for i, h in enumerate([12, 20, 16, 26, 14, 18]):
        f.rect(120 + i * 80, 508 - h, 46, h, "#6c8ebf", "none", sw=0,
               opacity=0.8)

    # arbitrary time series
    f.text(40, 526, "facet_timeseries() — any time series on the tree x axis",
           11, purple, bold=True)
    f.rect(40, 536, 660, 44, "#faf8fc", PALETTE["ext"]["sub_stroke"],
           sw=1.2, rx=6)
    pts = [(120, 566), (180, 558), (240, 562), (300, 552), (360, 558),
           (420, 548), (480, 556), (540, 550)]
    f.path(pts, color="#0072B2", sw=2)
    for px, py in pts[::2]:
        f.circle(px, py, 2.4, "#0072B2")

    # mutation frequencies and entropy
    f.text(40, 596,
           "facet_mutation_freq() · facet_entropy() — mutations over time",
           11, purple, bold=True)
    f.rect(40, 606, 660, 44, "#faf8fc", PALETTE["ext"]["sub_stroke"],
           sw=1.2, rx=6)
    mut_stacks = [[10, 5, 3], [14, 6, 2], [8, 8, 4], [12, 5, 5]]
    for i, hs in enumerate(mut_stacks):
        bx = 100 + i * 36
        y_top = 645
        for h, c in zip(hs, ["#CC79A7", "#009E73", "#0072B2"]):
            y_top -= h
            f.rect(bx, y_top, 26, h, c, "none", sw=0, opacity=0.85)
    ent = [(330, 632), (380, 620), (430, 628), (480, 616), (530, 626),
           (580, 620), (620, 622)]
    f.path(ent, color="#D55E00", sw=2)
    for px, py in ent[::2]:
        f.circle(px, py, 2.2, "#D55E00")

    # sequencing coverage
    f.text(40, 666,
           "facet_coverage() — sampled tips / external case counts",
           11, purple, bold=True)
    f.rect(40, 676, 660, 44, "#faf8fc", PALETTE["ext"]["sub_stroke"],
           sw=1.2, rx=6)
    for i, h in enumerate([22, 30, 18, 34, 26, 20]):
        f.rect(120 + i * 80, 714 - h, 40, h, "#b3b3b3", "none", sw=0,
               opacity=0.45)
    cov = [(140, 700), (220, 692), (300, 704), (380, 690), (460, 696),
           (540, 700)]
    f.path(cov, color="#0072B2", sw=2)
    for px, py in cov:
        f.circle(px, py, 2.2, "#0072B2")

    for i, gx in enumerate(grid_x):
        f.text(gx, 742, str(2012 + i), 10, MUTED, anchor="middle")

    # -- right column ------------------------------------------------------
    f.box("input", 720, 60, 440, 100, "input", "Time-stamped input", [
        "read.nextstrain.json() (treeio): tree + branch_attrs",
        "read.treetime.mugration(): node states + prob_<state>",
        "→ one treedata object",
    ], tsize=13, bsize=11.2, pad=12)

    f.box("rtt", 720, 176, 440, 130, "app",
          "shinyTempSignal: check temporal signal", [
              "rtt_regression() · rtt_plot(): rate, root date, outliers",
              "run_shinyTempSignal(): outliers, subtree regression, PIC / PGLS",
              "Do this before trusting a time-scaled tree.",
          ], tsize=13, bsize=11.2, pad=12)

    # map inset with HPD polygons
    f.box("map", 720, 322, 440, 170, "ext",
          "Geographic insets and HPD polygons", [
              'inset_map(map, position = "right", reserve = "right")',
              "geom_tip_link() links tips to the map; geom_hpd() adds HPD polygons",
          ], tsize=13, bsize=11.2, pad=12)
    f.text(750, 398, "tips", 9.5, MUTED, italic=True)
    for i, ty in enumerate([412, 432, 452]):
        f.circle(756, ty, 4, tip_cols[i])
    f.text(880, 398, "map", 9.5, MUTED, italic=True)
    f.rect(880, 404, 230, 66, "#eef6ed", "#82b366", sw=1.2, rx=8)
    f.rect(930, 408, 70, 26, "#ffe6cc", "#d79b00", sw=1, rx=10, opacity=0.65)
    f.text(965, 425, "HPD", 9, "#7a4a00", bold=True, anchor="middle")
    map_dots = [(1018, 442), (1055, 454), (1008, 460)]
    for i, (dx, dy) in enumerate(map_dots):
        f.circle(dx, dy, 4, tip_cols[i % 3])
    for ty, (dx, dy) in zip([412, 432, 452], map_dots):
        f.path([(764, ty), (dx, dy)], color="#9a9a9a", sw=1, dash="3 3")

    # migration summary
    f.box("migration", 720, 508, 440, 150, "ext", "Migration summary", [
        'migration_summary(tr, "region") → transition counts',
        "geom_migration_matrix() tiles them as a transition matrix",
        "geom_migration() supports circular, fan and inward circular layouts",
    ], tsize=13, bsize=11.2, pad=12)
    shades = ["#f1eaf5", "#d9c6e6", "#b48cc9", "#9673a6", "#7a5a8a"]
    mat = [[3, 1, 0], [2, 4, 1], [0, 2, 3]]
    for r in range(3):
        for c in range(3):
            f.rect(748 + c * 16, 600 + r * 16, 14, 14, shades[mat[r][c]],
                   "#9673a6", sw=0.6, rx=2)
    f.text(810, 628, "transition matrix", 10, MUTED, italic=True)

    # transmission tree
    f.box("transmission", 720, 674, 440, 118, "ext",
          "Transmission trees", [
              "transmission_tree(cases) converts case / infector / time columns",
              "into a phylo tree that plots with ggtree()",
          ], tsize=13, bsize=11.2, pad=12)
    tr_edges = [
        [(748, 764), (790, 764)],
        [(790, 750), (790, 778)],
        [(790, 750), (826, 744)],
        [(790, 750), (826, 758)],
        [(790, 778), (826, 772)],
        [(790, 778), (826, 786)],
    ]
    for seg in tr_edges:
        f.path(seg, color=branch_color, sw=1.4)
    for cx, cy in [(748, 764), (790, 764)]:
        f.circle(cx, cy, 3, branch_color)
    for (cx, cy), c in zip([(826, 744), (826, 758), (826, 772), (826, 786)],
                           tip_cols):
        f.circle(cx, cy, 3.5, c)
    f.text(850, 770, "case / infector / time → phylo", 10, MUTED, italic=True)

    f.legend(844)
    return f


def fig_extension_chooser():
    f = Fig("extension-chooser", 1200, 1010)

    f.box("base", 40, 46, 1120, 76, "core", "Start with ggtree itself", [
        "layouts, annotation layers, geom_facet() panels and interactive plots cover many tasks (Chapters 6–14)",
    ], tsize=14, bsize=11.5, pad=14)

    rows = [
        ("Data on circular or fan trees", "rings or side panels aligned to tips",
         "ext", "ggtreeExtra", [
             "geom_fruit() · geom_fruit_list() — layers in outer rings or beside a rectangular tree",
             "Chapter 15",
         ]),
        ("Dendrograms and decision trees", "hclust, dendrogram, rpart, partykit",
         "ext", "ggtreeDendro", [
             "autoplot() methods · geom_rect_subtree() · geom_line_cutree()",
             "Chapter 16",
         ]),
        ("Morphospace and 2D embeddings", "traits, PCA/PCoA, geography, spatial images",
         "ext", "ggtreeSpace", [
             "ggtreespace() · geom_treespace() · phylospm() · geom_tscontour()",
             "Chapter 17",
         ]),
        ("Time, geography and epidemiology", "sampling, mutations, migration, maps, transmission trees",
         "ext", "ggtreeEpi", [
             "facet_* panels · geom_migration() · inset_map() · geom_hpd() · transmission_tree()",
             "Chapter 18",
         ]),
        ("Clonal lineage trees",
         ["lineage tracing, clone phylogenies, clonal evolution",
          "clone abundance, root distance, branch events, states"],
         "ext", "ggtreeClonal", [
             "geom_clone_root() · root_distance() · geom_branch_event() · geom_root_distance() · geom_clone_highlight()",
             "Chapter 19",
         ]),
        ("Multiple sequence alignments", "alignment columns next to a tree",
         "ext", "ggmsa", [
             "ggmsa() · geom_msa() · geom_seqlogo() · annotation tracks",
             "Chapter 20",
         ]),
        ("Microbiome taxonomy and biomarkers",
         "differential taxonomy, LEfSe-like biomarker discovery",
         "ext", "MicrobiotaProcess", [
             "diff_analysis() · ggdiffclade() · mp_extract_taxatree()",
             "Chapter 21",
         ]),
        ("Temporal signal and outliers", "root-to-tip regression, subtree regression, PIC / PGLS",
         "app", "shinyTempSignal", [
             "rtt_regression() · rtt_plot() · run_shinyTempSignal()",
             "Section 18.2",
         ]),
    ]

    y0, h, step = 166, 76, 94
    for i, (task, note, cat, pkg, lines) in enumerate(rows):
        y = y0 + i * step
        notes = note if isinstance(note, list) else [note]
        f.box(f"t{i + 1}", 40, y, 360, h, "task", task, notes,
              tsize=13, bsize=11.2, pad=12)
        f.path([(400, y + h / 2), (480, y + h / 2)], arrow_end=True)
        f.box(f"p{i + 1}", 480, y, 680, h, cat, pkg, lines,
              tsize=14, bsize=11.5, pad=12)

    f.legend(966)
    return f


def fig_ggtree_family():
    """The package family map (index.qmd figure).

    Everything is laid out symmetrically around the ggtree box at x = 600,
    with the extensions fed from a single trunk through the gap between the
    two middle boxes of the row above.
    """
    f = Fig("ggtree-family", 1200, 925)

    style = dict(tsize=15, bsize=11, align="center", pad=17,
                 title_color=INK)

    # inputs
    f.box("treeio", 75, 50, 240, 74, "input", "treeio",
          ["tree I/O & treedata"], **style)
    f.box("seqmagick", 885, 50, 240, 74, "input", "seqmagick",
          ["sequence I/O & manipulation"], **style)
    # tree data / layout
    f.box("tidytree", 300, 200, 260, 74, "object", "tidytree",
          ["tidy tree data model"], **style)
    f.box("treelayout", 640, 200, 260, 74, "object", "treelayout",
          ["tree layout coordinates"], **style)
    # core
    f.box("ggtree", 435, 350, 330, 92, "core", "ggtree",
          ["tree visualization, annotation", "& interactive graphics"],
          tsize=15, bsize=11, align="center", pad=26, title_color=INK)
    # extensions and applications, row 1
    f.box("ggtreeDendro", 75, 534, 240, 74, "ext", "ggtreeDendro",
          ["dendrograms & decision trees"], **style)
    f.box("ggtreeExtra", 345, 534, 240, 74, "ext", "ggtreeExtra",
          ["data layers around trees"], **style)
    f.box("ggtreeSpace", 615, 534, 240, 74, "ext", "ggtreeSpace",
          ["phylomorphospace & 2D embeddings"], **style)
    f.box("ggmsa", 885, 534, 240, 74, "ext", "ggmsa",
          ["multiple sequence alignment"], **style)
    # applications, row 2 (four application packages)
    row2 = dict(tsize=15, bsize=11, align="center", pad=17,
                title_color=INK)
    f.box("ggtreeEpi", 75, 662, 240, 84, "ext", "ggtreeEpi",
          ["temporal, geographic &", "epidemiological layers"], **row2)
    f.box("ggtreeClonal", 345, 662, 240, 84, "ext", "ggtreeClonal",
          ["clonal lineage trees &", "clonal evolution"], **row2)
    f.box("MicrobiotaProcess", 615, 662, 240, 84, "ext", "MicrobiotaProcess",
          ["microbiome biomarkers &", "differential taxonomy"], **row2)
    f.box("shinyTempSignal", 885, 662, 240, 84, "app", "shinyTempSignal",
          ["interactive exploration of", "phylogenetic signals"], **row2)
    # R ecosystem strip
    f.box("ecosystem", 75, 790, 1050, 52, "eco",
          "Built on the R ecosystem",
          ["ape · phytools · dplyr · tidyr · tibble · ggplot2 · aplot · "
           "patchwork · ggiraph · Biostrings · other CRAN / Bioconductor packages"],
          tsize=12, bsize=10.5, align="center", pad=8, dashed=True,
          title_color=PALETTE["eco"]["title"], fill="#f7f7f7",
          stroke="#b3b3b3")

    # edges
    f.arrow("e_treeio_tidytree", "treeio", "tidytree",
            [(195, 124), (195, 160), (430, 160), (430, 200)])
    f.arrow("e_tidytree_treelayout", "tidytree", "treelayout",
            [(560, 237), (640, 237)])
    f.arrow("e_tidytree_ggtree", "tidytree", "ggtree",
            [(520, 274), (520, 350)])
    f.arrow("e_treelayout_ggtree", "treelayout", "ggtree",
            [(680, 274), (680, 350)])
    f.arrow("e_seqmagick_ggmsa", "seqmagick", "ggmsa",
            [(1005, 124), (1005, 530)])

    f.arrow("e_ggtree_dendro", "ggtree", "ggtreeDendro",
            [(445, 442), (445, 485), (195, 485), (195, 534)])
    f.arrow("e_ggtree_extra", "ggtree", "ggtreeExtra",
            [(465, 442), (465, 534)])
    f.arrow("e_ggtree_space", "ggtree", "ggtreeSpace",
            [(735, 442), (735, 534)])
    f.arrow("e_ggtree_ggmsa", "ggtree", "ggmsa",
            [(765, 400), (870, 400), (870, 571), (885, 571)])
    f.arrow("e_ggtree_epi", "ggtree", "ggtreeEpi",
            [(600, 442), (600, 638), (195, 638), (195, 662)])
    f.arrow("e_ggtree_clonal", "ggtree", "ggtreeClonal",
            [(600, 442), (600, 638), (465, 638), (465, 662)])
    f.arrow("e_ggtree_microbiota", "ggtree", "MicrobiotaProcess",
            [(600, 442), (600, 638), (735, 638), (735, 662)])
    f.arrow("e_ggtree_shinytemp", "ggtree", "shinyTempSignal",
            [(600, 442), (600, 638), (1005, 638), (1005, 662)])

    # group headings: general-purpose extensions vs application packages
    group_color = "#3a3a3a"
    f.text(50, 482, "General-purpose", 12, group_color, bold=True)
    f.text(50, 498, "extensions", 12, group_color, bold=True)
    f.text(50, 634, "Application packages", 12, group_color, bold=True)

    f.legend(894)
    return f


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
BUILDERS = {
    "tree-representations": fig_tree_representations,
    "data-integration-map": fig_data_integration_map,
    "tree-anatomy-layers": fig_tree_anatomy_layers,
    "ggtreeEpi-overview": fig_ggtreeepi_overview,
    "extension-chooser": fig_extension_chooser,
    "ggtree-family": fig_ggtree_family,
}


def main():
    problems = []
    for name, build in BUILDERS.items():
        fig = build()
        problems.extend(fig.problems)
        fig.save()
        print("wrote", IMG / f"{name}.svg")
        print("wrote", IMG / f"{name}.drawio")
    if problems:
        print("\nTEXT FIT PROBLEMS:")
        for p in problems:
            print(" -", p)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
