"""Write the logo kit as SVG: the mark and its cuts, the name lockup, the share image, and a board of
lockup faces to choose from. The name is set in an open-licence face (SIL OFL) and written as
outlines, so no file depends on a font being installed.
usage: uv run --with fonttools --with uharfbuzz kit.py <S path file> <fonts dir> <out dir>"""
import io
import os
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

S = open(sys.argv[1]).read().strip()
FONTS, OUT = sys.argv[2], sys.argv[3]
RED, INK, PAPER, MUTED, NIGHT, CREAM = '#e41f10', '#221e1b', '#fbf9f6', '#6a625b', '#171412', '#efe9e2'
FACES = {
    'fredoka-600': ('Fredoka[wdth,wght].ttf', {'wght': 600, 'wdth': 100}),
    'fredoka-700': ('Fredoka[wdth,wght].ttf', {'wght': 700, 'wdth': 100}),
    'fredoka-500': ('Fredoka[wdth,wght].ttf', {'wght': 500, 'wdth': 100}),
    'nunito-800': ('Nunito[wght].ttf', {'wght': 800}),
    'nunito-900': ('Nunito[wght].ttf', {'wght': 900}),
}
CHOSEN = sys.argv[4] if len(sys.argv) > 4 else 'fredoka-600'
num = lambda v: ('%.2f' % v).rstrip('0').rstrip('.')
_cache = {}


def face(key):
    if key not in _cache:
        file, axes = FACES[key]
        inst = instantiateVariableFont(TTFont(os.path.join(FONTS, file)), axes)
        buf = io.BytesIO()
        inst.save(buf)
        _cache[key] = (inst, hb.Font(hb.Face(buf.getvalue())))
    return _cache[key]


def text(key, s, cap, x, mid):
    """Outline of s with capitals `cap` high, starting at x, the capitals centred on y = mid.
    Returns (path d, width)."""
    inst, hbfont = face(key)
    k = cap / inst['OS/2'].sCapHeight
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {'kern': True, 'liga': False})
    glyphs, order = inst.getGlyphSet(), inst.getGlyphOrder()
    base, pen_x, parts = mid + cap / 2, 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(glyphs, ntos=num)
        glyphs[order[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + (pen_x + pos.x_offset) * k, base - pos.y_offset * k)))
        parts.append(pen.getCommands())
        pen_x += pos.x_advance
    return ''.join(parts), pen_x * k


def svg(body, w=154, h=154, vb=None):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb or "0 0 %s %s" % (num(w), num(h))}">{body}</svg>\n'


def s_path(fill='#fff', scale=1):
    t = '' if scale == 1 else f' transform="translate(77 77) scale({scale}) translate(-77 -77)"'
    return f'<path fill="{fill}"{t} d="{S}"/>'


def disc(fill=RED):
    return f'<circle cx="77" cy="77" r="77" fill="{fill}"/>'


def lockup(key, name_fill=INK, cap=58, gap=40):
    d, w = text(key, 'Sam Doidge', cap, 154 + gap, 77)
    return disc() + s_path() + f'<path fill="{name_fill}" d="{d}"/>', 154 + gap + w


def share(key):
    # 1200 x 630: mark, name and address as one block, 820 wide, centred on paper
    name, nw = text(key, 'Sam Doidge', 58, 194, 62)
    addr, _ = text('fredoka-500', 'samdoidge.com', 17, 196, 118)
    k = 820 / (194 + nw)
    x0, y0 = (1200 - 820) / 2, (630 - 154 * k) / 2
    body = disc() + s_path() + f'<path fill="{INK}" d="{name}"/><path fill="{MUTED}" d="{addr}"/>'
    return f'<rect width="1200" height="630" fill="{PAPER}"/><g transform="translate({num(x0)} {num(y0)}) scale({num(k)})">{body}</g>'


files = {
    'samdoidge-mark.svg': svg(disc() + s_path()),
    'samdoidge-mark-small.svg': svg(disc() + s_path(scale=1.2)),
    'samdoidge-avatar.svg': svg(f'<rect width="154" height="154" fill="{RED}"/>' + s_path()),
    'samdoidge-mark-ink.svg': svg(disc(INK) + s_path()),
    'samdoidge-mark-reversed.svg': svg(disc('#fff') + s_path(RED)),
    'samdoidge-s.svg': svg(s_path(RED), vb='50.69 38.38 52.62 77.25'),
}
body, w = lockup(CHOSEN)
files['samdoidge-lockup.svg'] = svg(body, w, 154)
body, w = lockup(CHOSEN, CREAM)
files['samdoidge-lockup-on-dark.svg'] = svg(body, w, 154)
files['samdoidge-share.svg'] = svg(share(CHOSEN), 1200, 630)
os.makedirs(OUT, exist_ok=True)
for name, s in files.items():
    open(os.path.join(OUT, name), 'w').write(s)
    print(name, len(s))

# a board of faces to choose the lockup from
rows = ''
for key, label in [('fredoka-600', 'Fredoka SemiBold'), ('fredoka-700', 'Fredoka Bold'), ('nunito-800', 'Nunito ExtraBold'), ('nunito-900', 'Nunito Black')]:
    b, w = lockup(key)
    bd, _ = lockup(key, CREAM)
    rows += f'<div class="r"><figure>{svg(b, w, 154)}<figcaption>{label}{" (in the kit)" if key == CHOSEN else ""}</figcaption></figure><figure class="d">{svg(bd, w, 154)}</figure><figure class="s">{svg(b, w, 154)}</figure></div>'
open(os.path.join(OUT, '..', 'board-lockup.html'), 'w').write(f'''<!doctype html><meta charset="utf-8"><title>Lockup board</title>
<style>body{{margin:0;padding:36px 40px;background:{PAPER};color:{INK};font:14px/1.4 system-ui;width:1240px}}
h1{{font:700 13px/1 system-ui;letter-spacing:.09em;text-transform:uppercase;color:{MUTED};margin:0 0 20px}}
.r{{display:flex;gap:36px;align-items:center;margin-bottom:26px}} figure{{margin:0}} figcaption{{color:{MUTED};margin-top:6px}}
figure svg{{display:block;height:92px}} .d{{background:{NIGHT};padding:18px 24px;border-radius:12px}} .d svg{{height:64px}} .s svg{{height:28px}}
img{{display:block;width:760px;border:1px solid #e6e0d8;border-radius:12px;margin-top:8px}}</style>
<h1>Name lockup: four open-licence rounded faces, as outlines</h1>{rows}
<h1 style="margin-top:36px">Share image, 1200 x 630</h1><img src="kit/samdoidge-share.svg">''')
