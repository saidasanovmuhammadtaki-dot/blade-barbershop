"""Мини-библиотека для рисования элементов BPMN 2.0 в SVG."""
import math
from xml.sax.saxutils import escape

FONT = "Liberation Sans, Arial, Helvetica, sans-serif"
STROKE = "#1f1f1f"
TASK_FILL = "#fff8e7"
EVENT_START = "#e8f5e9"
EVENT_END = "#fdecea"
EVENT_INTER = "#fffde7"
GW_FILL = "#fff3e0"
ACCENT = "#C1272D"


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        lines.append(cur)
    return lines


class Diagram:
    def __init__(self, width, height, title=None):
        self.w, self.h = width, height
        self.parts = []
        self.title = title

    # ---------- текст ----------
    def text(self, x, y, s, size=13, anchor="middle", weight="normal",
             max_chars=None, color=STROKE, italic=False, valign="middle"):
        lines = wrap(s, max_chars) if max_chars else s.split("\n")
        lh = size * 1.2
        if valign == "middle":
            y0 = y - lh * (len(lines) - 1) / 2
        elif valign == "top":
            y0 = y + size * 0.8
        else:  # bottom
            y0 = y - lh * (len(lines) - 1)
        style = "font-style:italic;" if italic else ""
        out = []
        for i, ln in enumerate(lines):
            out.append(
                f'<text x="{x}" y="{y0 + i * lh:.1f}" font-size="{size}" '
                f'text-anchor="{anchor}" dominant-baseline="middle" '
                f'font-weight="{weight}" fill="{color}" style="{style}">'
                f"{escape(ln)}</text>")
        self.parts.append("\n".join(out))

    def caption(self, x, y, s, size=12, color="#555"):
        self.text(x, y, s, size=size, color=color, italic=True, anchor="start")

    # ---------- события ----------
    def event(self, cx, cy, kind="start", icon=None, label=None, r=20,
              label_pos="below", boundary=False):
        if kind == "start":
            fill, sw = EVENT_START, 2
            body = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{STROKE}" stroke-width="{sw}"/>'
        elif kind == "end":
            fill, sw = EVENT_END, 4.5
            body = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{STROKE}" stroke-width="{sw}"/>'
        else:  # промежуточное
            fill = EVENT_INTER
            body = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{STROKE}" stroke-width="1.6"/>'
                    f'<circle cx="{cx}" cy="{cy}" r="{r - 4}" fill="none" stroke="{STROKE}" stroke-width="1.6"/>')
        self.parts.append(body)
        filled = kind in ("end", "throw")
        if icon == "message":
            w, h = r * 0.95, r * 0.65
            x0, y0 = cx - w / 2, cy - h / 2
            f = STROKE if filled else "white"
            line = "white" if filled else STROKE
            self.parts.append(
                f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{f}" stroke="{STROKE}" stroke-width="1.4"/>'
                f'<polyline points="{x0:.1f},{y0:.1f} {cx},{cy + h * 0.05:.1f} {x0 + w:.1f},{y0:.1f}" fill="none" stroke="{line}" stroke-width="1.4"/>')
        elif icon == "timer":
            rr = r * 0.55
            ticks = []
            for k in range(12):
                a = k * math.pi / 6
                ticks.append(
                    f'<line x1="{cx + rr * 0.75 * math.cos(a):.1f}" y1="{cy + rr * 0.75 * math.sin(a):.1f}" '
                    f'x2="{cx + rr * math.cos(a):.1f}" y2="{cy + rr * math.sin(a):.1f}" stroke="{STROKE}" stroke-width="1"/>')
            self.parts.append(
                f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="white" stroke="{STROKE}" stroke-width="1.4"/>'
                + "".join(ticks)
                + f'<polyline points="{cx},{cy - rr * 0.65:.1f} {cx},{cy} {cx + rr * 0.45:.1f},{cy}" fill="none" stroke="{STROKE}" stroke-width="1.4"/>')
        elif icon == "error":
            s = r * 0.5
            pts = [(cx - s, cy + s), (cx - s * 0.35, cy - s), (cx + s * 0.25, cy + s * 0.1),
                   (cx + s, cy - s), (cx + s * 0.35, cy + s), (cx - s * 0.25, cy - s * 0.1)]
            self.parts.append(
                f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{STROKE if filled else "white"}" stroke="{STROKE}" stroke-width="1.3"/>')
        if label:
            if label_pos == "below":
                self.text(cx, cy + r + 8, label, size=12, max_chars=18, valign="top")
            else:
                self.text(cx, cy - r - 8, label, size=12, max_chars=18, valign="bottom")

    # ---------- действия ----------
    def task(self, x, y, label, w=130, h=70, marker=None, kind=None, fill=TASK_FILL):
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="11" fill="{fill}" stroke="{STROKE}" stroke-width="1.8"/>')
        if kind == "user":  # иконка человечка
            ix, iy = x + 12, y + 12
            self.parts.append(
                f'<circle cx="{ix}" cy="{iy - 2}" r="4.2" fill="white" stroke="{STROKE}" stroke-width="1.2"/>'
                f'<path d="M{ix - 7},{iy + 10} Q{ix - 7},{iy + 2} {ix},{iy + 2} Q{ix + 7},{iy + 2} {ix + 7},{iy + 10} Z" fill="white" stroke="{STROKE}" stroke-width="1.2"/>')
        elif kind == "send":
            ix, iy = x + 8, y + 8
            self.parts.append(
                f'<rect x="{ix}" y="{iy}" width="16" height="11" fill="{STROKE}"/>'
                f'<polyline points="{ix},{iy} {ix + 8},{iy + 6} {ix + 16},{iy}" fill="none" stroke="white" stroke-width="1.2"/>')
        elif kind == "service":
            ix, iy = x + 15, y + 15
            self.parts.append(
                f'<circle cx="{ix}" cy="{iy}" r="7" fill="white" stroke="{STROKE}" stroke-width="2.4" stroke-dasharray="3 2"/>'
                f'<circle cx="{ix}" cy="{iy}" r="2.6" fill="white" stroke="{STROKE}" stroke-width="1.2"/>')
        dy = (-4 if marker else 0) + (7 if kind else 0)
        self.text(x + w / 2, y + h / 2 + dy, label, size=13,
                  max_chars=max(8, int(w / 7.6) - (3 if kind else 0)))
        bx, by = x + w / 2, y + h - 14
        if marker == "sub":
            self.parts.append(
                f'<rect x="{bx - 7}" y="{by - 3}" width="14" height="14" fill="white" stroke="{STROKE}" stroke-width="1.3"/>'
                f'<line x1="{bx - 4}" y1="{by + 4}" x2="{bx + 4}" y2="{by + 4}" stroke="{STROKE}" stroke-width="1.5"/>'
                f'<line x1="{bx}" y1="{by}" x2="{bx}" y2="{by + 8}" stroke="{STROKE}" stroke-width="1.5"/>')
        elif marker == "loop":
            self.parts.append(
                f'<path d="M{bx - 4},{by + 10} A6,6 0 1,1 {bx + 4},{by + 10}" fill="none" stroke="{STROKE}" stroke-width="1.6"/>'
                f'<polyline points="{bx + 1},{by + 6} {bx + 4},{by + 10} {bx + 0},{by + 13}" fill="none" stroke="{STROKE}" stroke-width="1.6"/>')
        elif marker == "multi":
            for dx in (-5, 0, 5):
                self.parts.append(
                    f'<line x1="{bx + dx}" y1="{by}" x2="{bx + dx}" y2="{by + 11}" stroke="{STROKE}" stroke-width="1.6"/>')

    # ---------- шлюзы ----------
    def gateway(self, cx, cy, kind="x", label=None, s=26, label_pos="above"):
        pts = f"{cx},{cy - s} {cx + s},{cy} {cx},{cy + s} {cx - s},{cy}"
        self.parts.append(f'<polygon points="{pts}" fill="{GW_FILL}" stroke="{STROKE}" stroke-width="1.8"/>')
        k = s * 0.38
        if kind == "x":
            self.parts.append(
                f'<line x1="{cx - k}" y1="{cy - k}" x2="{cx + k}" y2="{cy + k}" stroke="{STROKE}" stroke-width="4"/>'
                f'<line x1="{cx - k}" y1="{cy + k}" x2="{cx + k}" y2="{cy - k}" stroke="{STROKE}" stroke-width="4"/>')
        elif kind == "+":
            k = s * 0.5
            self.parts.append(
                f'<line x1="{cx - k}" y1="{cy}" x2="{cx + k}" y2="{cy}" stroke="{STROKE}" stroke-width="4"/>'
                f'<line x1="{cx}" y1="{cy - k}" x2="{cx}" y2="{cy + k}" stroke="{STROKE}" stroke-width="4"/>')
        elif kind == "o":
            self.parts.append(
                f'<circle cx="{cx}" cy="{cy}" r="{s * 0.45:.1f}" fill="none" stroke="{STROKE}" stroke-width="3.2"/>')
        if label:
            if label_pos == "above":
                self.text(cx, cy - s - 6, label, size=12, max_chars=20, valign="bottom")
            else:
                self.text(cx, cy + s + 8, label, size=12, max_chars=20, valign="top")

    # ---------- потоки ----------
    @staticmethod
    def _pts(points):
        return " ".join(f"{x},{y}" for x, y in points)

    def seq(self, points, label=None, label_at=None, default=False):
        self.parts.append(
            f'<polyline points="{self._pts(points)}" fill="none" stroke="{STROKE}" stroke-width="1.6" marker-end="url(#seqArrow)"/>')
        if default:  # «поток по умолчанию» — косая черта у начала
            (x1, y1), (x2, y2) = points[0], points[1]
            d = math.hypot(x2 - x1, y2 - y1)
            ux, uy = (x2 - x1) / d, (y2 - y1) / d
            mx, my = x1 + ux * 12, y1 + uy * 12
            self.parts.append(
                f'<line x1="{mx - 6 * ux - 6 * uy:.1f}" y1="{my - 6 * uy + 6 * ux:.1f}" x2="{mx + 6 * ux + 6 * uy:.1f}" y2="{my + 6 * uy - 6 * ux:.1f}" stroke="{STROKE}" stroke-width="1.6"/>')
        if label:
            lx, ly = label_at if label_at else points[0]
            self.text(lx, ly, label, size=12, anchor="start", color="#333")

    def msg(self, points, label=None, label_at=None):
        self.parts.append(
            f'<polyline points="{self._pts(points)}" fill="none" stroke="{STROKE}" stroke-width="1.5" stroke-dasharray="8 5" marker-start="url(#msgStart)" marker-end="url(#msgArrow)"/>')
        if label:
            lx, ly = label_at
            self.text(lx, ly, label, size=12, anchor="start", color="#333", italic=True)

    def assoc(self, points):
        self.parts.append(
            f'<polyline points="{self._pts(points)}" fill="none" stroke="#555" stroke-width="1.5" stroke-dasharray="2 4" stroke-linecap="round"/>')

    # ---------- артефакты и данные ----------
    def annotation(self, x, y, w, h, s):
        self.parts.append(
            f'<path d="M{x + 14},{y} L{x},{y} L{x},{y + h} L{x + 14},{y + h}" fill="none" stroke="{STROKE}" stroke-width="1.6"/>')
        self.text(x + 8, y + h / 2, s, size=12, anchor="start", max_chars=int(w / 6.6))

    def group(self, x, y, w, h, label):
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="#555" stroke-width="1.6" stroke-dasharray="10 4 2 4"/>')
        self.text(x + w / 2, y + 14, label, size=12, weight="bold", color="#444")

    def data_object(self, x, y, label, w=40, h=52, store=False):
        if store:
            self.parts.append(
                f'<path d="M{x},{y + 8} L{x},{y + h - 8} A{w / 2},8 0 0,0 {x + w},{y + h - 8} L{x + w},{y + 8}" fill="#eef4fb" stroke="{STROKE}" stroke-width="1.5"/>'
                f'<ellipse cx="{x + w / 2}" cy="{y + 8}" rx="{w / 2}" ry="8" fill="#eef4fb" stroke="{STROKE}" stroke-width="1.5"/>'
                f'<path d="M{x},{y + 15} A{w / 2},8 0 0,0 {x + w},{y + 15}" fill="none" stroke="{STROKE}" stroke-width="1.2"/>')
        else:
            f = 12
            self.parts.append(
                f'<path d="M{x},{y} L{x + w - f},{y} L{x + w},{y + f} L{x + w},{y + h} L{x},{y + h} Z" fill="#eef4fb" stroke="{STROKE}" stroke-width="1.5"/>'
                f'<polyline points="{x + w - f},{y} {x + w - f},{y + f} {x + w},{y + f}" fill="none" stroke="{STROKE}" stroke-width="1.5"/>')
        self.text(x + w / 2, y + h + 8, label, size=12, max_chars=18, valign="top")

    # ---------- пулы и дорожки ----------
    def pool(self, x, y, w, h, name, lanes=None, head=34):
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="{STROKE}" stroke-width="2"/>'
            f'<line x1="{x + head}" y1="{y}" x2="{x + head}" y2="{y + h}" stroke="{STROKE}" stroke-width="2"/>')
        cx, cy = x + head / 2, y + h / 2
        self.parts.append(
            f'<text x="{cx}" y="{cy}" font-size="14" font-weight="bold" text-anchor="middle" dominant-baseline="middle" '
            f'transform="rotate(-90 {cx} {cy})" fill="{STROKE}">{escape(name)}</text>')
        if lanes:
            ly = y
            for i, (lname, lh) in enumerate(lanes):
                if i > 0:
                    self.parts.append(
                        f'<line x1="{x + head}" y1="{ly}" x2="{x + w}" y2="{ly}" stroke="{STROKE}" stroke-width="1.4"/>')
                lx = x + head + 15
                lcy = ly + lh / 2
                self.parts.append(
                    f'<line x1="{x + head + 30}" y1="{ly}" x2="{x + head + 30}" y2="{ly + lh}" stroke="{STROKE}" stroke-width="1.2"/>'
                    f'<text x="{lx}" y="{lcy}" font-size="12.5" text-anchor="middle" dominant-baseline="middle" '
                    f'transform="rotate(-90 {lx} {lcy})" fill="{STROKE}">{escape(lname)}</text>')
                ly += lh

    def raw(self, s):
        self.parts.append(s)

    # ---------- вывод ----------
    def svg(self):
        defs = f"""<defs>
<marker id="seqArrow" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto">
  <path d="M0,0 L12,6 L0,12 Z" fill="{STROKE}"/></marker>
<marker id="msgArrow" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="13" markerHeight="13" markerUnits="userSpaceOnUse" orient="auto">
  <path d="M0,0 L12,6 L0,12 Z" fill="white" stroke="{STROKE}" stroke-width="1.3"/></marker>
<marker id="msgStart" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="10" markerHeight="10" markerUnits="userSpaceOnUse">
  <circle cx="5" cy="5" r="4" fill="white" stroke="{STROKE}" stroke-width="1.3"/></marker>
</defs>"""
        body = "\n".join(self.parts)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" font-family="{FONT}">\n{defs}\n'
                f'<rect width="100%" height="100%" fill="white"/>\n{body}\n</svg>\n')
