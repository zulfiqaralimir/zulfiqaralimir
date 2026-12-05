"""Turn <text> elements in an SVG string into outlined <path> shapes.

SVGs shown through <img> on GitHub cannot load web fonts, so text is outlined
with bundled open-licence fonts (SIL OFL, see scripts/fonts/). Result looks
identical on every device.
"""
import html, re
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONTS = Path(__file__).resolve().parent / "fonts"
FILES = {"display": "PlayfairDisplay[wght].ttf", "body": "Manrope[wght].ttf", "mono": "IBMPlexMono-Regular.ttf", "game": "BebasNeue-Regular.ttf"}
_cache = {}


def _font(role, weight):
    key = (role, weight)
    if key not in _cache:
        f = TTFont(FONTS / FILES[role])
        if "fvar" in f:
            f = instantiateVariableFont(f, {"wght": weight})
        _cache[key] = (f, f.getBestCmap(), f.getGlyphSet(), f["hmtx"], f["head"].unitsPerEm)
    return _cache[key]


def _role(family, size, weight):
    if "Bebas" in family:
        return "game", 400
    if "Mono" in family or "Consolas" in family:
        return "mono", 400
    if weight >= 600 and size >= 18:
        return "display", min(weight, 800)
    return "body", min(max(weight, 300), 800)


def _pick(role, w, ch):
    """Font for one character: the chosen role first, then fall back (Greek, symbols)."""
    for r in [role] + [x for x in ("body", "display", "mono", "game") if x != role]:
        ww = 400 if r in ("mono", "game") else min(max(w, 400), 700)
        f = _font(r, ww)
        if ord(ch) in f[1]:
            return f
    return _font(role, w)


def _outline(attrs, text):
    a = dict(re.findall(r'([\w:-]+)="(.*?)"', attrs))
    size, weight = float(a["font-size"]), int(a.get("font-weight", 400))
    ls = float(a.get("letter-spacing", 0))
    role, w = _role(a["font-family"], size, weight)
    text = html.unescape(text)
    fs = [_pick(role, w, c) for c in text]
    names = [f[1].get(ord(c), ".notdef") for f, c in zip(fs, text)]
    width = sum(f[3][n][0] * size / f[4] + ls for f, n in zip(fs, names)) - (ls if names else 0)
    x = float(a["x"])
    anchor = a.get("text-anchor", "start")
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    y = float(a["y"])
    cmds = []
    for f, n in zip(fs, names):
        sc = size / f[4]
        pen = SVGPathPen(f[2], ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        f[2][n].draw(TransformPen(pen, (sc, 0, 0, -sc, x, y)))
        cmds.append(pen.getCommands())
        x += f[3][n][0] * sc + ls
    label = html.escape(text, quote=True)
    pulse = f'<animate attributeName="opacity" values="0.35;0.95;0.35" dur="{a["data-pulse"]}s" repeatCount="indefinite"/>' if "data-pulse" in a else ""
    extra = "".join(f' {k}="{a[k]}"' for k in ("filter", "opacity") if k in a)
    return f'<path d="{" ".join(cmds)}" fill="{a.get("fill", "#000")}"{extra}><title>{label}</title>{pulse}</path>'


def outline(svg):
    return re.sub(r"<text ([^>]*)>(.*?)</text>", lambda m: _outline(m.group(1), m.group(2)), svg, flags=re.S)


def measure(text, family, size, weight=400, ls=0):
    """Width in px of text set in the font that outline() would pick."""
    role, w = _role(family, size, weight)
    total = 0
    for c in text:
        f = _pick(role, w, c)
        total += f[3][f[1].get(ord(c), ".notdef")][0] * size / f[4] + ls
    return total
