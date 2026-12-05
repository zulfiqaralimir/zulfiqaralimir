"""Generate assets/stats.svg and assets/languages.svg from the GitHub API.

Public data only. Needs a token in GITHUB_TOKEN (the Action provides one;
locally:  GITHUB_TOKEN=$(gh auth token) python scripts/update_stats.py).
Replaces github-readme-stats, whose public instance is currently paused.
"""
import json, os, sys, urllib.request
from collections import Counter
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from textpath import outline

USER = "zulfiqaralimir"
OUT = Path(__file__).resolve().parent.parent / "assets"
TOKEN = os.environ.get("GITHUB_TOKEN") or sys.exit("GITHUB_TOKEN not set")
ORB = "Bebas Neue,sans-serif"
SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
BLUE, VIOLET = "#38BDF8", "#22D3EE"
SKIP_LANGS = {"HTML", "CSS", "Jupyter Notebook", "MDX", "Dockerfile", "Shell", "Batchfile", "PowerShell"}


def api(path, data=None):
    req = urllib.request.Request("https://api.github.com" + path, data=data, headers={
        "Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def repos():
    out, page = [], 1
    while True:
        chunk = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        out += chunk
        if len(chunk) < 100:
            return out
        page += 1


def contributions():
    q = {"query": 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions}}}}',
         "variables": {"u": USER}}
    d = api("/graphql", json.dumps(q).encode())
    return d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]


def frame(w, h, title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<defs><linearGradient id="c" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0A1630"/><stop offset="1" stop-color="#0A1A3C"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient></defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="url(#c)" stroke="#1B3350"/>
<text x="24" y="34" font-family="{MONO}" font-size="10.5" letter-spacing="2.2" fill="{BLUE}">{escape(title)}</text>{body}</svg>'''


def main():
    rs = [r for r in repos() if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in rs)
    contrib = contributions()
    metrics = [("Public repositories", len(rs)), ("Stars earned", stars), ("Contributions, last 12 months", contrib)]
    body = ""
    for i, (label, val) in enumerate(metrics):
        y = 78 + i * 38
        body += (f'<text x="24" y="{y}" font-family="{SANS}" font-size="13.5" fill="#9AA6C4">{escape(label)}</text>'
                 f'<text x="376" y="{y}" text-anchor="end" font-family="Bebas Neue,sans-serif" font-size="30" letter-spacing="1" fill="#F1F4FF">{val:,}</text>')
    body += f'<text x="24" y="192" font-family="{MONO}" font-size="10" fill="#5B6585">own public repos, forks excluded · {date.today():%d %b %Y}</text>'
    (OUT / "stats.svg").write_text(outline(frame(400, 210, "GITHUB ACTIVITY", body)), encoding="utf-8")

    langs = Counter()
    for r in rs:
        if r["language"] and not r["private"]:
            data = {k: v for k, v in api(f"/repos/{USER}/{r['name']}/languages").items() if k not in SKIP_LANGS}
            tot = sum(data.values())
            for k, v in data.items():  # each repo counts once, so a committed venv cannot dominate
                langs[k] += v / tot
    top = langs.most_common(6)
    total = sum(v for _, v in top) or 1
    body = ""
    for i, (k, v) in enumerate(top):
        y = 62 + i * 24
        pct = v / total * 100
        body += (f'<text x="24" y="{y + 11}" font-family="{SANS}" font-size="12.5" fill="#C9D3F2">{escape(k)}</text>'
                 f'<rect x="130" y="{y + 2}" width="190" height="8" rx="4" fill="#161E3A"/>'
                 f'<rect x="130" y="{y + 2}" width="{max(190 * v / top[0][1], 6):.0f}" height="8" rx="4" fill="url(#b)"/>'
                 f'<text x="376" y="{y + 11}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="#9AA6C4">{pct:.0f}%</text>')
    body += f'<text x="24" y="{62 + len(top) * 24 + 14}" font-family="{MONO}" font-size="10" fill="#5B6585">share of each public repo, averaged, markup excluded</text>'
    (OUT / "languages.svg").write_text(outline(frame(400, 210, "MOST USED LANGUAGES", body)), encoding="utf-8")
    print("stats:", metrics, "langs:", top)


main()
