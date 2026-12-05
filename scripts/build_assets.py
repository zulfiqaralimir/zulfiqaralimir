"""Generate the static SVG assets (banner, divider, project cards).

Run:  python scripts/build_assets.py
Edit PROJECTS below to change a card; text is plain SVG, no external fonts.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from textpath import outline, measure

OUT = Path(__file__).resolve().parent.parent / "assets"
SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
BLUE, VIOLET = "#38BDF8", "#22D3EE"
ORB = "Bebas Neue,sans-serif"

import math


def sphere(cx, cy, R, color, dur, n=34, k=3, frames=60, tilt=0.35, phase=0.0):
    """Rotating wireframe network on a sphere: true 3D maths, projected per frame, played with SMIL.

    GitHub renders SMIL in SVGs shown through <img>, so it animates without JavaScript.
    """
    ga = math.pi * (3 - math.sqrt(5))
    pts = []
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - y * y)
        pts.append((math.cos(ga * i) * r, y, math.sin(ga * i) * r))
    edges = set()
    for i, a in enumerate(pts):
        near = sorted(range(n), key=lambda j: sum((a[t] - pts[j][t]) ** 2 for t in range(3)))[1:k + 1]
        edges.update(tuple(sorted((i, j))) for j in near)
    ct, st = math.cos(tilt), math.sin(tilt)

    def frame(f):
        th = phase + 2 * math.pi * f / frames
        c, s_ = math.cos(th), math.sin(th)
        out = []
        for x, y, z in pts:
            x, z = x * c + z * s_, -x * s_ + z * c          # spin about Y
            y, z = y * ct - z * st, y * st + z * ct          # tilt about X
            q = 1 / (1 - 0.22 * z)                           # mild perspective
            out.append((cx + R * x * q, cy + R * y * q, z))
        return out

    fr = [frame(f) for f in range(frames + 1)]

    def vals(fn):
        return ";".join(f"{fn(f):.1f}" for f in fr)

    def anim(attr, v):
        return f'<animate attributeName="{attr}" values="{v}" dur="{dur}s" repeatCount="indefinite"/>'

    g = f'<g stroke="{color}" stroke-width="1" fill="none">'
    for i, j in sorted(edges):
        d = lambda attr, idx, pos: ";".join(f"{f[idx][pos]:.1f}" for f in fr)
        op = ";".join(f"{0.07 + 0.38 * ((f[i][2] + f[j][2]) / 2 + 1) / 2:.2f}" for f in fr)
        g += (f'<line x1="{fr[0][i][0]:.1f}" y1="{fr[0][i][1]:.1f}" x2="{fr[0][j][0]:.1f}" y2="{fr[0][j][1]:.1f}" stroke-opacity="0.3">'
              + anim("x1", d("x1", i, 0)) + anim("y1", d("y1", i, 1)) + anim("x2", d("x2", j, 0)) + anim("y2", d("y2", j, 1))
              + anim("stroke-opacity", op) + '</line>')
    g += f'</g><g fill="{color}">'
    for i in range(n):
        rr = ";".join(f"{1.6 + 1.9 * (f[i][2] + 1) / 2:.2f}" for f in fr)
        op = ";".join(f"{0.25 + 0.75 * (f[i][2] + 1) / 2:.2f}" for f in fr)
        g += (f'<circle cx="{fr[0][i][0]:.1f}" cy="{fr[0][i][1]:.1f}" r="3">'
              + anim("cx", vals(lambda f: f[i][0])) + anim("cy", vals(lambda f: f[i][1]))
              + anim("r", rr) + anim("fill-opacity", op) + '</circle>')
    return g + '</g>'


def banner():
    W, H = 1280, 320
    pts = [(0, 262), (90, 248), (170, 258), (260, 226), (340, 238), (430, 205), (520, 222),
           (610, 186), (700, 204), (790, 168), (880, 190), (970, 150), (1060, 172), (1150, 130), (1280, 146)]
    pts = [(x, round(305 - (262 - y) * 0.3)) for x, y in pts]  # keep the series below the text
    full = list(pts)
    pts = [q for q in pts if q[0] <= 880]
    line = " ".join(f"{x},{y}" for x, y in pts)
    area = f"0,{H} " + " ".join(f"{x},{y}" for x, y in full) + f" {W},{H}"
    import random
    rnd = random.Random(7)
    candles = ""
    prev = 270.0
    for i in range(23):
        x = 905 + i * 16.5
        target = 305 - (x / 1280) * 40 * 1.0
        close = prev + (target - prev) * 0.25 + rnd.uniform(-9, 9)
        close = min(max(close, 252), 308)
        hi = min(prev, close) - rnd.uniform(2, 8)
        lo = max(prev, close) + rnd.uniform(2, 8)
        up = close < prev
        c = "#22D3EE" if up else "#4B6A8A"
        top, h = min(prev, close), max(abs(close - prev), 2)
        candles += (f'<line x1="{x:.1f}" y1="{hi:.1f}" x2="{x:.1f}" y2="{lo:.1f}" stroke="{c}" stroke-opacity="0.7"/>'
                    f'<rect x="{x - 4:.1f}" y="{top:.1f}" width="8" height="{h:.1f}" rx="1" fill="{c}" fill-opacity="0.75"/>')
        prev = close
    nodes = [(1010, 40), (1090, 70), (1170, 38), (1235, 90), (1150, 102), (1060, 98)]
    edges = [(0, 1), (1, 2), (1, 4), (2, 3), (4, 5), (5, 0), (1, 5), (3, 4)]
    net = "".join(f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}"/>' for a, b in edges)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="3.5"/>' for x, y in nodes)
    lnodes = [(60, 70), (130, 40), (190, 96), (110, 120), (40, 140)]
    ledges = [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (0, 4)]
    lnet = "".join(f'<line x1="{lnodes[a][0]}" y1="{lnodes[a][1]}" x2="{lnodes[b][0]}" y2="{lnodes[b][1]}"/>' for a, b in ledges)
    ldots = "".join(f'<circle cx="{x}" cy="{y}" r="3"/>' for x, y in lnodes)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="AI Engineer and Quantitative Researcher. Building intelligent systems at the intersection of AI, finance and quantum computing.">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#02040A"/><stop offset="0.5" stop-color="#060F24"/><stop offset="1" stop-color="#071A3A"/></linearGradient>
<radialGradient id="g1" cx="0.06" cy="0.3" r="0.62"><stop offset="0" stop-color="#22D3EE" stop-opacity="0.42"/><stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx="0.96" cy="0.45" r="0.66"><stop offset="0" stop-color="#0EA5E9" stop-opacity="0.42"/><stop offset="1" stop-color="#0EA5E9" stop-opacity="0"/></radialGradient>
<radialGradient id="g3" cx="0.5" cy="1.05" r="0.55"><stop offset="0" stop-color="#0EA5E9" stop-opacity="0.35"/><stop offset="1" stop-color="#0EA5E9" stop-opacity="0"/></radialGradient>
<linearGradient id="ttl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FF4D6D"/><stop offset="0.17" stop-color="#FF9F43"/><stop offset="0.34" stop-color="#FFD93D"/><stop offset="0.5" stop-color="#3DDC97"/><stop offset="0.67" stop-color="#22D3EE"/><stop offset="0.84" stop-color="#5B8CFF"/><stop offset="1" stop-color="#A06BFF"/></linearGradient>
<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22D3EE"/><stop offset="0.25" stop-color="#38BDF8"/><stop offset="0.5" stop-color="#22D3EE"/><stop offset="0.75" stop-color="#0EA5E9"/><stop offset="1" stop-color="#7DF9FF"/></linearGradient>
<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0.16"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#8FA3FF" stroke-opacity="0.06" stroke-width="1"/></pattern>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0.7" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity="0.28"/></pattern>
<linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7DF9FF" stop-opacity="0"/><stop offset="0.5" stop-color="#7DF9FF" stop-opacity="0.10"/><stop offset="1" stop-color="#7DF9FF" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="7"/></filter>
<linearGradient id="rb" gradientUnits="userSpaceOnUse" x1="515" y1="0" x2="765" y2="0"><stop offset="0" stop-color="#22D3EE"/><stop offset="0.5" stop-color="#22D3EE"/><stop offset="1" stop-color="#0EA5E9"/></linearGradient>
<mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/><rect width="{W}" height="{H}" fill="url(#g3)"/>
<rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#m)"/>
<polygon points="{area}" fill="url(#ar)"/>
<polyline points="{line}" fill="none" stroke="url(#ln)" stroke-width="1.6" stroke-linejoin="round"/>
<g stroke-width="1.3">{candles}</g>
<g opacity="0.9">{sphere(640, 150, 125, "url(#rb)", 60, n=48, k=3)}</g>
<text x="640" y="262" text-anchor="middle" font-family="{MONO}" font-size="12.5" letter-spacing="0.5" fill="#6FDDF0">f(x) = σ(Wx + b)   ×   dS = μS dt + σS dW   ×   |ψ> = α|0> + β|1></text>
<text x="640" y="170" text-anchor="middle" font-family="{ORB}" font-size="54" letter-spacing="5" fill="url(#ttl)" filter="url(#glow)" opacity="0.7" data-pulse="3.2">AI ENGINEER &amp; QUANTITATIVE RESEARCHER</text>
<text x="640" y="170" text-anchor="middle" font-family="{ORB}" font-size="54" letter-spacing="5" fill="url(#ttl)">AI ENGINEER &amp; QUANTITATIVE RESEARCHER</text>
<rect x="590" y="196" width="100" height="2" rx="1" fill="url(#ln)"/>
<clipPath id="subclip"><rect x="262" y="212" width="0" height="34"><animate attributeName="width" values="0;760;760;760" keyTimes="0;0.35;0.9;1" dur="8s" repeatCount="indefinite"/></rect></clipPath>
<g clip-path="url(#subclip)"><text x="640" y="236" text-anchor="middle" font-family="{SANS}" font-size="18" fill="#9AA6C4">Building Intelligent Systems at the Intersection of AI, Finance &amp; Quantum Computing.</text></g>
<rect x="262" y="216" width="2.5" height="24" fill="#7DF9FF"><animate attributeName="x" values="262;1022;1022;1022" keyTimes="0;0.35;0.9;1" dur="8s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.36;0.4;1" dur="8s" repeatCount="indefinite"/></rect>
<rect width="{W}" height="{H}" fill="url(#scan)"/>
<rect y="-60" width="{W}" height="60" fill="url(#sweep)"><animate attributeName="y" values="-60;{H}" dur="5s" repeatCount="indefinite"/></rect>
<g fill="none" stroke-width="2" stroke-linecap="square">
<path d="M10 40V10H40" stroke="#22D3EE"/><path d="M{W-40} 10H{W-10}V40" stroke="#0EA5E9"/>
<path d="M10 {H-40}V{H-10}H40" stroke="#22D3EE"/><path d="M{W-40} {H-10}H{W-10}V{H-40}" stroke="#0EA5E9"/></g>
<text x="640" y="26" text-anchor="middle" font-family="{ORB}" font-size="10" font-weight="600" letter-spacing="4" fill="#7DF9FF">AI × QUANT</text>
</svg>'''
    (OUT / "banner.svg").write_text(outline(svg), encoding="utf-8")


def divider():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="24" viewBox="0 0 1280 24" role="presentation">
<defs><linearGradient id="d" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset="0.3" stop-color="{BLUE}" stop-opacity="0.7"/><stop offset="0.7" stop-color="{VIOLET}" stop-opacity="0.7"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient></defs>
<rect x="0" y="11.5" width="1280" height="1" fill="url(#d)"/>
<rect x="636" y="8" width="8" height="8" transform="rotate(45 640 12)" fill="#0B0F1A" stroke="{VIOLET}" stroke-width="1.2"/>
</svg>'''
    (OUT / "divider.svg").write_text(outline(svg), encoding="utf-8")


ICONS = {'flame': '<path d="M16 3c1 5 7 8 7 15a7 7 0 0 1-14 0c0-3 2-5 3-7 1 2 2 3 3 3 0-4-1-7 1-11z"/>', 'candles': '<path d="M8 5v22M16 3v24M24 7v20"/><rect x="5.5" y="10" width="5" height="9" rx="1"/><rect x="13.5" y="8" width="5" height="12" rx="1"/><rect x="21.5" y="12" width="5" height="8" rx="1"/>', 'gold': '<path d="M4 24l4-9h16l4 9z"/><path d="M10 15l2-6h8l2 6"/>', 'chip': '<rect x="8" y="8" width="16" height="16" rx="3"/><circle cx="16" cy="16" r="3"/><path d="M12 4v4M20 4v4M12 24v4M20 24v4M4 12h4M4 20h4M24 12h4M24 20h4"/>'}

PROJECTS = [
    dict(file="card-firepulse", icon="flame", cat="GEOSPATIAL AI", title="FirePulse AI",
         desc=["Satellite-based wildfire intelligence and", "visualization platform."],
         tags=["Python", "TypeScript", "MapLibre", "NASA data"], foot="Private repository"),
    dict(file="card-quant-rl", icon="candles", cat="REINFORCEMENT LEARNING", title="Quantitative Trading Research",
         desc=["RL trading agents (PPO, A2C, DDPG) tested against", "classical baselines on PSX equities."],
         tags=["Python", "stable-baselines3", "Custom environments"], foot="View repository  →"),
    dict(file="card-flux-gold", icon="gold", cat="FINANCIAL ANALYTICS", title="Flux Gold Analyser",
         desc=["Gold price tracking and financial analytics", "application with live data, charts and news."],
         tags=["JavaScript", "Chart.js", "Vercel"], foot="View repository  →"),
    dict(file="card-gulf-swf", icon="chip", cat="AGENTIC AI", title="Gulf SWF Filing Agent",
         desc=["Gemini-powered agent that monitors Gulf sovereign", "wealth fund SEC filings via MongoDB MCP."],
         tags=["Python", "Gemini", "MongoDB", "Google ADK"], foot="View repository  →"),
]


def card(p):
    W, H = 410, 196
    x, tags = 24, ""
    for t in p["tags"]:
        w = int(len(t) * 6.9 + 20)
        tags += (f'<rect x="{x}" y="132" width="{w}" height="22" rx="11" fill="#141B33" stroke="#1F3A5C" stroke-width="1"/>'
                 f'<text x="{x + w / 2}" y="147" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#AFC0FF">{escape(t)}</text>')
        x += w + 6
    desc = "".join(f'<text x="24" y="{92 + i * 20}" font-family="{SANS}" font-size="13.5" fill="#9AA6C4">{escape(l)}</text>'
                   for i, l in enumerate(p["desc"]))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(p['title'])}">
<defs>
<linearGradient id="c" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0A1630"/><stop offset="1" stop-color="#0A1A3C"/></linearGradient>
<linearGradient id="rbw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FF4D6D"/><stop offset="0.17" stop-color="#FF9F43"/><stop offset="0.34" stop-color="#FFD93D"/><stop offset="0.5" stop-color="#3DDC97"/><stop offset="0.67" stop-color="#22D3EE"/><stop offset="0.84" stop-color="#5B8CFF"/><stop offset="1" stop-color="#A06BFF"/></linearGradient><linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
</defs>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="url(#c)" stroke="#1B3350"/>
<rect x="24" y="0" width="56" height="3" rx="1.5" fill="url(#b)"/>
<g transform="translate(358,18)" fill="none" stroke="url(#b)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[p['icon']]}</g>
<text x="24" y="34" font-family="{MONO}" font-size="10.5" letter-spacing="2.2" fill="{BLUE}">{escape(p['cat'])}</text>
<text x="24" y="64" font-family="{SANS}" font-size="21" font-weight="700" fill="url(#rbw)">{escape(p['title'])}</text>
{desc}{tags}
<text x="24" y="182" font-family="{SANS}" font-size="12.5" font-weight="600" fill="{VIOLET if 'Private' not in p['foot'] else '#6B84A0'}">{escape(p['foot'])}</text>
</svg>'''
    (OUT / f"{p['file']}.svg").write_text(outline(svg), encoding="utf-8")


# ---------- dark section panels (GitHub cannot set a page background) ----------
PW = 830
PANEL_DEFS = f'''<defs><linearGradient id="c" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0A1630"/><stop offset="1" stop-color="#0A1A3C"/></linearGradient>
<linearGradient id="rbw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FF4D6D"/><stop offset="0.17" stop-color="#FF9F43"/><stop offset="0.34" stop-color="#FFD93D"/><stop offset="0.5" stop-color="#3DDC97"/><stop offset="0.67" stop-color="#22D3EE"/><stop offset="0.84" stop-color="#5B8CFF"/><stop offset="1" stop-color="#A06BFF"/></linearGradient><linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22D3EE"/><stop offset="0.5" stop-color="#22D3EE"/><stop offset="1" stop-color="#0EA5E9"/></linearGradient></defs>'''


def wrap(text, family, size, width, weight=400):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if measure(t, family, size, weight) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def panel(h, body, label):
    return outline(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="{h}" viewBox="0 0 {PW} {h}" role="img" aria-label="{escape(label)}">{PANEL_DEFS}
<rect x="0.5" y="0.5" width="{PW - 1}" height="{h - 1}" rx="12" fill="url(#c)" stroke="#1B3350"/>{body}</svg>''')


def headers():
    for n, (key, title) in enumerate([("about", "About"), ("projects", "Featured Projects"), ("research", "Research & Publications"),
                                      ("tech", "Technology Stack"), ("activity", "GitHub Activity"), ("connect", "Contact")], 1):
        tw = measure(title, SANS, 24, 700, -0.2) + 72
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{PW}" height="52" viewBox="0 0 {PW} 52" role="img" aria-label="{escape(title)}">{PANEL_DEFS}
<defs><linearGradient id="f" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22D3EE" stop-opacity="0.7"/><stop offset="1" stop-color="#0EA5E9" stop-opacity="0"/></linearGradient></defs>
<rect x="0.5" y="0.5" width="{PW - 1}" height="51" rx="10" fill="#060F24" stroke="#1B3350"/>
<rect x="0" y="14" width="4" height="24" rx="2" fill="url(#b)"/>
<text x="22" y="37" font-family="{ORB}" font-size="34" letter-spacing="1" fill="url(#rbw)">{n:02d}</text>
<text x="72" y="35" font-family="{SANS}" font-size="24" font-weight="700" letter-spacing="-0.2" fill="url(#rbw)">{escape(title)}</text>
<rect x="{24 + tw + 18:.0f}" y="25.5" width="{PW - 24 - tw - 18 - 24:.0f}" height="1" fill="url(#f)"/></svg>'''
        (OUT / f"hdr-{key}.svg").write_text(outline(svg), encoding="utf-8")


ABOUT_INTRO = "Research prototypes that become working software: models, agents and analytics for markets and economies."
ABOUT_ROWS = [
    ("AI & MACHINE LEARNING", "Machine learning and large-language-model agents, such as a Gemini-powered monitor for sovereign wealth fund filings."),
    ("QUANT FINANCE & RL", "Reinforcement-learning trading agents benchmarked honestly against simple baselines, with costs and survivorship bias handled explicitly."),
    ("FINANCIAL ENGINEERING", "Computable general equilibrium modelling and network analysis of shocks to import-dependent economies such as Pakistan's."),
    ("QUANTUM COMPUTING", "Learning quantum computing with Qiskit."),
]
TECH = [
    ("PROGRAMMING", "#22D3EE", ["Python", "C++", "C", "JavaScript", "TypeScript", "Rust", "Solidity", "SQL"]),
    ("AI / MACHINE LEARNING", "#22D3EE", ["PyTorch", "JAX", "Hugging Face", "Scikit-learn"]),
    ("QUANTITATIVE FINANCE", "#0EA5E9", ["Pandas", "NumPy", "Matplotlib", "TradingView", "Financial Modeling"]),
    ("QUANTUM COMPUTING", "#22D3EE", ["Qiskit"]),
    ("DEVELOPMENT", "#22D3EE", ["React", "Node.js", "Next.js", "AWS", "Vercel", "Git", "GitHub"]),
]
RESEARCH = [
    ("research-hormuz", "Energy Shocks in an Import-Dependent Economy: A CGE Assessment of a Strait of Hormuz Disruption for Pakistan",
     "ECONOMY-WIDE MODELLING", "First full draft complete; target journal not yet chosen"),
    ("research-rivalry", "Strategic Technologies, Industrial Policy, and the Geometry of Global Rivalry",
     "NETWORK ANALYSIS \u00b7 AGENTIC AI GOVERNANCE", "Replication code available; prepared for a Structural Change and Economic Dynamics special issue"),
    ("research-psx", "PSX KSE-30 reinforcement-learning study",
     "REINFORCEMENT LEARNING \u00b7 PORTFOLIOS", "Ongoing research repository with a documented data audit and survivorship-bias caveats"),
    ("research-options", "Pricing Options in Illiquid Markets: Risk-Neutral Valuation with Computational and Algorithmic Trading Models",
     "QUANTITATIVE FINANCE \u00b7 OPTION PRICING", "Code archived on Zenodo, DOI 10.5281/zenodo.17381739"),
]


def panels():
    # about
    body, y = '<rect x="28" y="0" width="56" height="3" rx="1.5" fill="url(#b)"/>', 56
    body += f'<text x="32" y="{y}" font-family="{SANS}" font-size="28" font-weight="700" letter-spacing="-0.3" fill="url(#rbw)">I build AI systems for finance and economics.</text>'
    y += 30
    for ln in wrap(ABOUT_INTRO, SANS, 15.5, PW - 64):
        body += f'<text x="32" y="{y}" font-family="{SANS}" font-size="15.5" fill="#C3CCE6">{escape(ln)}</text>'
        y += 25
    y += 8
    for label, text in ABOUT_ROWS:
        lines = wrap(text, SANS, 14.5, PW - 300)
        h = max(len(lines) * 22, 24)
        body += f'<rect x="32" y="{y}" width="{PW - 64}" height="1" fill="#1B3350"/>'
        body += f'<rect x="32" y="{y + 17}" width="3" height="{h - 4}" rx="1.5" fill="url(#b)"/>'
        body += f'<text x="46" y="{y + 34}" font-family="{ORB}" font-size="19" letter-spacing="2" fill="#22D3EE">{escape(label)}</text>'
        for i, ln in enumerate(lines):
            body += f'<text x="276" y="{y + 32 + i * 22}" font-family="{SANS}" font-size="14.5" fill="#C3CCE6">{escape(ln)}</text>'
        y += h + 24
    (OUT / "panel-about.svg").write_text(panel(y + 4, body, "About: " + ABOUT_INTRO + " " + " ".join(f"{l}: {t}" for l, t in ABOUT_ROWS)), encoding="utf-8")
    # tech
    body, y = '<rect x="28" y="0" width="56" height="3" rx="1.5" fill="url(#b)"/>', 36
    for cat, col, items in TECH:
        body += f'<text x="32" y="{y + 15}" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{col}">{escape(cat)}</text>'
        x = 236
        for it in items:
            w = measure(it, MONO, 12.5) + 22
            body += (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="26" rx="13" fill="#0D1F3A" stroke="{col}" stroke-opacity="0.55"/>'
                     f'<text x="{x + w / 2:.1f}" y="{y + 17.5}" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="#DCE4FF">{escape(it)}</text>')
            x += w + 6
        y += 46
    (OUT / "panel-tech.svg").write_text(panel(y + 4, body, "Technology: " + "; ".join(c.title() for c, _, _ in TECH)), encoding="utf-8")
    # research rows
    for key, title, area, status in RESEARCH:
        tl = wrap(title, SANS, 18, PW - 170, 700)
        sl = wrap(status, SANS, 13, PW - 170)
        body = '<rect x="0" y="14" width="4" height="%d" rx="2" fill="url(#b)"/>' % 40
        y = 34
        body += f'<text x="32" y="{y}" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="#22D3EE">{escape(area)}</text>'
        y += 26
        for ln in tl:
            body += f'<text x="32" y="{y}" font-family="{SANS}" font-size="18" font-weight="700" fill="#F1F4FF">{escape(ln)}</text>'
            y += 25
        y += 1
        for ln in sl:
            body += f'<text x="32" y="{y}" font-family="{SANS}" font-size="13" fill="#9AA6C4">{escape(ln)}</text>'
            y += 20
        num = key and [k for k, *_ in RESEARCH].index(key) + 1
        h = y + 6
        body += f'<text x="{PW - 24}" y="{h / 2 + 28}" text-anchor="end" font-family="{ORB}" font-size="84" fill="url(#rbw)" opacity="0.35">{num:02d}</text>'
        (OUT / f"{key}.svg").write_text(panel(h, body, title + ". " + status), encoding="utf-8")

    # contact / collaboration
    lines = wrap("For research collaboration or project enquiries, message me on LinkedIn.", SANS, 17, PW - 64)
    body = '<rect x="28" y="0" width="56" height="3" rx="1.5" fill="url(#b)"/>'
    y = 52
    for ln in lines:
        body += f'<text x="32" y="{y}" font-family="{SANS}" font-size="17" fill="#DCE4FF">{escape(ln)}</text>'
        y += 28
    body += f'<text x="32" y="{y + 14}" font-family="{ORB}" font-size="22" letter-spacing="3" fill="url(#b)">OPEN LINKEDIN →</text>'
    (OUT / "panel-contact.svg").write_text(panel(y + 40, body, "Contact: for research collaboration or project enquiries, message me on LinkedIn."), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    banner(); divider(); headers(); panels()
    for p in PROJECTS:
        card(p)
    print("assets written to", OUT)
