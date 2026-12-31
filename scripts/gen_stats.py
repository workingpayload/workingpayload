#!/usr/bin/env python3
"""Generate assets/stats.svg, a pixel-art scoreboard built from public GitHub data.

Standard library only. Environment:
  GH_USER       GitHub username (default: workingpayload)
  GITHUB_TOKEN  optional, raises the API rate limit
  STATS_JSON    optional path to a saved {"user": {...}, "repos": [...]} file (skips the network)
  STATS_OUT     optional output path (default: ../assets/stats.svg)
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timezone

MINT, DEEP, ICE, DIM = "#4FD1A0", "#12916C", "#E6FFF5", "#6e8f84"
BG, GOLD = "#0d1117", "#F5C542"

F = {}
def add(ch, rows): F[ch] = rows
add('A', [".###.","#...#","#...#","#####","#...#","#...#","#...#"])
add('B', ["####.","#...#","#...#","####.","#...#","#...#","####."])
add('C', [".####","#....","#....","#....","#....","#....",".####"])
add('D', ["####.","#...#","#...#","#...#","#...#","#...#","####."])
add('E', ["#####","#....","#....","####.","#....","#....","#####"])
add('F', ["#####","#....","#....","####.","#....","#....","#...."])
add('G', [".####","#....","#....","#.###","#...#","#...#",".###."])
add('H', ["#...#","#...#","#...#","#####","#...#","#...#","#...#"])
add('I', ["#####","..#..","..#..","..#..","..#..","..#..","#####"])
add('J', ["..###","...#.","...#.","...#.","...#.","#..#.",".##.."])
add('K', ["#...#","#..#.","#.#..","##...","#.#..","#..#.","#...#"])
add('L', ["#....","#....","#....","#....","#....","#....","#####"])
add('M', ["#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#"])
add('N', ["#...#","##..#","#.#.#","#..##","#...#","#...#","#...#"])
add('O', [".###.","#...#","#...#","#...#","#...#","#...#",".###."])
add('P', ["####.","#...#","#...#","####.","#....","#....","#...."])
add('Q', [".###.","#...#","#...#","#...#","#.#.#","#..#.",".##.#"])
add('R', ["####.","#...#","#...#","####.","#.#..","#..#.","#...#"])
add('S', [".####","#....","#....",".###.","....#","....#","####."])
add('T', ["#####","..#..","..#..","..#..","..#..","..#..","..#.."])
add('U', ["#...#","#...#","#...#","#...#","#...#","#...#",".###."])
add('V', ["#...#","#...#","#...#","#...#","#...#",".#.#.","..#.."])
add('W', ["#...#","#...#","#...#","#.#.#","#.#.#","##.##","#...#"])
add('X', ["#...#","#...#",".#.#.","..#..",".#.#.","#...#","#...#"])
add('Y', ["#...#","#...#",".#.#.","..#..","..#..","..#..","..#.."])
add('Z', ["#####","....#","...#.","..#..",".#...","#....","#####"])
add('0', [".###.","#...#","#..##","#.#.#","##..#","#...#",".###."])
add('1', ["..#..",".##..","..#..","..#..","..#..","..#..",".###."])
add('2', [".###.","#...#","....#","...#.","..#..",".#...","#####"])
add('3', ["####.","....#","....#",".###.","....#","....#","####."])
add('4', ["...#.","..##.",".#.#.","#..#.","#####","...#.","...#."])
add('5', ["#####","#....","####.","....#","....#","#...#",".###."])
add('6', [".###.","#....","#....","####.","#...#","#...#",".###."])
add('7', ["#####","....#","...#.","..#..",".#...",".#...",".#..."])
add('8', [".###.","#...#","#...#",".###.","#...#","#...#",".###."])
add('9', [".###.","#...#","#...#",".####","....#","....#",".###."])
add(' ', ["....."]*7)
add('-', [".....",".....",".....","#####",".....",".....","....."])
add('.', [".....",".....",".....",".....",".....",".##..",".##.."])
add(':', [".....",".##..",".##..",".....",".##..",".##..","....."])
add('/', ["....#","....#","...#.","..#..",".#...","#....","#...."])
add('+', [".....","..#..","..#..","#####","..#..","..#..","....."])
add('!', ["..#..","..#..","..#..","..#..","..#..",".....","..#.."])
add('?', [".###.","#...#","....#","...#.","..#..",".....","..#.."])
add('>', ["#....",".#...","..#..","...#.","..#..",".#...","#...."])
add('%', ["##..#","##..#","...#.","..#..",".#...","#..##","#..##"])
add('*', [".....","#.#.#",".###.","#####",".###.","#.#.#","....."])
add("'", ["..#..","..#..",".....",".....",".....",".....","....."])
add(',', [".....",".....",".....",".....",".##..",".##..",".#..."])
add('#', [".#.#.","#####",".#.#.",".#.#.","#####",".#.#.","....."])
add('&', [".##..","#..#.","#.#..",".#...","#.#.#","#..#.",".##.#"])

def tw(s, scale): return (len(s)*6-1)*scale

def pixtext(s, x, y, scale, fill, extra=""):
    d = []
    cx = x
    for ch in s.upper():
        g = F.get(ch, F[' '])
        for r, row in enumerate(g):
            c = 0
            while c < 5:
                if row[c] == '#':
                    c0 = c
                    while c < 5 and row[c] == '#': c += 1
                    d.append(f"M{cx+c0*scale} {y+r*scale}h{(c-c0)*scale}v{scale}h-{(c-c0)*scale}z")
                else: c += 1
        cx += 6*scale
    return f'<path fill="{fill}" {extra} d="{"".join(d)}"/>'


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "scoreboard-generator"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def load(user):
    path = os.environ.get("STATS_JSON")
    if path:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d["user"], d["repos"]
    u = get("https://api.github.com/users/" + user)
    repos, page = [], 1
    while True:
        chunk = get(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner&page={page}")
        repos += chunk
        if len(chunk) < 100:
            break
        page += 1
    return u, repos

def build(u, repos, today):
    own = [r for r in repos if not r.get("fork")]
    stars = sum(r.get("stargazers_count", 0) for r in own)
    forks = sum(r.get("forks_count", 0) for r in own)
    langs = {}
    for r in own:
        l = r.get("language")
        if l and l != "null":
            langs[l] = langs.get(l, 0) + 1
    top = sorted(langs.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    W, H = 960, 270
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges" role="img">',
         f'<title>Scoreboard: {stars} stars, {u.get("public_repos", len(repos))} repos, {forks} forks, {u.get("followers", 0)} followers.</title>',
         f'<defs><pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".22"/></pattern></defs>',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="none" stroke="{MINT}" stroke-width="4"/>',
         f'<rect x="12" y="12" width="{W-24}" height="{H-24}" fill="none" stroke="{DEEP}" stroke-width="2"/>']
    tiles = [("STARS", stars, 36, 36), ("REPOS", u.get("public_repos", len(repos)), 252, 36),
             ("FORKS", forks, 36, 140), ("FOLLOWERS", u.get("followers", 0), 252, 140)]
    for label, val, x, y in tiles:
        s.append(f'<rect x="{x}" y="{y}" width="196" height="92" fill="#0f2a23" stroke="{DEEP}" stroke-width="2"/>')
        s.append(pixtext(str(val), x + 16, y + 14, 5, MINT))
        s.append(pixtext(label, x + 16, y + 62, 2, DIM))
    s.append(pixtext("TOP CLASSES", 500, 40, 2, GOLD))
    mx = max([c for _, c in top] or [1])
    y = 74
    for name, c in top:
        s.append(pixtext(name[:10], 500, y, 2, ICE))
        n = max(1, round(c / mx * 10))
        for i in range(10):
            col = MINT if i < n else "#1b2b27"
            s.append(f'<rect x="640" y="{y-1}" width="14" height="16" fill="{col}" transform="translate({i*18} 0)"/>')
        s.append(pixtext(str(c), 640 + 10 * 18 + 8, y, 2, DIM))
        y += 30
    stamp = "UPDATED " + today
    s.append(pixtext(stamp, W - 36 - tw(stamp, 2), H - 40, 2, DIM))
    s.append(f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="url(#scan)"/>')
    s.append("</svg>")
    return "".join(s)

def main():
    user = os.environ.get("GH_USER", "workingpayload")
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", user):
        sys.exit("invalid GH_USER")
    u, repos = load(user)
    today = os.environ.get("STATS_DATE") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = os.environ.get("STATS_OUT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "stats.svg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(build(u, repos, today))
    print("wrote", os.path.normpath(out))

if __name__ == "__main__":
    main()
