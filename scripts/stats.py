"""Render assets in the banner's style from the GitHub GraphQL API -> <out>/stats.svg.
Public GitLab activity (calendar + projects, no auth) is merged in when GITLAB_USER is set.
CI:     GITHUB_TOKEN=... USERNAME=well-arch GITLAB_USER=well-arch1 python3 scripts/stats.py dist
Local:  STATS_FIXTURE=data.json python3 scripts/stats.py /tmp/out   (same shape as the API's `data`)"""
import datetime as dt
import json
import os
import sys
import urllib.request
from html import escape
from pathlib import Path

QUERY = """query($login: String!) { user(login: $login) {
  contributionsCollection {
    totalCommitContributions totalPullRequestContributions totalIssueContributions restrictedContributionsCount
    contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }
  repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) { totalCount
    nodes { stargazerCount languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
      edges { size node { name color } } } } } } }"""
HIDDEN_LANGS = {"Jupyter Notebook", "HTML", "CSS", "Jinja"}  # notebooks/markup would drown real code by byte size
ACCENT, MONO = "#00D9F5", "'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def fetch(login, token):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
                                 {"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    body = json.load(urllib.request.urlopen(req, timeout=30))
    if "errors" in body:
        sys.exit(f"GraphQL error: {body['errors']}")
    return body["data"]


def get_json(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "profile-stats"}), timeout=30))


def gitlab(user):
    """({date: count}, public project count) from GitLab's public endpoints."""
    uid = get_json(f"https://gitlab.com/api/v4/users?username={user}")[0]["id"]
    return get_json(f"https://gitlab.com/users/{user}/calendar.json"), len(get_json(f"https://gitlab.com/api/v4/users/{uid}/projects?per_page=100"))


def streaks(counts):
    """(current, longest) runs of days with >=1 contribution; today at 0 doesn't break the current run."""
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    tail = counts[:-1] if counts and counts[-1] == 0 else counts
    current = 0
    for c in reversed(tail):
        if not c:
            break
        current += 1
    return current, longest


assert streaks([1, 1, 0, 1, 1, 1, 0]) == (3, 3)
assert streaks([0, 2, 0]) == (1, 1) and streaks([]) == (0, 0) and streaks([1, 0, 0]) == (0, 1)


def render(data, gl_days=None, gl_repos=0):
    u = data["user"]
    cc = u["contributionsCollection"]
    gl_days = gl_days or {}
    # GitHub's calendar sets the 12-month window; GitLab counts are added day by day inside it.
    weeks = [[d["contributionCount"] + gl_days.get(d["date"], 0) for d in w["contributionDays"]]
             for w in cc["contributionCalendar"]["weeks"]]
    days = [c for w in weeks for c in w]
    cur, best = streaks(days)
    repos = u["repositories"]
    langs = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]
            if n["name"] in HIDDEN_LANGS:
                continue
            langs.setdefault(n["name"], [0, n["color"] or "#8b949e"])[0] += e["size"]
    total = sum(v[0] for v in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]

    src = "GitHub + GitLab" if gl_days else "GitHub"
    tiles = [(sum(days), "contributions"),
             (sum(1 for c in days if c), "active days"),
             (best, "best streak (days)"),
             (repos["totalCount"] + gl_repos, "public repos"),
             (len(langs), "languages"),
             (cur, "streak (days)")]
    out = []
    for i, (val, label) in enumerate(tiles):
        x, y = 40 + (i % 3) * 200, 78 + (i // 3) * 92
        out.append(f'<rect x="{x}" y="{y}" width="184" height="78" rx="10" fill="#141a42" stroke="#262d63"/>'
                   f'<text x="{x + 16}" y="{y + 42}" font-size="34" font-weight="700" fill="#e8ebff">{val:,}</text>'
                   f'<text x="{x + 16}" y="{y + 64}" font-size="14" fill="#aab1da">{escape(label)}</text>')

    # Top languages: one stacked bar + legend.
    bx, bw, x = 680, 480, 680
    out.append(f'<text x="{bx}" y="96" font-size="14" fill="#aab1da" letter-spacing="2">TOP LANGUAGES · BY CODE SIZE</text>'
               f'<clipPath id="bar"><rect x="{bx}" y="110" width="{bw}" height="12" rx="6"/></clipPath><g clip-path="url(#bar)">')
    for name, (size, color) in top:
        w = bw * size / total
        out.append(f'<rect x="{x:.1f}" y="110" width="{w + 0.5:.1f}" height="12" fill="{color}"/>')
        x += w
    out.append(f'<rect x="{x:.1f}" y="110" width="{bx + bw - x:.1f}" height="12" fill="#262d63"/></g>')
    for i, (name, (size, color)) in enumerate(top):
        lx, ly = bx + (i % 2) * 240, 160 + (i // 2) * 36
        out.append(f'<circle cx="{lx + 6}" cy="{ly - 4}" r="5" fill="{color}"/>'
                   f'<text x="{lx + 20}" y="{ly}" font-size="16" fill="#e8ebff">{escape(name)}</text>'
                   f'<text x="{lx + 220}" y="{ly}" font-size="16" fill="#aab1da" text-anchor="end">{100 * size / total:.1f}%</text>')

    # Weekly activity: one bar per week, height relative to the busiest week.
    sums = [sum(w) for w in weeks]
    peak = max(sums) or 1
    step = 1120 / max(len(sums), 1)
    out.append(f'<text x="40" y="288" font-size="14" fill="#aab1da" letter-spacing="2">WEEKLY ACTIVITY</text>')
    for i, s in enumerate(sums):
        h = max(2, 56 * s / peak)
        out.append(f'<rect x="{40 + i * step:.1f}" y="{356 - h:.1f}" width="{step - 4:.1f}" height="{h:.1f}" rx="2" '
                   f'fill="{ACCENT if s else "#262d63"}" fill-opacity="{0.35 + 0.65 * s / peak:.2f}"/>')

    today = dt.date.today().isoformat()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="380" viewBox="0 0 1200 380" role="img" aria-label="GitHub statistics: {tiles[0][0]} contributions ({src}) in the last 12 months, {tiles[3][0]} public repositories, top language {escape(top[0][0]) if top else 'n/a'}">
<style>text {{ font-family: {MONO}; }}</style>
<defs><linearGradient id="border" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#00D9F5" stop-opacity=".75"/><stop offset=".5" stop-color="#9B5CFF" stop-opacity=".35"/><stop offset="1" stop-color="#9B5CFF" stop-opacity=".8"/></linearGradient>
<linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0c1130"/><stop offset="1" stop-color="#140b33"/></linearGradient></defs>
<rect x="1" y="1" width="1198" height="378" rx="16" fill="url(#panel)" stroke="url(#border)" stroke-width="2"/>
<text x="40" y="50" font-size="16" fill="{ACCENT}" letter-spacing="2">{src} · last 12 months</text>
<text x="1160" y="50" font-size="14" fill="#6f77a8" text-anchor="end">auto-updated {today}</text>
{"".join(out)}
</svg>
'''


def calendar3d(data, gl_days=None):
    """Isometric 3D contribution calendar: one prism per day, height ~ sqrt(contributions)."""
    gl_days = gl_days or {}
    days = [(d["date"], d["contributionCount"] + gl_days.get(d["date"], 0))
            for w in data["user"]["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    peak = max((c for _, c in days), default=0) or 1
    first = dt.date.fromisoformat(days[0][0]) if days else dt.date.today()
    start = first - dt.timedelta(days=first.isoweekday() % 7)          # Sunday of the first week
    WX, WY, DX, DY, OX, OY = 18.6, 3.1, -11, 7.6, 150, 200          # week / day axis vectors, origin
    cells = []
    for date, c in days:
        delta = (dt.date.fromisoformat(date) - start).days
        cells.append((delta // 7, delta % 7, c))
    cells.sort(key=lambda t: t[0] * WY + t[1] * DY)                  # painter's order: back to front
    pt = lambda x, y: f"{x:.1f},{y:.1f}"
    out = []
    for w, d, c in cells:
        px, py = OX + w * WX + d * DX, OY + w * WY + d * DY
        h = 3 if not c else 10 + 80 * (c / peak) ** 0.5
        k = (c / peak) ** 0.5 if c else 0
        lo, hi = ((0x1e, 0x25, 0x5c), (0x9b, 0x5c, 0xff)) if k < .5 else ((0x9b, 0x5c, 0xff), (0x00, 0xd9, 0xf5))
        t = k * 2 if k < .5 else k * 2 - 1                         # navy -> purple -> cyan
        top = "#" + "".join(f"{int(l + t * (h - l)):02x}" for l, h in zip(lo, hi))
        q = [(px, py), (px + WX * .9, py + WY * .9), (px + WX * .9 + DX * .9, py + WY * .9 + DY * .9), (px + DX * .9, py + DY * .9)]
        up = [(x, y - h) for x, y in q]
        delay = f'{w * 0.035:.2f}s'
        grow = (f'<animateTransform attributeName="transform" type="translate" from="0 {h:.1f}" to="0 0" dur=".6s" begin="{delay}" fill="freeze"/>' if c else "")
        out.append(f'<g>{grow}'
                   f'<polygon points="{" ".join(pt(*p) for p in (up[3], up[2], q[2], q[3]))}" fill="{top}" style="filter:brightness(.55)"/>'
                   f'<polygon points="{" ".join(pt(*p) for p in (up[1], up[2], q[2], q[1]))}" fill="{top}" style="filter:brightness(.75)"/>'
                   f'<polygon points="{" ".join(pt(*p) for p in up)}" fill="{top}"/></g>')
    total = sum(c for _, c in days)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="470" viewBox="0 0 1200 470" role="img" aria-label="3D isometric contribution calendar: {total} contributions over the last 12 months.">
<style>text {{ font-family: {MONO}; }}</style>
<defs><linearGradient id="border" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#00D9F5" stop-opacity=".75"/><stop offset=".5" stop-color="#9B5CFF" stop-opacity=".35"/><stop offset="1" stop-color="#9B5CFF" stop-opacity=".8"/></linearGradient>
<linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0c1130"/><stop offset="1" stop-color="#140b33"/></linearGradient></defs>
<rect x="1" y="1" width="1198" height="468" rx="16" fill="url(#panel)" stroke="url(#border)" stroke-width="2"/>
<text x="40" y="50" font-size="16" fill="{ACCENT}" letter-spacing="4">Contributions in 3D</text>
<text x="1160" y="50" font-size="14" fill="#6f77a8" text-anchor="end">{total} contributions · last 12 months</text>
{"".join(out)}
<text x="1160" y="446" font-size="14" fill="#6f77a8" text-anchor="end">taller = busier day</text>
</svg>
'''


if __name__ == "__main__":
    fixture = os.environ.get("STATS_FIXTURE")
    data = json.loads(Path(fixture).read_text()) if fixture else fetch(os.environ["USERNAME"], os.environ["GITHUB_TOKEN"])
    gl = gitlab(os.environ["GITLAB_USER"]) if os.environ.get("GITLAB_USER") else ({}, 0)
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    out.mkdir(parents=True, exist_ok=True)
    (out / "stats.svg").write_text(render(data, *gl))
    (out / "calendar3d.svg").write_text(calendar3d(data, gl[0]))
    print(f"wrote {out / 'stats.svg'}")
