"""Generate every SVG asset for the profile README (two-column layout, 580px column).

Run:  python scripts/build_assets.py
All text is outlined with the bundled fonts (scripts/textpath.py), so it looks the same everywhere.
Edit PROJECTS / ABOUT / TECH / RESEARCH below to change content.
"""
import base64, math, random
from pathlib import Path
from xml.sax.saxutils import escape
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from textpath import outline, measure

OUT = Path(__file__).resolve().parent.parent / "assets"
SANS = "Manrope,sans-serif"      # body
DISP = "Playfair Display,serif"  # headlines (used at weight 700, size >= 18)
ORB = "Bebas Neue,sans-serif"    # caps / numerals
MONO = "IBM Plex Mono,monospace"
CY, VI, PK = "#22D3EE", "#8B5CF6", "#F43F9E"
PW = 580                         # right-column width
CW = 250                         # left-column width

DEFS = f'''<defs>
<linearGradient id="c" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0D1530"/><stop offset="1" stop-color="#170F3C"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CY}"/><stop offset="0.5" stop-color="{VI}"/><stop offset="1" stop-color="{PK}"/></linearGradient>
</defs>'''


def svg_doc(w, h, label, body, rx=12, fill="url(#c)"):
    return outline(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">{DEFS}
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{fill}" stroke="#232C55"/>{body}</svg>''')


def wrap(text, family, size, width, weight=400):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if measure(t, family, size, weight) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def T(x, y, s, family, size, fill, weight=400, ls=0, anchor="start", extra=""):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{x}" y="{y}"{a} font-family="{family}" font-size="{size}" font-weight="{weight}" letter-spacing="{ls}" fill="{fill}"{extra}>{escape(s)}</text>'


ACCENT = '<rect x="24" y="0" width="56" height="3" rx="1.5" fill="url(#b)"/>'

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



# ------------------------------------------------------------------ banner
def banner():
    W, H = PW, 330
    rnd = random.Random(7)
    pts, prev = [], 318.0
    for i in range(15):
        x = i * W / 14
        prev = min(max(prev - 1.6 + rnd.uniform(-7, 7), 296), 322)
        pts.append((x, prev))
    line = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts if x <= 330)
    candles, prev = "", 308.0
    for i in range(14):
        x = 352 + i * 16.5
        close = min(max(prev + rnd.uniform(-9, 8) - 0.6, 288), 322)
        up = close < prev
        c = CY if up else PK
        top, h = min(prev, close), max(abs(close - prev), 2)
        candles += (f'<line x1="{x:.1f}" y1="{top - 5:.1f}" x2="{x:.1f}" y2="{top + h + 5:.1f}" stroke="{c}" stroke-opacity="0.7"/>'
                    f'<rect x="{x - 3.5:.1f}" y="{top:.1f}" width="7" height="{h:.1f}" rx="1" fill="{c}" fill-opacity="0.75"/>')
        prev = close
    title = lambda extra: (f'<text x="{W/2}" y="{{y}}" text-anchor="middle" font-family="{ORB}" font-size="48" letter-spacing="4"{extra}>{{t}}</text>')
    def two(extra):
        return "".join(title(extra).format(y=y, t=t) for y, t in ((142, "AI ENGINEER &amp;"), (190, "QUANTITATIVE RESEARCHER")))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Zulfiqar Ali Mir: AI Engineer and Quantitative Researcher. Building intelligent systems at the intersection of AI, finance and quantum computing.">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#02040A"/><stop offset="0.5" stop-color="#070B1F"/><stop offset="1" stop-color="#150B38"/></linearGradient>
<radialGradient id="g1" cx="0.04" cy="0.3" r="0.7"><stop offset="0" stop-color="{CY}" stop-opacity="0.42"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx="0.98" cy="0.45" r="0.7"><stop offset="0" stop-color="{PK}" stop-opacity="0.42"/><stop offset="1" stop-color="{PK}" stop-opacity="0"/></radialGradient>
<radialGradient id="g3" cx="0.5" cy="1.05" r="0.6"><stop offset="0" stop-color="#7C3AED" stop-opacity="0.35"/><stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
<linearGradient id="ttl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8CF0FF"/><stop offset="0.3" stop-color="#FFFFFF"/><stop offset="0.7" stop-color="#FFFFFF"/><stop offset="1" stop-color="#FFB3DC"/></linearGradient>
<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CY}"/><stop offset="0.25" stop-color="#4F8CFF"/><stop offset="0.5" stop-color="{VI}"/><stop offset="0.75" stop-color="{PK}"/><stop offset="1" stop-color="#FBBF24"/></linearGradient>
<linearGradient id="rb" gradientUnits="userSpaceOnUse" x1="185" y1="0" x2="395" y2="0"><stop offset="0" stop-color="{CY}"/><stop offset="0.5" stop-color="{VI}"/><stop offset="1" stop-color="{PK}"/></linearGradient>
<pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="#8FA3FF" stroke-opacity="0.06"/></pattern>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity="0.28"/></pattern>
<linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7DF9FF" stop-opacity="0"/><stop offset="0.5" stop-color="#7DF9FF" stop-opacity="0.10"/><stop offset="1" stop-color="#7DF9FF" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="6"/></filter>
<clipPath id="r"><rect width="{W}" height="{H}" rx="12"/></clipPath>
<clipPath id="reveal"><rect x="0" y="222" width="0" height="50"><animate attributeName="width" values="0;{W};{W};{W}" keyTimes="0;0.4;0.9;1" dur="8s" repeatCount="indefinite"/></rect></clipPath>
</defs>
<g clip-path="url(#r)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/><rect width="{W}" height="{H}" fill="url(#g3)"/>
<rect width="{W}" height="{H}" fill="url(#grid)" opacity="0.8"/>
<polyline points="{line}" fill="none" stroke="url(#ln)" stroke-width="1.5" stroke-linejoin="round"/>
<g stroke-width="1.2">{candles}</g>
<g opacity="0.85">{sphere(290, 138, 108, "url(#rb)", 60, n=46, k=3)}</g>
{T(W/2, 88, "ZULFIQAR ALI MIR", ORB, 15, "#7DF9FF", ls=8, anchor="middle")}
{two(' fill="#B06CFF" filter="url(#glow)" opacity="0.75" data-pulse="3.2"')}
{two(' fill="url(#ttl)"')}
<rect x="{W/2 - 45}" y="206" width="90" height="2" rx="1" fill="url(#ln)"/>
<g clip-path="url(#reveal)">{T(W/2, 238, "Building Intelligent Systems at the Intersection", SANS, 14, "#A9B4D0", anchor="middle")}{T(W/2, 259, "of AI, Finance & Quantum Computing.", SANS, 14, "#A9B4D0", anchor="middle")}</g>
{T(W/2, 288, "f(x) = σ(Wx + b)   ×   dS = μS dt + σS dW   ×   |ψ> = α|0> + β|1>", MONO, 9.5, "#9C8CF0", anchor="middle")}
<rect width="{W}" height="{H}" fill="url(#scan)"/>
<rect y="-60" width="{W}" height="60" fill="url(#sweep)"><animate attributeName="y" values="-60;{H}" dur="5s" repeatCount="indefinite"/></rect>
</g>
<g fill="none" stroke-width="2" stroke-linecap="square">
<path d="M8 34V8H34" stroke="{CY}"/><path d="M{W-34} 8H{W-8}V34" stroke="{PK}"/>
<path d="M8 {H-34}V{H-8}H34" stroke="{CY}"/><path d="M{W-34} {H-8}H{W-8}V{H-34}" stroke="{PK}"/></g>
{T(W/2, 28, "AI × QUANT", ORB, 14, "#B79CFF", ls=5, anchor="middle")}
</svg>'''
    (OUT / "banner.svg").write_text(outline(svg), encoding="utf-8")


# ------------------------------------------------------------------ left column
EXPERTISE = ["Artificial Intelligence", "Quantitative Finance", "Reinforcement Learning", "Quantum Computing", "Financial Engineering"]
STACK_MINI = ["Python", "TypeScript", "PyTorch", "Qiskit", "React", "Next.js", "SQL"]


def profile_card():
    av = base64.b64encode((OUT / "avatar.jpg").read_bytes()).decode()
    cx = CW / 2
    b = ACCENT.replace('x="24"', 'x="97"')
    b += (f'<circle cx="{cx}" cy="92" r="64" fill="none" stroke="url(#b)" stroke-width="3"/>'
          f'<clipPath id="av"><circle cx="{cx}" cy="92" r="60"/></clipPath>'
          f'<image href="data:image/jpeg;base64,{av}" x="{cx - 60}" y="32" width="120" height="120" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>')
    y = 196
    b += T(cx, y, "Zulfiqar Ali Mir", DISP, 24, "#F4F6FF", 700, anchor="middle"); y += 26
    for ln in ("AI ENGINEER", "QUANTITATIVE RESEARCHER"):
        b += T(cx, y, ln, ORB, 17, CY, ls=3, anchor="middle"); y += 20
    y += 10
    for ln in wrap("Building AI systems for finance and economics: machine learning, reinforcement learning, LLM agents and economy-wide modelling.", SANS, 12.5, CW - 44):
        b += T(cx, y, ln, SANS, 12.5, "#B4BEDA", anchor="middle"); y += 19
    y += 8
    b += f'<rect x="24" y="{y}" width="{CW - 48}" height="1" fill="#232C55"/>'; y += 26
    b += T(24, y, "COMPANY", MONO, 9.5, VI, ls=2); y += 19
    for ln in wrap("Black Iron Quantum AI (Private) Limited", SANS, 13, CW - 48, 600):
        b += T(24, y, ln, SANS, 13, "#E6EBFF", 600); y += 18
    y += 10
    b += f'<rect x="24" y="{y}" width="{CW - 48}" height="1" fill="#232C55"/>'; y += 26
    b += T(24, y, "CORE EXPERTISE", MONO, 9.5, VI, ls=2); y += 22
    for e in EXPERTISE:
        b += f'<circle cx="29" cy="{y - 4}" r="3" fill="url(#b)"/>' + T(42, y, e, SANS, 12.5, "#DCE4FF"); y += 22
    y += 4
    b += f'<rect x="24" y="{y}" width="{CW - 48}" height="1" fill="#232C55"/>'; y += 26
    b += T(24, y, "STACK", MONO, 9.5, VI, ls=2); y += 14
    x, row = 24, y
    for it in STACK_MINI:
        w = measure(it, MONO, 10.5) + 18
        if x + w > CW - 24:
            x, row = 24, row + 28
        b += (f'<rect x="{x}" y="{row}" width="{w:.0f}" height="21" rx="10.5" fill="#141B3A" stroke="{CY}" stroke-opacity="0.45"/>'
              + T(f"{x + w / 2:.1f}", row + 14.5, it, MONO, 10.5, "#DCE4FF", anchor="middle"))
        x += w + 6
    h = row + 21 + 26
    (OUT / "profile-card.svg").write_text(svg_doc(CW, h, "Zulfiqar Ali Mir, AI Engineer and Quantitative Researcher at Black Iron Quantum AI", b), encoding="utf-8")


LINKS = [("link-linkedin", "LINKEDIN", "zulfiqar-ali-mir"), ("link-github", "GITHUB", "zulfiqaralimir"),
         ("link-website", "WEBSITE", "black-iron-quantum-ai")]


def links():
    for key, label, hint in LINKS:
        w, h = 280, 44
        b = (f'<rect x="0" y="9" width="4" height="26" rx="2" fill="url(#b)"/>' + T(22, 28, label, ORB, 19, "#F4F6FF", ls=3)
             + T(w - 40, 27, hint, MONO, 10, "#8A96BD", anchor="end")
             + f'<path d="M{w - 30} 22H{w - 16}M{w - 21} 17l5 5-5 5" fill="none" stroke="url(#b)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
        (OUT / f"{key}.svg").write_text(svg_doc(w, h, label.title(), b, rx=10, fill="#070B1F"), encoding="utf-8")


# ------------------------------------------------------------------ project cards
ICONS = {
    'flame': '<path d="M16 3c1 5 7 8 7 15a7 7 0 0 1-14 0c0-3 2-5 3-7 1 2 2 3 3 3 0-4-1-7 1-11z"/>',
    'candles': '<path d="M8 5v22M16 3v24M24 7v20"/><rect x="5.5" y="10" width="5" height="9" rx="1"/><rect x="13.5" y="8" width="5" height="12" rx="1"/><rect x="21.5" y="12" width="5" height="8" rx="1"/>',
    'gold': '<path d="M4 24l4-9h16l4 9z"/><path d="M10 15l2-6h8l2 6"/>',
    'chip': '<rect x="8" y="8" width="16" height="16" rx="3"/><circle cx="16" cy="16" r="3"/><path d="M12 4v4M20 4v4M12 24v4M20 24v4M4 12h4M4 20h4M24 12h4M24 20h4"/>'}

PROJECTS = [
    dict(file="card-firepulse", icon="flame", cat="GEOSPATIAL AI", title="FirePulse AI",
         desc="Satellite-based wildfire intelligence and visualization platform.",
         tags=["Python", "TypeScript", "MapLibre", "NASA data"], foot="Private repository"),
    dict(file="card-quant-rl", icon="candles", cat="REINFORCEMENT LEARNING", title="Quantitative Trading Research",
         desc="RL trading agents (PPO, A2C, DDPG) tested against classical baselines on PSX equities.",
         tags=["Python", "stable-baselines3", "Custom environments"], foot="View repository  →"),
    dict(file="card-flux-gold", icon="gold", cat="FINANCIAL ANALYTICS", title="Flux Gold Analyser",
         desc="Gold price tracking and financial analytics application with live data, charts and news.",
         tags=["JavaScript", "Chart.js", "Vercel"], foot="View repository  →"),
    dict(file="card-gulf-swf", icon="chip", cat="AGENTIC AI", title="Gulf SWF Filing Agent",
         desc="Gemini-powered agent that monitors Gulf sovereign wealth fund SEC filings via MongoDB MCP.",
         tags=["Python", "Gemini", "MongoDB", "Google ADK"], foot="View repository  →"),
]


def card(p, n):
    b = ACCENT
    b += f'<g transform="translate({PW - 56},16)" fill="none" stroke="url(#b)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[p["icon"]]}</g>'
    b += T(24, 36, p["cat"], MONO, 10, CY, ls=2.2)
    b += T(24, 68, p["title"], DISP, 22, "#F4F6FF", 700)
    y = 94
    for ln in wrap(p["desc"], SANS, 13.5, PW - 100):
        b += T(24, y, ln, SANS, 13.5, "#A9B4D0"); y += 21
    y += 6
    x = 24
    for t in p["tags"]:
        w = measure(t, MONO, 10.5) + 20
        b += (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="22" rx="11" fill="#141B3A" stroke="#2A3566"/>'
              + T(f"{x + w / 2:.1f}", y + 15, t, MONO, 10.5, "#BFCCFF", anchor="middle"))
        x += w + 7
    y += 44
    b += T(24, y, p["foot"], SANS, 12.5, VI if "Private" not in p["foot"] else "#6B7596", 600)
    b += T(PW - 24, y + 6, f"{n:02d}", ORB, 40, "#7C6CF0", anchor="end", extra=' opacity="0.28"')
    (OUT / f"{p['file']}.svg").write_text(svg_doc(PW, y + 20, p["title"] + ". " + p["desc"], b), encoding="utf-8")


# ------------------------------------------------------------------ section headers and panels
def headers():
    for n, (key, title) in enumerate([("about", "About"), ("projects", "Featured Projects"), ("research", "Research & Publications"),
                                      ("tech", "Technology Stack"), ("activity", "GitHub Activity"), ("connect", "Contact")], 1):
        tw = measure(title, DISP, 24, 700, -0.2) + 72
        b = (f'<defs><linearGradient id="f" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{VI}" stop-opacity="0.7"/><stop offset="1" stop-color="{PK}" stop-opacity="0"/></linearGradient></defs>'
             f'<rect x="0" y="14" width="4" height="24" rx="2" fill="url(#b)"/>'
             + T(22, 37, f"{n:02d}", ORB, 34, "url(#b)", ls=1) + T(72, 35, title, DISP, 24, "#F4F6FF", 700, ls=-0.2)
             + f'<rect x="{tw + 14:.0f}" y="25.5" width="{max(PW - tw - 38, 0):.0f}" height="1" fill="url(#f)"/>')
        (OUT / f"hdr-{key}.svg").write_text(svg_doc(PW, 52, title, b, rx=10, fill="#070B1F"), encoding="utf-8")


ABOUT = [
    "My work spans machine learning and reinforcement learning for markets, large-language-model agents, computable general equilibrium modelling, and the web applications that put these tools in front of users. I work at Black Iron Quantum AI, where research prototypes become working software.",
    "Right now I am interested in three questions: how far reinforcement-learning agents can beat simple benchmarks once costs and survivorship bias are handled honestly, how agentic LLM systems can monitor financial filings, and how economy-wide models help explain shocks to import-dependent economies such as Pakistan's. I am also learning quantum computing with Qiskit.",
]
TECH = [
    ("PROGRAMMING", CY, ["Python", "C++", "C", "JavaScript", "TypeScript", "Rust", "Solidity", "SQL"]),
    ("AI / MACHINE LEARNING", VI, ["PyTorch", "JAX", "Hugging Face", "Scikit-learn"]),
    ("QUANTITATIVE FINANCE", PK, ["Pandas", "NumPy", "Matplotlib", "TradingView", "Financial Modeling"]),
    ("QUANTUM COMPUTING", VI, ["Qiskit"]),
    ("DEVELOPMENT", CY, ["React", "Node.js", "Next.js", "AWS", "Vercel", "Git", "GitHub"]),
]
RESEARCH = [
    ("research-hormuz", "Energy Shocks in an Import-Dependent Economy: A CGE Assessment of a Strait of Hormuz Disruption for Pakistan",
     "ECONOMY-WIDE MODELLING", "First full draft complete; target journal not yet chosen"),
    ("research-rivalry", "Strategic Technologies, Industrial Policy, and the Geometry of Global Rivalry",
     "NETWORK ANALYSIS · AGENTIC AI GOVERNANCE", "Replication code available; prepared for a Structural Change and Economic Dynamics special issue"),
    ("research-psx", "PSX KSE-30 reinforcement-learning study",
     "REINFORCEMENT LEARNING · PORTFOLIOS", "Ongoing research repository with a documented data audit and survivorship-bias caveats"),
    ("research-options", "Pricing Options in Illiquid Markets: Risk-Neutral Valuation with Computational and Algorithmic Trading Models",
     "QUANTITATIVE FINANCE · OPTION PRICING", "Code archived on Zenodo, DOI 10.5281/zenodo.17381739"),
]


def panels():
    b, y = ACCENT, 50
    for ln in wrap("I build AI systems for finance and economics.", DISP, 26, PW - 48, 700):
        b += T(24, y, ln, DISP, 26, "url(#b)", 700, ls=-0.2); y += 32
    y += 2
    for para in ABOUT:
        for ln in wrap(para, SANS, 14, PW - 48):
            b += T(24, y, ln, SANS, 14, "#C3CCE6"); y += 23
        y += 9
    (OUT / "panel-about.svg").write_text(svg_doc(PW, y - 2, "About: I build AI systems for finance and economics, spanning machine learning, reinforcement learning, LLM agents and economy-wide modelling, at Black Iron Quantum AI.", b), encoding="utf-8")

    b, y = ACCENT, 38
    for cat, col, items in TECH:
        b += T(24, y, cat, MONO, 10, col, ls=2); y += 12
        x = 24
        for it in items:
            w = measure(it, MONO, 11.5) + 22
            if x + w > PW - 24:
                x, y = 24, y + 30
            b += (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="25" rx="12.5" fill="#141B3A" stroke="{col}" stroke-opacity="0.55"/>'
                  + T(f"{x + w / 2:.1f}", y + 17, it, MONO, 11.5, "#DCE4FF", anchor="middle"))
            x += w + 6
        y += 46
    (OUT / "panel-tech.svg").write_text(svg_doc(PW, y - 8, "Technology: " + "; ".join(f"{c.title()}: {', '.join(i)}" for c, _, i in TECH), b), encoding="utf-8")

    for n, (key, title, area, status) in enumerate(RESEARCH, 1):
        b = '<rect x="0" y="14" width="4" height="40" rx="2" fill="url(#b)"/>'
        y = 34
        b += T(24, y, area, MONO, 9.5, CY, ls=2); y += 25
        for ln in wrap(title, DISP, 17, PW - 140, 700):
            b += T(24, y, ln, DISP, 17, "#F4F6FF", 700); y += 24
        y += 1
        for ln in wrap(status, SANS, 12.5, PW - 140):
            b += T(24, y, ln, SANS, 12.5, "#9AA6C4"); y += 19
        h = y + 8
        b += T(PW - 22, h / 2 + 26, f"{n:02d}", ORB, 76, "#7C6CF0", anchor="end", extra=' opacity="0.22"')
        (OUT / f"{key}.svg").write_text(svg_doc(PW, h, title + ". " + status, b), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    banner(); profile_card(); links(); headers(); panels()
    for i, p in enumerate(PROJECTS, 1):
        card(p, i)
    print("assets written to", OUT)
