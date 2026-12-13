"""Draw the profile's stats card (contributions, streaks, commits, stars, languages) from the GitHub API.

Runs daily in GitHub Actions (see .github/workflows/stats.yml):
    GITHUB_TOKEN=... python scripts/stats.py amannraj0
Writes assets/stats-{dark,light}.svg and assets/trophies-{dark,light}.svg. Standard library only.
"""

import datetime as dt
import json
import os
import sys
import urllib.request
from html import escape

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "amannraj0"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
SKIP_LANGS = {"HTML", "CSS", "Dockerfile", "Makefile", "Shell", "Procfile", "Jupyter Notebook", "MDX"}

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes { name stargazerCount languages(first: 12, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
    contributionsCollection {
      totalCommitContributions totalPullRequestContributions totalIssueContributions restrictedContributionsCount
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount date } } }
    }
  }
}"""


def fetch() -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def streaks(days: list[dict]) -> tuple[int, int, int]:
    """(current, longest, active days). Today without a contribution yet doesn't break the current streak."""
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    i = len(counts) - 1
    if counts and counts[i] == 0:
        i -= 1
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    return current, longest, sum(1 for c in counts if c)


def summarise(u: dict) -> dict:
    cc = u["contributionsCollection"]
    weeks = cc["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    current, longest, active = streaks(days)
    langs: dict[str, list] = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name in SKIP_LANGS:
                continue
            langs.setdefault(name, [0, e["node"]["color"] or "#8b96c4"])[0] += e["size"]
    total = sum(v[0] for v in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "prs": cc["totalPullRequestContributions"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "current": current,
        "longest": longest,
        "active": active,
        "weekly": [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks][-52:],
        "langs": [(n, v[1], v[0] / total) for n, (v) in top],
        "lang_count": sum(1 for v in langs.values() if v[0] / total >= 0.02),
        "updated": dt.datetime.now(dt.UTC).strftime("%d %b %Y"),
    }


THEMES = {
    "dark": dict(bg="#111833", line="#2a3566", text="#e8ecff", muted="#8b96c4", accent="#43e5a0", accent2="#9b8cff", track="#1b2447"),
    "light": dict(bg="#ffffff", line="#d5dbf0", text="#141a33", muted="#5b6690", accent="#0f9f6e", accent2="#6a5ae0", track="#eef1fa"),
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"


def svg(s: dict, t: dict) -> str:
    W, H = 1200, 330
    tiles = [
        ("Contributions this year", f"{s['contributions']:,}", t["text"]),
        ("Current streak", f"{s['current']} day{'s' if s['current'] != 1 else ''}", t["accent"]),
        ("Longest streak", f"{s['longest']} days", t["text"]),
        ("Commits this year", f"{s['commits']:,}", t["text"]),
        ("Public repositories", f"{s['repos']}", t["text"]),
        ("Stars earned", f"{s['stars']}", t["text"]),
    ]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub stats for {LOGIN}">']
    out.append(
        f"<style>.l{{font:500 15px {FONT};fill:{t['muted']}}}.v{{font:700 34px {FONT};letter-spacing:-.5px}}.h{{font:600 18px {FONT};fill:{t['text']}}}"
        f".m{{font:500 14px {MONO};fill:{t['muted']}}}.bar{{animation:grow 1.2s cubic-bezier(.2,.7,.2,1) both}}@keyframes grow{{from{{transform:scaleY(0)}}}}"
        f".seg{{animation:fill 1.4s cubic-bezier(.2,.7,.2,1) both}}@keyframes fill{{from{{transform:scaleX(0)}}}}"
        f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
    )
    out.append(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="20" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.5"/>')
    # stat tiles: 3 x 2 grid on the left
    for i, (label, value, colour) in enumerate(tiles):
        x, y = 40 + (i % 3) * 200, 64 + (i // 3) * 96
        out.append(f'<text class="v" x="{x}" y="{y}" fill="{colour}">{escape(value)}</text><text class="l" x="{x}" y="{y + 26}">{escape(label)}</text>')
    # weekly contributions skyline
    bx, by, bw, bh = 650, 34, 510, 120
    peak = max(s["weekly"]) or 1
    step = bw / max(len(s["weekly"]), 1)
    out.append(f'<text class="h" x="{bx}" y="{by + 4}">Contributions per week, last 12 months</text>')
    for i, v in enumerate(s["weekly"]):
        h = max(2, v / peak * (bh - 26))
        x = bx + i * step
        col = t["accent"] if v else t["track"]
        out.append(
            f'<rect class="bar" x="{x:.1f}" y="{by + bh - h:.1f}" width="{step * 0.7:.1f}" height="{h:.1f}" rx="2" fill="{col}" '
            f'style="transform-origin:{x:.1f}px {by + bh}px;animation-delay:{i * 0.012:.2f}s"/>'
        )
    # languages bar
    ly = 238
    out.append(f'<text class="h" x="40" y="{ly}">Languages across my public repositories</text>')
    x = 40.0
    total_w = W - 80
    for i, (name, colour, share) in enumerate(s["langs"]):
        w = total_w * share / sum(sh for _, _, sh in s["langs"])
        out.append(f'<rect class="seg" x="{x:.1f}" y="{ly + 16}" width="{max(w - 3, 2):.1f}" height="14" rx="4" fill="{colour}" style="transform-origin:{x:.1f}px 0;animation-delay:{0.2 + i * 0.1:.1f}s"/>')
        x += w
    x = 40.0
    for name, colour, share in s["langs"]:
        label = f"{name} {share * 100 / sum(sh for _, _, sh in s['langs']):.0f}%"
        out.append(f'<circle cx="{x + 6}" cy="{ly + 56}" r="6" fill="{colour}"/><text class="l" x="{x + 18}" y="{ly + 61}">{escape(label)}</text>')
        x += 34 + len(label) * 9.2
    out.append(f'<text class="m" x="{W - 40}" y="{H - 18}" text-anchor="end">updated {s["updated"]} by a GitHub Action</text>')
    out.append("</svg>")
    return "".join(out)


TIERS = [("Bronze", "#d08b4f"), ("Silver", "#b9c3d6"), ("Gold", "#ffc93c")]
TROPHIES = [  # (title, stat key, thresholds for bronze/silver/gold, unit)
    ("Contributor", "contributions", (100, 500, 1500), "contributions"),
    ("Committer", "commits", (50, 250, 1000), "commits"),
    ("Builder", "repos", (3, 8, 20), "repos"),
    ("Consistency", "longest", (7, 30, 100), "day streak"),
    ("Polyglot", "lang_count", (3, 5, 8), "languages"),
    ("Collaborator", "prs", (5, 25, 100), "pull requests"),
    ("Stargazer", "stars", (5, 25, 100), "stars"),
]


def trophies(s: dict, t: dict) -> str:
    W, H, n = 1200, 196, len(TROPHIES)
    gap = 14
    tw = (W - gap * (n - 1)) / n
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Achievement trophies">']
    out.append(
        f"<style>.t{{font:600 16px {FONT};fill:{t['text']}}}.s{{font:500 13px {FONT};fill:{t['muted']}}}.r{{font:700 12px {MONO};letter-spacing:1px}}"
        f".cup{{animation:pop .7s cubic-bezier(.2,.8,.2,1.3) both}}@keyframes pop{{from{{transform:scale(.6);opacity:0}}}}"
        f".shine{{animation:shine 5s ease-in-out infinite}}@keyframes shine{{0%,70%{{transform:translateX(-160px)}}100%{{transform:translateX(220px)}}}}"
        f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
    )
    for i, (title, key, limits, unit) in enumerate(TROPHIES):
        value = s[key]
        tier = sum(value >= x for x in limits)
        x = i * (tw + gap)
        name, colour = TIERS[tier - 1] if tier else ("Locked", t["muted"])
        nxt = next((x_ for x_ in limits if value < x_), None)
        short = {"contributions": "", "commits": "", "repos": " repos", "day streak": " days", "languages": "", "pull requests": " PRs", "stars": " stars"}[unit]
        sub = f"{value:,}{short}" if tier == 3 or nxt is None else f"{value:,} / {nxt:,}{short}"
        cx = x + tw / 2
        out.append(f'<clipPath id="c{i}"><rect x="{x:.1f}" y="1" width="{tw:.1f}" height="{H - 2}" rx="16"/></clipPath>')
        out.append(f'<rect x="{x + .75:.1f}" y=".75" width="{tw - 1.5:.1f}" height="{H - 1.5}" rx="16" fill="{t["bg"]}" stroke="{colour if tier else t["line"]}" stroke-opacity="{.65 if tier else 1}" stroke-width="1.5"/>')
        # cup
        op = 1 if tier else 0.35
        out.append(
            f'<g class="cup" opacity="{op}" style="transform-origin:{cx:.1f}px 62px;animation-delay:{i * .08:.2f}s" fill="{colour}">'
            f'<path d="M{cx - 22:.1f} 30h44v16a22 22 0 0 1-44 0z"/>'
            f'<path d="M{cx - 22:.1f} 34h-8a8 8 0 0 0 8 14M{cx + 22:.1f} 34h8a8 8 0 0 1-8 14" fill="none" stroke="{colour}" stroke-width="4"/>'
            f'<rect x="{cx - 4:.1f}" y="67" width="8" height="12"/><rect x="{cx - 16:.1f}" y="79" width="32" height="7" rx="2"/></g>'
        )
        if tier:
            out.append(f'<g clip-path="url(#c{i})"><rect class="shine" x="{x:.1f}" y="0" width="40" height="{H}" fill="#fff" opacity=".06" transform="skewX(-20)"/></g>')
        out.append(f'<text class="r" x="{cx:.1f}" y="112" text-anchor="middle" fill="{colour if tier else t["muted"]}">{name.upper()}</text>')
        out.append(f'<text class="t" x="{cx:.1f}" y="140" text-anchor="middle">{title}</text>')
        out.append(f'<text class="s" x="{cx:.1f}" y="164" text-anchor="middle">{escape(sub)}</text>')
    out.append("</svg>")
    return "".join(out)


def main() -> None:
    s = summarise(fetch())
    for name, theme in THEMES.items():
        with open(os.path.join(OUT, f"stats-{name}.svg"), "w") as f:
            f.write(svg(s, theme))
        with open(os.path.join(OUT, f"trophies-{name}.svg"), "w") as f:
            f.write(trophies(s, theme))
    print(json.dumps({k: v for k, v in s.items() if k != "weekly"}, indent=1))


if __name__ == "__main__":
    main()
