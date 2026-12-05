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
FILES = {"display": "SpaceGrotesk[wght].ttf", "body": "Inter[opsz,wght].ttf", "mono": "JetBrainsMono[wght].ttf", "game": "Orbitron[wght].ttf"}
_cache = {}


def _font(role, weight):
    key = (role, weight)
    if key not in _cache:
        f = TTFont(FONTS / FILES[role])
        axes = {"wght": weight}
        if role == "body":
            axes["opsz"] = 14
        f = instantiateVariableFont(f, axes)
        _cache[key] = (f, f.getBestCmap(), f.getGlyphSet(), f["hmtx"], f["head"].unitsPerEm)
    return _cache[key]


def _role(family, size, weight):
    if "Orbitron" in family:
        return "game", min(max(weight, 400), 900)
    if "Mono" in family or "Consolas" in family:
        return "mono", min(max(weight, 400), 700)
    if weight >= 600 and size >= 20:
        return "display", min(weight, 700)
    return "body", min(max(weight, 400), 700)


def _outline(attrs, text):
    a = dict(re.findall(r'([\w:-]+)="(.*?)"', attrs))
    size, weight = float(a["font-size"]), int(a.get("font-weight", 400))
    ls = float(a.get("letter-spacing", 0))
    role, w = _role(a["font-family"], size, weight)
    _, cmap, gs, hmtx, upem = _font(role, w)
    text = html.unescape(text)
    sc = size / upem
    names = [cmap.get(ord(c), ".notdef") for c in text]
    width = sum(hmtx[n][0] * sc + ls for n in names) - (ls if names else 0)
    x = float(a["x"])
    anchor = a.get("text-anchor", "start")
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    y = float(a["y"])
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for n in names:
        gs[n].draw(TransformPen(pen, (sc, 0, 0, -sc, x, y)))
        x += hmtx[n][0] * sc + ls
    label = html.escape(text, quote=True)
    pulse = f'<animate attributeName="opacity" values="0.35;0.95;0.35" dur="{a["data-pulse"]}s" repeatCount="indefinite"/>' if "data-pulse" in a else ""
    extra = "".join(f' {k}="{a[k]}"' for k in ("filter", "opacity") if k in a)
    return f'<path d="{pen.getCommands()}" fill="{a.get("fill", "#000")}"{extra}><title>{label}</title>{pulse}</path>'


def outline(svg):
    return re.sub(r"<text ([^>]*)>(.*?)</text>", lambda m: _outline(m.group(1), m.group(2)), svg, flags=re.S)


def measure(text, family, size, weight=400, ls=0):
    """Width in px of text set in the font that outline() would pick."""
    role, w = _role(family, size, weight)
    _, cmap, _, hmtx, upem = _font(role, w)
    return sum(hmtx[cmap.get(ord(c), ".notdef")][0] * size / upem + ls for c in text)
