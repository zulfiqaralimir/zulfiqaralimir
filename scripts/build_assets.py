"""Generate the static SVG assets (banner, divider, project cards).

Run:  python scripts/build_assets.py
Edit PROJECTS below to change a card; text is plain SVG, no external fonts.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from textpath import outline

OUT = Path(__file__).resolve().parent.parent / "assets"
SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
BLUE, VIOLET = "#4F8CFF", "#8B5CF6"


def banner():
    W, H = 1280, 320
    pts = [(0, 262), (90, 248), (170, 258), (260, 226), (340, 238), (430, 205), (520, 222),
           (610, 186), (700, 204), (790, 168), (880, 190), (970, 150), (1060, 172), (1150, 130), (1280, 146)]
    pts = [(x, round(305 - (262 - y) * 0.3)) for x, y in pts]  # keep the series below the text
    line = " ".join(f"{x},{y}" for x, y in pts)
    area = f"0,{H} {line} {W},{H}"
    nodes = [(1010, 40), (1090, 70), (1170, 38), (1235, 90), (1150, 102), (1060, 98)]
    edges = [(0, 1), (1, 2), (1, 4), (2, 3), (4, 5), (5, 0), (1, 5), (3, 4)]
    net = "".join(f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}"/>' for a, b in edges)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="3.5"/>' for x, y in nodes)
    lnodes = [(60, 70), (130, 40), (190, 96), (110, 120), (40, 140)]
    ledges = [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (0, 4)]
    lnet = "".join(f'<line x1="{lnodes[a][0]}" y1="{lnodes[a][1]}" x2="{lnodes[b][0]}" y2="{lnodes[b][1]}"/>' for a, b in ledges)
    ldots = "".join(f'<circle cx="{x}" cy="{y}" r="3"/>' for x, y in lnodes)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Zulfiqar Ali Mir: AI Engineer and Quantitative Researcher">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#04060C"/><stop offset="0.55" stop-color="#090D1C"/><stop offset="1" stop-color="#0E0A24"/></linearGradient>
<radialGradient id="g1" cx="0.12" cy="0.2" r="0.55"><stop offset="0" stop-color="{BLUE}" stop-opacity="0.28"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx="0.9" cy="0.85" r="0.6"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0.30"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<linearGradient id="ttl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF"/><stop offset="0.55" stop-color="#C9D8FF"/><stop offset="1" stop-color="#C4B0FF"/></linearGradient>
<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset="0.5" stop-color="{BLUE}" stop-opacity="0.9"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0.9"/></linearGradient>
<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0.16"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#8FA3FF" stroke-opacity="0.06" stroke-width="1"/></pattern>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0.7" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/>
<rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#m)"/>
<polygon points="{area}" fill="url(#ar)"/>
<polyline points="{line}" fill="none" stroke="url(#ln)" stroke-width="1.6" stroke-linejoin="round"/>
<g stroke="{BLUE}" stroke-opacity="0.35" stroke-width="1">{net}</g><g fill="{BLUE}" fill-opacity="0.8">{dots}</g>
<g stroke="{VIOLET}" stroke-opacity="0.3" stroke-width="1">{lnet}</g><g fill="{VIOLET}" fill-opacity="0.8">{ldots}</g>
<text x="640" y="112" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="7" fill="{BLUE}">ZULFIQAR ALI MIR</text>
<text x="640" y="172" text-anchor="middle" font-family="{SANS}" font-size="43" font-weight="700" letter-spacing="3" fill="url(#ttl)">AI ENGINEER &amp; QUANTITATIVE RESEARCHER</text>
<rect x="590" y="196" width="100" height="2" rx="1" fill="url(#ln)"/>
<text x="640" y="236" text-anchor="middle" font-family="{SANS}" font-size="18" fill="#9AA6C4">Building Intelligent Systems at the Intersection of AI, Finance &amp; Quantum Computing.</text>
</svg>'''
    (OUT / "banner.svg").write_text(outline(svg), encoding="utf-8")


def divider():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="24" viewBox="0 0 1280 24" role="presentation">
<defs><linearGradient id="d" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset="0.3" stop-color="{BLUE}" stop-opacity="0.7"/><stop offset="0.7" stop-color="{VIOLET}" stop-opacity="0.7"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient></defs>
<rect x="0" y="11.5" width="1280" height="1" fill="url(#d)"/>
<rect x="636" y="8" width="8" height="8" transform="rotate(45 640 12)" fill="#0B0F1A" stroke="{VIOLET}" stroke-width="1.2"/>
</svg>'''
    (OUT / "divider.svg").write_text(outline(svg), encoding="utf-8")


PROJECTS = [
    dict(file="card-firepulse", cat="GEOSPATIAL AI", title="FirePulse AI",
         desc=["Satellite-based wildfire intelligence and", "visualization platform."],
         tags=["Python", "TypeScript", "MapLibre", "NASA data"], foot="Private repository"),
    dict(file="card-quant-rl", cat="REINFORCEMENT LEARNING", title="Quantitative Trading Research",
         desc=["RL trading agents (PPO, A2C, DDPG) tested against", "classical baselines on PSX equities."],
         tags=["Python", "stable-baselines3", "Custom environments"], foot="View repository  →"),
    dict(file="card-flux-gold", cat="FINANCIAL ANALYTICS", title="Flux Gold Analyser",
         desc=["Gold price tracking and financial analytics", "application with live data, charts and news."],
         tags=["JavaScript", "Chart.js", "Vercel"], foot="View repository  →"),
    dict(file="card-gulf-swf", cat="AGENTIC AI", title="Gulf SWF Filing Agent",
         desc=["Gemini-powered agent that monitors Gulf sovereign", "wealth fund SEC filings via MongoDB MCP."],
         tags=["Python", "Gemini", "MongoDB", "Google ADK"], foot="View repository  →"),
]


def card(p):
    W, H = 410, 196
    x, tags = 24, ""
    for t in p["tags"]:
        w = int(len(t) * 6.9 + 20)
        tags += (f'<rect x="{x}" y="132" width="{w}" height="22" rx="11" fill="#141B33" stroke="#2A3566" stroke-width="1"/>'
                 f'<text x="{x + w / 2}" y="147" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#AFC0FF">{escape(t)}</text>')
        x += w + 8
    desc = "".join(f'<text x="24" y="{92 + i * 20}" font-family="{SANS}" font-size="13.5" fill="#9AA6C4">{escape(l)}</text>'
                   for i, l in enumerate(p["desc"]))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(p['title'])}">
<defs>
<linearGradient id="c" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0B1020"/><stop offset="1" stop-color="#0F0C26"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
</defs>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="url(#c)" stroke="#232C55"/>
<rect x="24" y="0" width="56" height="3" rx="1.5" fill="url(#b)"/>
<text x="24" y="34" font-family="{MONO}" font-size="10.5" letter-spacing="2.2" fill="{BLUE}">{escape(p['cat'])}</text>
<text x="24" y="64" font-family="{SANS}" font-size="21" font-weight="700" fill="#F1F4FF">{escape(p['title'])}</text>
{desc}{tags}
<text x="24" y="182" font-family="{SANS}" font-size="12.5" font-weight="600" fill="{VIOLET if 'Private' not in p['foot'] else '#6B7596'}">{escape(p['foot'])}</text>
</svg>'''
    (OUT / f"{p['file']}.svg").write_text(outline(svg), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    banner(); divider()
    for p in PROJECTS:
        card(p)
    print("assets written to", OUT)
