"""Tiny SVG builder for the knowledge diagrams.

Every element carries a class (styled by css/style.css with the page's theme
tokens) and a light-theme presentation attribute as fallback, so the same file
reads on the web page (light and dark) and as a plain image on GitHub.
"""
from html import escape

FILL = {"": "#eef2f7", "ac": "#e3eefb", "ok": "#e2f4e9", "bad": "#fbe6e5", "warn": "#fdf0dc", "plain": "#ffffff"}
STROKE = {"": "#8593a5", "ac": "#0b63c5", "ok": "#1a7f44", "bad": "#c2302b", "warn": "#a86200", "plain": "#8593a5"}
LINE = {"": "#5b6878", "ac": "#0b63c5", "ok": "#1a7f44", "bad": "#c2302b", "warn": "#a86200"}
TEXT = {"t": "#17202b", "tm": "#5b6878", "ta": "#0b63c5", "tok": "#1a7f44", "tbad": "#c2302b", "twarn": "#a86200"}
LH = 16  # line height for 13px text


class D:
    def __init__(self, name, w, h, label):
        self.name, self.w, self.h, self.label = name, w, h, label
        self.el = []
        self.kinds = set()

    # ---- primitives -------------------------------------------------
    def text(self, x, y, s, cls="t", size=13, anchor="middle", weight=None, halo=False):
        c = f"d-{cls} d-halo" if halo else f"d-{cls}"
        attrs = f'x="{x}" y="{y}" class="{c}" fill="{TEXT[cls]}" font-size="{size}" text-anchor="{anchor}"'
        if weight:
            attrs += f' font-weight="{weight}"'
        if halo:
            attrs += ' stroke="#ffffff" stroke-width="5" stroke-linejoin="round" paint-order="stroke"'
        self.el.append(f"<text {attrs}>{escape(s)}</text>")

    def lines(self, x, y, rows, cls="t", size=13, anchor="middle", weight=None, lh=None):
        lh = lh or (LH if size >= 13 else 14)
        for i, r in enumerate(rows):
            self.text(x, y + i * lh, r, cls, size, anchor, weight)

    def rect(self, x, y, w, h, kind="", rx=8, dash=False, cls="d-box"):
        d = ' stroke-dasharray="5 4"' if dash else ""
        fill = "none" if cls == "d-grp" else FILL[kind]
        c = f"{cls} {kind}".strip()
        self.el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{c}" fill="{fill}" stroke="{STROKE[kind]}" stroke-width="1.3"{d}/>')

    def box(self, x, y, w, h, title, kind="", sub=None, size=13, rx=8, dash=False, tcls=None):
        """Box with centred title lines (bold) and optional muted sub lines."""
        self.rect(x, y, w, h, kind, rx, dash)
        t = title.split("\n") if title else []
        s = sub.split("\n") if sub else []
        th = len(t) * LH + len(s) * 14 + (4 if t and s else 0)
        y0 = y + (h - th) / 2 + 12
        cx = x + w / 2
        tc = tcls or ("ta" if kind == "ac" else "tok" if kind == "ok" else "tbad" if kind == "bad" else "twarn" if kind == "warn" else "t")
        for i, r in enumerate(t):
            self.text(cx, y0 + i * LH, r, tc if i == 0 else "t", size, weight="600" if i == 0 else None)
        y1 = y0 + len(t) * LH + (4 if t else 0)
        for i, r in enumerate(s):
            self.text(cx, y1 + i * 14, r, "tm", 11.5)

    def frame(self, x, y, w, h, title=None, kind=""):
        self.el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="d-grp {kind}" fill="none" stroke="{STROKE[kind]}" stroke-width="1.2" stroke-dasharray="6 4"/>')
        if title:
            self.text(x + 12, y + 18, title, {"": "tm", "ac": "ta", "ok": "tok", "bad": "tbad", "warn": "twarn"}[kind], 12, "start", "600")

    def line(self, pts, kind="", arrow=True, dash=False, label=None, at=None, anchor="middle", start=False, width=1.5, lcls=None):
        self.kinds.add(kind)
        p = " ".join(f"{a},{b}" for a, b in pts)
        mk = f' marker-end="url(#{self.name}-m{kind})"' if arrow else ""
        if start:
            mk += f' marker-start="url(#{self.name}-m{kind})"'
        d = ' stroke-dasharray="5 4"' if dash else ""
        self.el.append(f'<polyline points="{p}" class="d-ln {kind}" fill="none" stroke="{LINE[kind]}" stroke-width="{width}" stroke-linejoin="round"{d}{mk}/>')
        if label:
            if at is None:
                (x1, y1), (x2, y2) = pts[0], pts[-1]
                at = ((x1 + x2) / 2, (y1 + y2) / 2 - 6)
            cls = lcls or {"": "tm", "ac": "ta", "ok": "tok", "bad": "tbad", "warn": "twarn"}[kind]
            for i, r in enumerate(label.split("\n")):
                self.text(at[0], at[1] + i * 14, r, cls, 11.5, anchor, halo=True)

    def raw(self, s):
        self.el.append(s)

    # ---- output -----------------------------------------------------
    def svg(self):
        defs = "".join(
            f'<marker id="{self.name}-m{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" class="d-mk {k}" fill="{LINE[k]}"/></marker>'
            for k in sorted(self.kinds)
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-label="{escape(self.label)}" font-family="system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif">'
            f"<defs>{defs}</defs>"
            f'<rect width="{self.w}" height="{self.h}" class="d-bg" fill="#ffffff"/>' + "".join(self.el) + "</svg>\n"
        )
