# Builds themed SVG diagrams for ainovations.net content pages.
# Transparent background so one file reads correctly on both site palettes.
import os, textwrap, html

TEAL   = '#5eead4'
TEAL_D = '#1dc8c6'
GOLD   = '#ffd166'
TEXT   = '#f5fbff'
MUTED  = '#b7cad5'
PANEL  = '#ffffff'
PANEL_O= '0.06'
STROKE = '#ffffff'
STROKE_O= '0.20'
FONT   = "-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,Helvetica,sans-serif"

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'x')  # replaced below

def esc(s): return html.escape(str(s), quote=False)

def wrap(text, width):
    return textwrap.wrap(text, width=width) or ['']

def tspans(lines, x, y, lh, size, fill, weight='400', anchor='middle'):
    out = []
    for i, ln in enumerate(lines):
        out.append(f'<text x="{x}" y="{y + i*lh}" text-anchor="{anchor}" font-family="{FONT}" '
                   f'font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(ln)}</text>')
    return '\n'.join(out)

def header(w, h, title=None):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
         f'<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
         f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{TEAL}"/></marker></defs>\n')
    return s

def flow(steps, note=None, cols=None, w=880):
    """Horizontal/wrapped sequence of steps with arrows."""
    n = len(steps)
    cols = cols or (n if n <= 4 else (n + 1) // 2)
    rows = (n + cols - 1) // cols
    gap, bw = 26, 0
    bw = (w - 40 - gap * (cols - 1)) / cols
    bh = 118
    rgap = 58
    nl = len(wrap(note, max(40, int(w/8.3)))) if note else 0
    h = 30 + rows * bh + (rows - 1) * rgap + ((32 + nl*15) if note else 14)
    s = header(w, h)
    for i, (t, d) in enumerate(steps):
        r, c = divmod(i, cols)
        x = 20 + c * (bw + gap)
        y = 24 + r * (bh + rgap)
        s += (f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="14" '
              f'fill="{PANEL}" fill-opacity="{PANEL_O}" stroke="{STROKE}" stroke-opacity="{STROKE_O}"/>\n')
        s += (f'<circle cx="{x+24:.1f}" cy="{y+24}" r="13" fill="none" stroke="{TEAL}" stroke-width="1.4"/>\n'
              f'<text x="{x+24:.1f}" y="{y+29}" text-anchor="middle" font-family="{FONT}" font-size="13" '
              f'font-weight="700" fill="{TEAL}">{i+1}</text>\n')
        cx = x + bw/2
        tl = wrap(t, max(14, int(bw/9.2)))
        s += tspans(tl, cx, y+58, 19, 15.5, TEXT, '700')
        dl = wrap(d, max(16, int(bw/6.6)))[:3]
        s += tspans(dl, cx, y+58+len(tl)*19+6, 16, 12.8, MUTED)
        # arrow to next
        if i + 1 < n:
            if c + 1 < cols:
                s += (f'<line x1="{x+bw+5:.1f}" y1="{y+bh/2}" x2="{x+bw+gap-6:.1f}" y2="{y+bh/2}" '
                      f'stroke="{TEAL}" stroke-width="1.6" marker-end="url(#ar)"/>\n')
            else:
                yb = y + bh + 14
                x0 = x + bw/2
                x1 = 20 + bw/2
                s += (f'<path d="M {x0:.1f} {y+bh+5} V {yb+10:.1f} H {x1:.1f} V {y+bh+rgap-5:.1f}" '
                      f'fill="none" stroke="{TEAL}" stroke-width="1.5" stroke-opacity="0.65" '
                      f'stroke-dasharray="5 5" marker-end="url(#ar)"/>\n')
    if note:
        s += tspans(wrap(note, max(40, int(w/8.3))), w/2, h-16-(nl-1)*15, 15, 13, MUTED, '400')
    return s + '</svg>\n'

def loop(steps, center, w=880):
    """Cycle of steps around a labelled centre."""
    import math
    h = 440
    cx, cy, R = w/2, h/2, 158
    s = header(w, h)
    s += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{STROKE}" stroke-opacity="{STROKE_O}" stroke-dasharray="5 7"/>\n'
    cl = wrap(center, 18)
    s += tspans(cl, cx, cy - (len(cl)-1)*10 + 6, 21, 16.5, TEAL, '700')
    n = len(steps)
    bw, bh = 212, 86
    for i, (t, d) in enumerate(steps):
        a = -math.pi/2 + i * 2*math.pi/n
        x = cx + R*1.42*math.cos(a) - bw/2
        y = cy + R*0.92*math.sin(a) - bh/2
        x = min(max(x, 8), w - bw - 8)
        y = min(max(y, 8), h - bh - 8)
        s += f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw}" height="{bh}" rx="13" fill="{PANEL}" fill-opacity="{PANEL_O}" stroke="{STROKE}" stroke-opacity="{STROKE_O}"/>\n'
        tl = wrap(t, 24)
        s += tspans(tl, x+bw/2, y+28, 18, 14.5, TEXT, '700')
        s += tspans(wrap(d, 32)[:2], x+bw/2, y+28+len(tl)*18+4, 15, 12.3, MUTED)
    return s + '</svg>\n'

def compare(left_title, left, right_title, right, note=None, w=880):
    rows = max(len(left), len(right))
    h = 92 + rows*34 + (40 if note else 16)
    s = header(w, h)
    colw = (w - 52) / 2
    for j, (ti, items, accent) in enumerate([(left_title, left, MUTED), (right_title, right, TEAL)]):
        x = 20 + j*(colw + 12)
        s += f'<rect x="{x:.1f}" y="18" width="{colw:.1f}" height="{h - (56 if note else 32)}" rx="15" fill="{PANEL}" fill-opacity="{PANEL_O}" stroke="{STROKE}" stroke-opacity="{STROKE_O}"/>\n'
        s += tspans(wrap(ti, 30), x+colw/2, 48, 20, 16, accent, '700')
        for k, it in enumerate(items):
            yy = 86 + k*34
            s += (f'<circle cx="{x+26:.1f}" cy="{yy-5}" r="3.4" fill="{accent}"/>\n')
            s += (f'<text x="{x+42:.1f}" y="{yy}" font-family="{FONT}" font-size="13.4" fill="{TEXT}">'
                  f'{esc(it)}</text>\n')
    if note:
        s += tspans(wrap(note, max(40, int(w/8.3))), w/2, h-14, 15, 13, MUTED)
    return s + '</svg>\n'

def write(name, svg, outdir):
    p = os.path.join(outdir, name)
    open(p, 'w', encoding='utf-8').write(svg)
    print(f'{len(svg):6d}  {p}')


def cycle(steps, note=None, w=880):
    """Horizontal flow with a return arrow: a loop without the dead space of a ring."""
    n = len(steps)
    gap = 24
    bw = (w - 40 - gap*(n-1)) / n
    bh = 126
    nl = len(wrap(note, max(40, int(w/8.6)))) if note else 0
    h = 24 + bh + 60 + ((14 + nl*15) if note else 0)
    s = header(w, h)
    for i, (t, d) in enumerate(steps):
        x = 20 + i*(bw+gap); y = 24
        s += (f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="14" '
              f'fill="{PANEL}" fill-opacity="{PANEL_O}" stroke="{STROKE}" stroke-opacity="{STROKE_O}"/>\n')
        s += (f'<circle cx="{x+24:.1f}" cy="{y+24}" r="13" fill="none" stroke="{TEAL}" stroke-width="1.4"/>\n'
              f'<text x="{x+24:.1f}" y="{y+29}" text-anchor="middle" font-family="{FONT}" font-size="13" '
              f'font-weight="700" fill="{TEAL}">{i+1}</text>\n')
        cx = x + bw/2
        tl = wrap(t, max(13, int(bw/8.8)))
        s += tspans(tl, cx, y+60, 19, 15.5, TEXT, '700')
        s += tspans(wrap(d, max(16, int(bw/6.3)))[:3], cx, y+60+len(tl)*19+6, 16, 12.8, MUTED)
        if i+1 < n:
            s += (f'<line x1="{x+bw+4:.1f}" y1="{y+bh/2}" x2="{x+bw+gap-6:.1f}" y2="{y+bh/2}" '
                  f'stroke="{TEAL}" stroke-width="1.6" marker-end="url(#ar)"/>\n')
    yb = 24 + bh + 38
    xL, xR = 20 + bw/2, 20 + (n-1)*(bw+gap) + bw/2
    s += (f'<path d="M {xR:.1f} {24+bh+6} V {yb:.1f} H {xL:.1f} V {24+bh+8:.1f}" fill="none" '
          f'stroke="{TEAL}" stroke-width="1.5" stroke-opacity="0.7" stroke-dasharray="5 5" '
          f'marker-end="url(#ar)"/>\n')
    if note:
        s += tspans(wrap(note, max(40, int(w/8.6))), w/2, yb+26, 15, 13, MUTED)
    return s + '</svg>\n'


def timeline(rows, ticks, note=None, w=880, label_w=196):
    """Horizontal bars on a shared scale. rows = [(label, start, end, caption)] in tick units."""
    lo, hi = ticks[0][0], ticks[-1][0]
    nl = len(wrap(note, max(40, int(w/8.6)))) if note else 0
    h = 64 + len(rows)*56 + ((22 + nl*15) if note else 10)
    x0 = 20 + label_w
    x1 = w - 22
    span = x1 - x0
    def px(v): return x0 + (v - lo) / (hi - lo) * span
    s = header(w, h)
    for v, lab in ticks:
        X = px(v)
        s += (f'<line x1="{X:.1f}" y1="34" x2="{X:.1f}" y2="{40+len(rows)*56}" stroke="{STROKE}" '
              f'stroke-opacity="0.16" stroke-dasharray="3 5"/>\n')
        s += (f'<text x="{X:.1f}" y="26" text-anchor="middle" font-family="{FONT}" font-size="11.5" '
              f'fill="{MUTED}">{esc(lab)}</text>\n')
    for i, (lab, a, b, cap) in enumerate(rows):
        y = 50 + i*56
        s += (f'<text x="20" y="{y+16}" font-family="{FONT}" font-size="13.6" font-weight="700" '
              f'fill="{TEXT}">{esc(lab)}</text>\n')
        if cap:
            s += (f'<text x="20" y="{y+33}" font-family="{FONT}" font-size="11.6" fill="{MUTED}">'
                  f'{esc(cap)}</text>\n')
        bx, bw2 = px(a), max(px(b) - px(a), 12)
        s += (f'<rect x="{bx:.1f}" y="{y+2}" width="{bw2:.1f}" height="22" rx="11" fill="{TEAL}" '
              f'fill-opacity="0.26" stroke="{TEAL}" stroke-opacity="0.75"/>\n')
    if note:
        s += tspans(wrap(note, max(40, int(w/8.6))), w/2, h-14-(nl-1)*15, 15, 13, MUTED)
    return s + '</svg>\n'


def grid(items, cols=3, w=880, note=None):
    """Cards of (headline, small badge). Badge may be ''."""
    n = len(items)
    rows = (n + cols - 1)//cols
    gap = 18
    bw = (w - 40 - gap*(cols-1))/cols
    bh = 100
    nl = len(wrap(note, max(40, int(w/8.6)))) if note else 0
    h = 22 + rows*bh + (rows-1)*gap + ((20 + nl*15) if note else 10)
    s = header(w, h)
    for i, (head, badge) in enumerate(items):
        r, c = divmod(i, cols)
        x = 20 + c*(bw+gap); y = 22 + r*(bh+gap)
        s += (f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="14" '
              f'fill="{PANEL}" fill-opacity="{PANEL_O}" stroke="{STROKE}" stroke-opacity="{STROKE_O}"/>\n')
        if badge:
            s += (f'<text x="{x+18:.1f}" y="{y+26}" font-family="{FONT}" font-size="10" font-weight="700" '
                  f'letter-spacing="0.9" fill="{TEAL}">{esc(badge)}</text>\n')
        tl = wrap(head, max(15, int(bw/7.4)))[:4]
        yy = y + (52 if badge else 40)
        for k, ln in enumerate(tl):
            s += (f'<text x="{x+18:.1f}" y="{yy + k*20}" font-family="{FONT}" font-size="14.2" '
                  f'font-weight="600" fill="{TEXT}">{esc(ln)}</text>\n')
    if note:
        s += tspans(wrap(note, max(40, int(w/8.6))), w/2, h-12-(nl-1)*15, 15, 13, MUTED)
    return s + '</svg>\n'


def split_badge(s):
    import re as _re
    m = _re.search(r"\s((?:[A-Z0-9%'’,\.]+)(?:\s+[A-Z0-9%'’,\.]+){0,4})$", s)
    if m and len(m.group(1)) >= 4:
        return s[:m.start()].strip(), m.group(1).strip()
    return s.strip(), ''


def scorecard(headers, rows, note=None, w=880, widths=(0.26, 0.52, 0.22)):
    rh = 64
    nl = len(wrap(note, max(40, int(w/8.6)))) if note else 0
    h = 46 + len(rows)*rh + ((20 + nl*15) if note else 12)
    s = header(w, h)
    xs, acc = [], 20.0
    inner = w - 40
    for fr in widths:
        xs.append(acc); acc += inner*fr
    for j, hd in enumerate(headers):
        s += (f'<text x="{xs[j]:.1f}" y="26" font-family="{FONT}" font-size="10.5" font-weight="700" '
              f'letter-spacing="0.9" fill="{MUTED}">{esc(hd.upper())}</text>\n')
    for i, r in enumerate(rows):
        y = 38 + i*rh
        ok = r[2].strip().startswith('✓')
        s += (f'<rect x="20" y="{y}" width="{inner:.1f}" height="{rh-10}" rx="12" fill="{PANEL}" '
              f'fill-opacity="{PANEL_O}" stroke="{STROKE}" stroke-opacity="{STROKE_O}"/>\n')
        s += (f'<rect x="20" y="{y}" width="3.5" height="{rh-10}" rx="2" '
              f'fill="{TEAL if ok else GOLD}" fill-opacity="0.9"/>\n')
        for j, cell in enumerate(r):
            col = TEXT if j == 0 else (TEAL if (j == 2 and ok) else (GOLD if j == 2 else MUTED))
            wt = '700' if j == 0 else '400'
            size = 13.2 if j == 0 else 12.4
            lines = wrap(cell, int((inner*widths[j])/ (6.6 if j else 7.2)))[:2]
            for k, ln in enumerate(lines):
                s += (f'<text x="{xs[j]+14:.1f}" y="{y+23+k*16}" font-family="{FONT}" font-size="{size}" '
                      f'font-weight="{wt}" fill="{col}">{esc(ln)}</text>\n')
    if note:
        s += tspans(wrap(note, max(40, int(w/8.6))), w/2, h-12-(nl-1)*15, 15, 13, MUTED)
    return s + '</svg>\n'
