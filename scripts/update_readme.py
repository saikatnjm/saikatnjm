"""Rewrite the auto-updated parts of README.md from the GitHub API.

Sections between <!-- NAME:START --> and <!-- NAME:END --> are replaced:
PROJECTS (curated list with live stars), WORKING (recently pushed repos),
ACTIVITY (latest releases and new repos). Standard library only.
"""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svg_cards import card, stats
from datetime import datetime, timezone

USER = "saikatnjm"
SKIP = {USER}
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = os.path.dirname(os.path.abspath(__file__))
README = os.path.join(HERE, "..", "README.md")


def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}",
                                 headers={"Accept": "application/vnd.github+json",
                                          "User-Agent": "profile-readme-updater"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ago(iso):
    d = (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    return "today" if d <= 0 else "yesterday" if d == 1 else f"{d} days ago"


def first_line(msg, n=70):
    line = msg.strip().splitlines()[0] if msg.strip() else ""
    return line if len(line) <= n else line[: n - 1] + "…"


def esc(text):
    return text.replace("|", "\\|")


ACCENTS = ["#22d3ee", "#a78bfa", "#34d399", "#f472b6", "#fbbf24"]
CARDS = os.path.join(HERE, "..", "assets", "cards")


def projects(repos):
    os.makedirs(CARDS, exist_ok=True)
    out = []
    for gi, g in enumerate(json.load(open(os.path.join(HERE, "projects.json"), encoding="utf-8"))):
        accent = ACCENTS[gi % len(ACCENTS)]
        cells = []
        for name, desc in g["repos"]:
            r = repos.get(name.lower())
            if not r:
                continue
            with open(os.path.join(CARDS, f"{name}.svg"), "w", encoding="utf-8") as f:
                f.write(card(name, desc, r.get("language"), r["stargazers_count"], accent))
            cells.append(f'<a href="{r["html_url"]}"><img src="assets/cards/{name}.svg" width="49%" alt="{name}: {desc}"></a>')
        out.append(f"#### {g['group']}\n\n<p>\n" + "\n".join(cells) + "\n</p>\n")
    return "\n".join(out).rstrip()


def stats_strip(repos, releases):
    own = [r for r in repos.values() if not r["fork"] and r["name"] not in SKIP]
    langs = {r["language"] for r in own if r.get("language")}
    svg = stats(len(own), sum(r["stargazers_count"] for r in own), len(langs), releases)
    with open(os.path.join(HERE, "..", "assets", "stats.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def working(repos):
    rows = ["| Project | Latest change | When |", "|---|---|---|"]
    candidates = sorted((r for r in repos.values() if not r["fork"] and r["name"] not in SKIP),
                        key=lambda r: r["pushed_at"], reverse=True)[:10]
    found = []
    for r in candidates:
        try:
            c = api(f"/repos/{USER}/{r['name']}/commits?per_page=1")[0]
            found.append((c["commit"]["committer"]["date"], r, first_line(c["commit"]["message"])))
        except Exception:
            continue
    for when, r, msg in sorted(found, key=lambda x: x[0], reverse=True)[:5]:
        rows.append(f"| [{r['name']}]({r['html_url']}) | {esc(msg)} | {ago(when)} |")
    return "\n".join(rows)


def activity(repos):
    events = []
    for r in repos.values():
        if r["fork"] or r["name"] in SKIP:
            continue
        events.append((r["created_at"], f"🆕 New project [{r['name']}]({r['html_url']})"))
        try:
            rel = api(f"/repos/{USER}/{r['name']}/releases?per_page=1")
        except Exception:
            rel = []
        if rel and rel[0].get("published_at"):
            events.append((rel[0]["published_at"],
                           f"🚀 Released [{r['name']} {rel[0]['tag_name']}]({rel[0]['html_url']})"))
    events.sort(reverse=True)
    releases = sum(1 for _, t in events if t.startswith("🚀"))
    return "\n".join(f"- {text} · {ago(when)}" for when, text in events[:5]), releases


def replace(text, name, body):
    pat = re.compile(rf"(<!-- {name}:START -->)(.*?)(<!-- {name}:END -->)", re.S)
    if not pat.search(text):
        sys.exit(f"marker {name} missing in README.md")
    return pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", text)


def main():
    repos = {r["name"].lower(): r for r in api(f"/users/{USER}/repos?per_page=100&type=owner")}
    text = open(README, encoding="utf-8").read()
    text = replace(text, "PROJECTS", projects(repos))
    text = replace(text, "WORKING", working(repos))
    act, releases = activity(repos)
    text = replace(text, "ACTIVITY", act)
    stats_strip(repos, releases)
    open(README, "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
