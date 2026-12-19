# Tiny SVG helper for the Unit 4 guide figures.
from xml.sax.saxutils import escape
FILL = {'b': '#eef3fc', 'g': '#ebf6f1', 'y': '#fbf4e6', 'p': '#f9edf3', 'v': '#f2eefb', 'w': '#ffffff'}
INK = '#1a1d23'

def lines(x, y, s, anchor='middle', fs=14, bold=False, lh=None, color=INK):
    parts = s.split('\n'); lh = lh or fs + 3
    y0 = y - (len(parts) - 1) * lh / 2 + fs * 0.35
    w = ' font-weight="700"' if bold else ''
    out = ''.join(f'<tspan x="{x}" y="{y0 + i * lh:.1f}">{escape(p)}</tspan>' for i, p in enumerate(parts))
    return f'<text text-anchor="{anchor}" font-size="{fs}"{w} fill="{color}">{out}</text>'

class Svg:
    def __init__(s, w, h, label, wide=None):
        s.w, s.h, s.label, s.b = w, h, label, []
        s.wide = (w >= 800) if wide is None else wide
    def box(s, x, y, w, h, t='', f='b', fs=14, bold=False, dash=False, rx=6, sw=1.5):
        d = ' stroke-dasharray="5 4"' if dash else ''
        s.b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{FILL.get(f, f)}" stroke="{INK}" stroke-width="{sw}"{d}/>')
        if t: s.b.append(lines(x + w / 2, y + h / 2, t, fs=fs, bold=bold))
    def text(s, x, y, t, anchor='middle', fs=13, bold=False, color=INK, bg=False):
        if bg and t:
            ls = t.split('\n'); w = max(len(l) for l in ls) * fs * (0.60 if bold else 0.55) + 8; h = len(ls) * (fs + 3) + 2
            x0 = x - w / 2 if anchor == 'middle' else (x if anchor == 'start' else x - w)
            s.b.append(f'<rect x="{x0:.1f}" y="{y - h / 2 + 1:.1f}" width="{w:.1f}" height="{h}" fill="#ffffff"/>')
        s.b.append(lines(x, y, t, anchor, fs, bold, color=color))
    def arrow(s, x1, y1, x2, y2, label=None, lx=None, ly=None, dash=False, both=False, anchor='middle', fs=13, bold=False):
        d = ' stroke-dasharray="5 4"' if dash else ''
        m = ' marker-start="url(#ar)"' if both else ''
        s.b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="1.6"{d} marker-end="url(#ar)"{m}/>')
        if label:
            lx = (x1 + x2) / 2 if lx is None else lx
            ly = (y1 + y2) / 2 - 8 if ly is None else ly
            s.b.append(lines(lx, ly, label, anchor, fs, bold))
    def line(s, x1, y1, x2, y2, dash=False, sw=1.4):
        d = ' stroke-dasharray="5 4"' if dash else ''
        s.b.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="{sw}"{d}/>')
    def poly(s, pts, f='w', dash=False):
        d = ' stroke-dasharray="5 4"' if dash else ''
        s.b.append(f'<polyline points="{pts}" fill="{FILL.get(f, f)}" stroke="{INK}" stroke-width="1.5"{d}/>')
    def render(s, cap=None):
        cls = ' class="wide"' if s.wide else ''
        defs = '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#1a1d23"/></marker></defs>'
        return f'<svg{cls} viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{escape(s.label)}">{defs}<rect width="{s.w}" height="{s.h}" fill="#ffffff"/><g font-family="inherit">{"".join(s.b)}</g></svg>'

def seq(s, xs, names, y0, y1, fills):
    """lifelines: xs positions, names labels; draws head boxes and dashed lines"""
    for x, n, f in zip(xs, names, fills):
        s.box(x - 60, y0 - 36, 120, 34, n, f, bold=True)
        s.line(x, y0, x, y1, dash=True)
