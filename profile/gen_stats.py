"""GitHub data cards (stats, languages, 3D contribution map), drawn from the GitHub GraphQL API.

Runs daily in .github/workflows/stats.yml. Uses GH_TOKEN: a personal token (repo + read:user)
counts private repositories and contributions; the default Actions token sees public data only.
Local preview with fake data: MOCK=1 python profile/gen_stats.py
"""
import datetime as dt
import json
import os
import random
import urllib.request

from theme import (ACCENT, ACCENT2, BORDER, DIM, GREEN, MONO, MUTED, PANEL2, SANS, TEXT, W, esc,
                   panel, svg, text, write)

OUT = os.path.dirname(os.path.abspath(__file__))
USER = os.environ.get("GH_USER", "joaomarcosribeiretee")
TOKEN = os.environ.get("GH_TOKEN", "")
PRIVATE = os.environ.get("HAS_PRIVATE", "") == "1"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, first: 100, isFork: false) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def mock():
    random.seed(7)
    start = dt.date.today() - dt.timedelta(days=364)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    weeks, day = [], start
    while day <= dt.date.today():
        wk = []
        for _ in range(7):
            if day > dt.date.today():
                break
            c = 0 if random.random() < 0.45 else int(random.expovariate(0.25)) + 1
            wk.append({"date": day.isoformat(), "contributionCount": c})
            day += dt.timedelta(days=1)
        weeks.append({"contributionDays": wk})
    langs = [("TypeScript", "#3178c6", 900), ("Python", "#3572A5", 520), ("JavaScript", "#f1e05a", 300),
             ("CSS", "#663399", 90), ("HTML", "#e34c26", 60), ("Shell", "#89e051", 20)]
    return {
        "repositories": {"totalCount": 24, "nodes": [{"stargazerCount": 3, "languages": {"edges": [
            {"size": s, "node": {"name": n, "color": c}} for n, c, s in langs]}}]},
        "contributionsCollection": {
            "totalCommitContributions": 812, "totalPullRequestContributions": 64,
            "totalIssueContributions": 12, "restrictedContributionsCount": 0,
            "contributionCalendar": {"totalContributions": sum(d["contributionCount"] for w in weeks for d in w["contributionDays"]),
                                     "weeks": weeks}},
    }


def streaks(days):
    longest = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, cur)
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0:
            current += 1
        elif i > 0:  # today may still be empty
            break
    return longest, current


def fmt(n):
    return f"{n:,}".replace(",", ".")


def header(label, note):
    return (text(28, 38, label, 12, ACCENT, MONO, 700, extra='letter-spacing="2"')
            + text(W - 28, 38, note, 11.5, DIM, MONO, 400, "end"))


def stats_card(u, days):
    cc = u["contributionsCollection"]
    longest, current = streaks(days)
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    tiles = [
        (fmt(cc["contributionCalendar"]["totalContributions"]), "contributions", ACCENT),
        (fmt(cc["totalCommitContributions"] + cc["restrictedContributionsCount"]), "commits", GREEN),
        (fmt(cc["totalPullRequestContributions"]), "pull requests", ACCENT),
        (fmt(u["repositories"]["totalCount"]), "repositories", GREEN),
        (f"{longest} days", "longest streak", ACCENT),
        (f"{current} days", "current streak", GREEN),
    ]
    h = 160
    body = [panel(W, h), header("LAST 12 MONTHS ON GITHUB",
                                ("includes private repositories · " if PRIVATE else "") + f"★ {stars} stars")]
    col = (W - 56) / len(tiles)
    for i, (val, lab, color) in enumerate(tiles):
        x = 28 + i * col
        body.append(f'<rect x="{x}" y="66" width="22" height="3" rx="1.5" fill="{color}"/>')
        body.append(text(x, 104, val, 26, TEXT, SANS, 700))
        body.append(text(x, 128, lab, 12, DIM, MONO))
    return svg(W, h, "".join(body), "GitHub stats for the last 12 months")


def langs_card(u):
    total = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            t = total.setdefault(n, [0, e["node"]["color"] or MUTED])
            t[0] += e["size"]
    top = sorted(total.items(), key=lambda kv: -kv[1][0])[:6]
    s = sum(v[0] for _, v in top) or 1
    h = 160
    body = [panel(W, h), header("MOST USED LANGUAGES", "by code size · own repositories")]
    x, bw = 28, W - 56
    body.append(f'<clipPath id="bar"><rect x="28" y="62" width="{bw}" height="10" rx="5"/></clipPath><g clip-path="url(#bar)">')
    for name, (size, color) in top:
        w = bw * size / s
        body.append(f'<rect x="{x}" y="62" width="{w + 0.5}" height="10" fill="{color}"/>')
        x += w
    body.append("</g>")
    col = (W - 56) / 3
    for i, (name, (size, color)) in enumerate(top):
        cx = 28 + (i % 3) * col
        cy = 104 + (i // 3) * 30
        body.append(f'<circle cx="{cx + 6}" cy="{cy - 5}" r="6" fill="{color}"/>')
        body.append(text(cx + 20, cy, name, 15, TEXT, SANS, 600))
        body.append(text(cx + col - 30, cy, f"{100 * size / s:.1f}%", 13, DIM, MONO, 400, "end"))
    return svg(W, h, "".join(body), "Most used languages")


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def shade(c, f):
    return "#" + "".join(f"{round(int(c[i:i + 2], 16) * f):02x}" for i in (1, 3, 5))


def heatmap_card(weeks, days):
    h = 470
    hmax = 46
    counts = [d["contributionCount"] for d in days]
    mx = max(counts) or 1
    active = [c for c in counts if c]
    longest, _ = streaks(days)
    body = [panel(W, h), header("CONTRIBUTIONS IN THE LAST YEAR · 3D",
                                f"{fmt(sum(counts))} contributions")]
    for i, (val, lab, color) in enumerate([
        (str(len(active)), "active days", ACCENT), (f"{longest} days", "longest streak", GREEN),
        (f"{(sum(active) / len(active)) if active else 0:.1f}".replace(".", ","), "avg per active day", ACCENT)]):
        x = 28 + i * 150
        body.append(f'<rect x="{x}" y="58" width="22" height="3" rx="1.5" fill="{color}"/>')
        body.append(text(x, 90, val, 22, TEXT, SANS, 700))
        body.append(text(x, 110, lab, 11.5, DIM, MONO))
    # legend
    lx = W - 200
    body.append(text(lx - 8, 96, "less", 11, DIM, MONO, 400, "end"))
    for k in range(5):
        body.append(f'<rect x="{lx + k * 18}" y="{96 - 6 - k * 3}" width="13" height="{8 + k * 3}" rx="2" '
                    f'fill="{"#1c1c22" if k == 0 else mix(ACCENT2, ACCENT, k / 4)}"/>')
    body.append(text(lx + 96, 96, "more", 11, DIM, MONO))
    cells = []
    for wi, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            di = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7
            cells.append((wi, di, d["contributionCount"], d["date"]))
    cells.sort(key=lambda c: (c[0] + c[1], c[1]))
    sx, wy, dx, dy = 13.4, 3.0, 7.4, 7.6
    ox, oy = 118, 190
    P = lambda wi, di: (ox + wi * sx - di * dx, oy + wi * wy + di * dy)
    pts = lambda p: " ".join(f"{a:.1f},{b:.1f}" for a, b in p)
    months_done = set()
    for wi, di, c, date in cells:
        hh = 2 + (c / mx) ** 0.75 * hmax if c else 1.5
        top = "#1c1c22" if c == 0 else mix(ACCENT2, ACCENT, min(1, (c / mx) ** 0.6))
        e, g = 0.08, 0.92
        a0 = P(wi + e, di + e); a1 = P(wi + g, di + e); a2 = P(wi + g, di + g); a3 = P(wi + e, di + g)
        up = lambda q: (q[0], q[1] - hh)
        body.append(f'<polygon points="{pts([up(a3), up(a2), a2, a3])}" fill="{shade(top, 0.62)}"/>')
        body.append(f'<polygon points="{pts([up(a1), up(a2), a2, a1])}" fill="{shade(top, 0.42)}"/>')
        body.append(f'<polygon points="{pts([up(a0), up(a1), up(a2), up(a3)])}" fill="{top}"/>')
        if di == 6 and date[8:] <= "07" and date[:7] not in months_done:
            months_done.add(date[:7])
            x, y = P(wi, 7)
            body.append(text(x - 4, y + 22, dt.date.fromisoformat(date).strftime("%b").lower(), 11, DIM, MONO))
    for di, name in [(1, "mon"), (3, "wed"), (5, "fri")]:
        x, y = P(0, di + 0.5)
        body.append(text(x - 20, y + 4, name, 11, DIM, MONO, 400, "end"))
    body.append(text(W - 28, h - 22, "height = contributions that day", 11, DIM, MONO, 400, "end"))
    return svg(W, h, "".join(body), "Contributions in the last year in 3D")


def placeholder(title, h):
    body = panel(W, h) + text(W / 2, h / 2 + 5, "syncing with GitHub…", 14, DIM, MONO, 400, "middle")
    return svg(W, h, body, title)


if __name__ == "__main__" and os.environ.get("PLACEHOLDER"):
    write(os.path.join(OUT, "stats.svg"), placeholder("GitHub stats", 160))
    write(os.path.join(OUT, "langs.svg"), placeholder("Most used languages", 160))
    write(os.path.join(OUT, "heatmap-3d.svg"), placeholder("Contributions in 3D", 470))
    raise SystemExit("placeholders ok")

if __name__ == "__main__":
    u = mock() if os.environ.get("MOCK") else fetch()
    weeks = u["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    write(os.path.join(OUT, "stats.svg"), stats_card(u, days))
    write(os.path.join(OUT, "langs.svg"), langs_card(u))
    write(os.path.join(OUT, "heatmap-3d.svg"), heatmap_card(weeks, days))
    print("stats ok", "(mock)" if os.environ.get("MOCK") else "")
