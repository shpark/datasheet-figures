"""Offline SVG and HTML primitives for compact engineering drawings."""

import base64
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "samples"
OUT.mkdir(exist_ok=True)

# Share the exact rendering rules with inline figures. Embed the fonts last so
# the editable SVG geometry is easy to find in a text editor.
css = (ROOT / "figures.css").read_text(encoding="utf-8")
rules = css.split("/* SVG primitives */")[1].split("@media print")[0]
rules = rules.replace(".ds svg", "svg").strip()
paper = """svg { color: #111; background: white; --_paper: white }
@media (prefers-color-scheme: dark) { svg { color: #edf3fb; background: #111; --_paper: #111 } }
@media print { svg { color: black; background: white; --_paper: white } }"""


def font_face(weight, name):
    data = (ROOT / "fonts" / f"open-sans-{name}.woff2").read_bytes()
    encoded = base64.b64encode(data).decode("ascii")
    return (f'@font-face {{font-family:"Open Sans";font-weight:{weight};'
            f'src:url(data:font/woff2;base64,{encoded}) format("woff2")}}\n')


REGULAR = font_face(400, "regular")
SEMIBOLD = font_face(600, "semibold")


def sample(key, title, desc, frame, body):
    """Write a self-contained sample and return its embeddable HTML fragment."""
    x, y, width, height = frame
    attrs = (f'xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {width} {height}" '
             f'role="img" aria-labelledby="{key}-title" aria-describedby="{key}-desc"')
    info = (f'<title id="{key}-title">{escape(title)}</title>\n'
            f'<desc id="{key}-desc">{escape(desc)}</desc>')
    fonts = REGULAR + (SEMIBOLD if 'class="ds-label"' in body else '')
    markup = (f'<svg {attrs} width="{width}" height="{height}">\n{info}\n'
              f'<style>\n{paper}\n{rules}\n</style>\n{body.strip()}\n'
              '<!-- Open Sans v17, Apache 2.0. See fonts/OPEN-SANS-LICENSE.txt. -->\n'
              f'<style>\n{fonts}</style>\n</svg>\n')
    (OUT / f"{key}.svg").write_text(markup, encoding="utf-8")
    return f'<svg {attrs}>\n{info}\n{body.strip()}\n</svg>'


def style(cls):
    return f' class="ds-{cls}"' if cls else ''


def label(x, y, text, cls="", anchor="middle"):
    return (f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}"{style(cls)}>'
            f'{escape(str(text))}</text>\n')


def vertical(x, y, text):
    return (f'<text transform="translate({x:g} {y:g}) rotate(-90)" text-anchor="middle">'
            f'{escape(text)}</text>\n')


def path(d, cls=""):
    return f'<path{style(cls)} d="{d}"/>\n'


def box(x, y, w, h, cls=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"{style(cls)}/>\n'


def dot(x, y, r=3, cls="solid"):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}"{style(cls)}/>\n'


def head(x, y, angle):
    return (f'<path class="ds-solid" transform="translate({x:g} {y:g}) rotate({angle:g})" '
            'd="M0 0L-9 -4V4Z"/>\n')


def arrow(x, y, u, v):
    angle = math.atan2(v-y, u-x)
    ex, ey = u-6*math.cos(angle), v-6*math.sin(angle)
    return path(f"M{x:g} {y:g}L{ex:g} {ey:g}") + head(u, v, math.degrees(angle))


def span(x1, x2, y, text, inside=False):
    s = path(f"M{x1:g} {y-5}v10 M{x2:g} {y-5}v10 M{x1:g} {y}H{x2:g}", "rule")
    s += head(x1, y, 180) + head(x2, y, 0)
    return s + label((x1+x2)/2, y+5 if inside else y-8, text, "note")


def resistor(x, y, upright=False):
    turn = " rotate(90)" if upright else ""
    return (f'<path transform="translate({x} {y}){turn}" '
            'd="M-24 0l4 -8 8 16 8 -16 8 16 8 -16 8 16 4 -8"/>\n')


def ground(x, y):
    return path(f"M{x-12} {y}h24 M{x-7.5} {y+5}h15 M{x-3} {y+10}h6")


def trace(points, cls=""):
    coords = " ".join(f"{x:.2f},{y:.2f}" for x,y in points)
    return f'<polyline{style(cls)} points="{coords}"/>\n'


def axes(left, top, right, bottom, xt, yt, xlabel, ylabel):
    s = ""
    for x, value in xt:
        if x > left:
            s += path(f"M{x:g} {top}V{bottom}", "grid")
        s += path(f"M{x:g} {bottom}v5", "rule") + label(x, bottom+21, value, "num")
    for y, value in yt:
        if y < bottom:
            s += path(f"M{left} {y:g}H{right}", "grid")
        s += path(f"M{left-5} {y:g}h5", "rule") + label(left-10, y+5, value, "num", "end")
    s += path(f"M{left} {top}V{bottom}H{right}")
    return s + label((left+right)/2, bottom+45, xlabel) + vertical(20,(top+bottom)/2,ylabel)


def timing(end, rows, guides, dimensions=()):
    """One time scale for ticks, transitions, reference lines and measurements."""
    def px(t):
        return 120+630*t/end

    s = label(108,18,"Time (ns)","num","end") + path("M120 31H750","rule")
    for i in range(end+1):
        s += label(px(i),18,i,"num") + path(f"M{px(i):g} 24v7","rule")
    bottom = 64 + 60*(len(rows)-1)
    for t in guides:
        s += path(f"M{px(t):g} 31V{bottom+5}", "guide")
    for index, (name, level, edges) in enumerate(rows):
        y = 40 + 60*index
        s += label(108,y+17,name,"","end")
        line = [(120,y+24*(1-level))]
        for t in edges:
            line.extend([(px(t)-4,line[-1][1]), (px(t)+4,y+24*level)])
            level = 1-level
        line.append((750,line[-1][1]))
        s += trace(line)
    for a,b,title in dimensions:
        s += span(px(a),px(b),bottom+31,title)
    return (0,0,760,bottom+(40 if dimensions else 12)), s
