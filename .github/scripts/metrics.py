#!/usr/bin/env python3
"""draws assets/metrics-{light,dark}.svg: a one-card summary of the GitHub account in the SEED style.
public data only, read through the GraphQL API. stdlib only. run by .github/workflows/metrics.yml;
locally: GH_TOKEN=$(gh auth token) python .github/scripts/metrics.py"""
import datetime as dt
import json
import os
import sys
import urllib.request

from seed_svg import THEMES, HERE, box, esc, svg

USER = os.environ.get("GH_USER", "Seedlign")
DISPLAY = os.environ.get("GH_DISPLAY_NAME", "Ric Ian Barrios")
TOKEN = os.environ.get("GH_TOKEN", "")
ASSETS = HERE.parent.parent / "assets"
RAMP = " .:-=+*#%@"  # the site's ASCII ramp, one character per day


def gql(query, **variables):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query, "variables": variables}).encode(),
                                 headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


PROFILE = """query($login:String!){ user(login:$login){
  name login createdAt followers{totalCount} following{totalCount}
  pullRequests{totalCount} issues{totalCount}
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, first:100){ totalCount
    nodes{ isFork stargazerCount languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } } } }
  repositoriesContributedTo(first:100, includeUserRepositories:false, contributionTypes:[COMMIT,PULL_REQUEST]){ totalCount
    nodes{ languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } } } }
  contributionsCollection{ totalCommitContributions totalPullRequestContributions totalPullRequestReviewContributions
    totalIssueContributions restrictedContributionsCount totalRepositoriesWithContributedCommits }
}}"""

YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){
  contributionsCollection(from:$from,to:$to){ contributionCalendar{ totalContributions
    weeks{ contributionDays{ date contributionCount } } } } }}"""


def collect():
    u = gql(PROFILE, login=USER)["user"]
    joined = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    days, total = {}, 0
    for year in range(joined.year, now.year + 1):
        start = max(joined, dt.datetime(year, 1, 1, tzinfo=dt.timezone.utc))
        end = min(now, dt.datetime(year, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc))
        cal = gql(YEAR, login=USER, **{"from": start.isoformat(), "to": end.isoformat()})["user"]["contributionsCollection"]["contributionCalendar"]
        total += cal["totalContributions"]
        for w in cal["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
    ordered = sorted(days.items())
    longest = run = 0
    for _, n in ordered:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    for i, (date, n) in enumerate(reversed(ordered)):
        if n:
            current += 1
        elif i > 0:  # today without a contribution yet doesn't break the streak
            break
    langs = {}
    own = [r for r in u["repositories"]["nodes"] if not r["isFork"]]
    for r in own + u["repositoriesContributedTo"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    c = u["contributionsCollection"]
    return dict(
        name=DISPLAY or u["name"] or u["login"], login=u["login"], joined=joined, followers=u["followers"]["totalCount"],
        repos=len(own), stars=sum(r["stargazerCount"] for r in own),
        contributed=u["repositoriesContributedTo"]["totalCount"],
        prs=u["pullRequests"]["totalCount"], issues=u["issues"]["totalCount"],
        year_commits=c["totalCommitContributions"] + c["restrictedContributionsCount"],
        year_reviews=c["totalPullRequestReviewContributions"],
        total=total, current=current, longest=longest,
        last=[n for _, n in ordered][-53 * 7:], last_dates=[d for d, _ in ordered][-53 * 7:],
        langs=sorted(langs.items(), key=lambda kv: -kv[1]), updated=now,
    )


def draw(t, m):
    W, H = 860, 420
    X, Y, bw = 8, 12, 844
    s = [box(t, X, Y, bw, H - 2 * Y, f"~/github/{m['login'].lower()}", f"since {m['joined']:%b %Y}".upper(),
             f"updated {m['updated']:%d %b %Y}".upper(), "[ GITHUB.COM/SEEDLIGN ↗ ]")]
    L = X + 24
    # left: who and activity, in the site's  label ..... value  rows
    s.append(f'<text x="{L}" y="{Y+50}" class="nm" fill="{t["ink"]}">{esc(m["name"])}</text>')
    s.append(f'<text x="{L}" y="{Y+70}" class="sb" fill="{t["dim"]}">{m["followers"]} FOLLOWERS · {m["repos"]} REPOS · {m["stars"]} STARS</text>')
    rows = [("commits", f"{m['year_commits']:,}", "this year"), ("pull requests", f"{m['prs']:,}", "opened"),
            ("reviews", f"{m['year_reviews']:,}", "this year"), ("issues", f"{m['issues']:,}", "opened"),
            ("contributed", f"{m['contributed']}", "other repos")]
    for i, (k, v, note) in enumerate(rows):
        y = Y + 102 + i * 20
        s.append(f'<text x="{L}" y="{y}" class="lb" fill="{t["ter"]}">{k} {"." * (15 - len(k))}</text>')
        s.append(f'<text x="{L+150}" y="{y}" text-anchor="end" class="vl" fill="{t["ink"]}">{v}</text>')
        s.append(f'<text x="{L+160}" y="{y}" class="lb" fill="{t["ter"]}">{note}</text>')
    # right: the three numbers
    nums = [(f"{m['total']:,}", "CONTRIBUTIONS", "since joining"), (str(m["current"]), "CURRENT STREAK", "days"),
            (str(m["longest"]), "LONGEST STREAK", "days")]
    for i, (v, k, note) in enumerate(nums):
        cx = X + 480 + i * 124
        if i:
            s.append(f'<line x1="{cx-62}" y1="{Y+40}" x2="{cx-62}" y2="{Y+150}" stroke="{t["line"]}" stroke-dasharray="2 3"/>')
        s.append(f'<text x="{cx}" y="{Y+100}" text-anchor="middle" class="big" fill="{t["acc"] if i == 1 else t["ink"]}">{v}</text>')
        s.append(f'<text x="{cx}" y="{Y+124}" text-anchor="middle" class="lbb" fill="{t["dim"]}">{k}</text>')
        s.append(f'<text x="{cx}" y="{Y+140}" text-anchor="middle" class="lb" fill="{t["ter"]}">{note}</text>')
    # languages: one bar, shaded from accent to ink, with the top six named
    top = m["langs"][:6]
    whole = sum(v for _, v in m["langs"]) or 1
    shades = [t["acc"], t["ink"], t["dim"], t["ter"], t["frame"], t["line"]]
    by = Y + 236
    s.append(f'<text x="{L}" y="{by-14}" class="lb" fill="{t["ter"]}">languages ....</text>')
    bx, barw = L + 110, bw - 2 * 24 - 110
    x = bx
    for i, (name, v) in enumerate(top):
        wpx = barw * v / whole
        s.append(f'<rect x="{x:.1f}" y="{by-22}" width="{max(wpx-1, 1):.1f}" height="10" fill="{shades[i]}"/>')
        x += wpx
    s.append(f'<rect x="{x:.1f}" y="{by-22}" width="{max(bx+barw-x, 0):.1f}" height="10" fill="none" stroke="{t["line"]}"/>')
    lx = bx
    for i, (name, v) in enumerate(top):
        s.append(f'<rect x="{lx}" y="{by-2}" width="8" height="8" fill="{shades[i]}"/>')
        label = f"{name} {100*v/whole:.0f}%"
        s.append(f'<text x="{lx+13}" y="{by+6}" class="lb" fill="{t["dim"]}">{esc(label)}</text>')
        lx += len(label) * 5.5 + 34
    # the last year, one ASCII character per day, darker for busier days
    s.append(f'<text x="{L}" y="{Y+284}" class="lb" fill="{t["ter"]}">last year ....</text>')
    busy = sorted(n for n in m["last"] if n) or [1]
    rank = lambda n: sum(1 for b in busy if b <= n) / len(busy)  # where a day sits among the active ones
    gx, gy, step = bx, Y + 276, (bw - 2 * 24 - 110) / 53
    for i, n in enumerate(m["last"]):
        col, row = divmod(i, 7)
        p = rank(n) if n else 0
        ch = RAMP[0] if not n else RAMP[2 + min(len(RAMP) - 3, int(p * (len(RAMP) - 2)))]
        fill = t["acc"] if p >= 0.5 else (t["dim"] if n else t["line"])
        glyph = ch if ch != " " else "·"
        s.append(f'<text x="{gx + col*step:.1f}" y="{gy + row*13}" class="gd" fill="{fill}">{esc(glyph)}</text>')
    css = (".nm{font:800 30px 'Smooch Sans',sans-serif}.big{font:800 44px 'Smooch Sans',sans-serif}"
           ".sb{font:400 11px 'Ubuntu Mono',monospace;letter-spacing:.1em}.vl{font:700 13px 'Ubuntu Mono',monospace}"
           ".gd{font:700 13px 'Ubuntu Mono',monospace}")
    return svg(W, H, t, "".join(s), ["smooch", "mono", "mono7"], css,
               f"GitHub summary for {m['login']}: {m['total']} contributions, current streak {m['current']} days, longest {m['longest']} days")


def main():
    if not TOKEN:
        sys.exit("GH_TOKEN is not set")
    m = collect()
    for name, t in THEMES.items():
        (ASSETS / f"metrics-{name}.svg").write_text(draw(t, m), encoding="utf-8")
    print(f"total {m['total']}, streak {m['current']}/{m['longest']}, langs {[k for k, _ in m['langs'][:6]]}")


if __name__ == "__main__":
    main()
