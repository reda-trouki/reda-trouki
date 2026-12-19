#!/usr/bin/env python3
"""Builds assets/activity.svg (blueprint-style contribution sheet) from live GitHub data.

  python3 scripts/build_activity.py            # uses GITHUB_TOKEN + USERNAME; placeholder if no token
  python3 scripts/build_activity.py --demo     # synthetic data, handy for previewing the design
"""
import json
import os
import random
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_assets import (AMBER, BG1, BG2, CYAN, DIM, GREEN, LINE, NODE, W, mix, sheet, svg)  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets" / "activity.svg"
LANG_COLORS = [CYAN, "#8CF0B4", "#B9A7FF", "#FF8A7A", AMBER, "#EAF4FF"]

QUERY = """
query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){
    contributionsCollection(from:$from,to:$to){
      totalCommitContributions totalIssueContributions totalPullRequestContributions
      totalPullRequestReviewContributions totalRepositoryContributions
      contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount weekday } } }
    }
    repositories(ownerAffiliations:OWNER,isFork:false,first:100,orderBy:{field:PUSHED_AT,direction:DESC}){
      nodes{ languages(first:6,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } } }
    }
  }
}"""


# ------------------------------------------------------------------ data
def fetch(login, token):
    now = datetime.now(timezone.utc).replace(microsecond=0)
    body = json.dumps({"query": QUERY, "variables": {
        "login": login, "from": (now - timedelta(days=365)).isoformat().replace("+00:00", "Z"),
        "to": now.isoformat().replace("+00:00", "Z")}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-activity"})
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload or not payload.get("data", {}).get("user"):
        raise SystemExit(f"GraphQL error: {payload.get('errors', payload)}")
    u = payload["data"]["user"]
    cc = u["contributionsCollection"]
    weeks = [[(d["date"], d["contributionCount"], d["weekday"]) for d in w["contributionDays"]]
             for w in cc["contributionCalendar"]["weeks"]]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return {"weeks": weeks, "total": cc["contributionCalendar"]["totalContributions"],
            "commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"],
            "issues": cc["totalIssueContributions"], "reviews": cc["totalPullRequestReviewContributions"],
            "repos": cc["totalRepositoryContributions"], "langs": langs}


def demo():
    rnd = random.Random(7)
    start = date.today() - timedelta(days=364)
    start -= timedelta(days=(start.weekday() + 1) % 7)  # back to Sunday
    weeks, d, total = [], start, 0
    while d <= date.today():
        wk = []
        for _ in range(7):
            if d <= date.today():
                n = 0 if rnd.random() < .42 else int(rnd.expovariate(1 / 3.2))
                wk.append((d.isoformat(), n, (d.weekday() + 1) % 7))
                total += n
            d += timedelta(days=1)
        weeks.append(wk)
    return {"weeks": weeks, "total": total, "commits": int(total * .8), "prs": 41, "issues": 12, "reviews": 9,
            "repos": 6, "langs": {"TypeScript": 520, "JavaScript": 260, "Python": 140, "Java": 90, "PHP": 60, "CSS": 40}}


def streaks(days):
    cur = best = run = 0
    for _, n in days:
        run = run + 1 if n > 0 else 0
        best = max(best, run)
    seq = [n for _, n in days]
    i = len(seq) - 1
    if i >= 0 and seq[i] == 0:
        i -= 1  # today may still be empty
    while i >= 0 and seq[i] > 0:
        cur += 1
        i -= 1
    return cur, best


# ------------------------------------------------------------------ render
def fmt(n):
    return f"{n:,}" if isinstance(n, int) else n


def render(data):
    placeholder = data is None
    H = 612
    defs, b = sheet(W, H, "SHEET 04  /  ACTIVITY")
    defs += f'<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="{AMBER}" stop-opacity="0"/><stop offset=".5" stop-color="{AMBER}" stop-opacity=".35"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient>'
    o = [b, f'<text x="30" y="76" font-size="30" font-weight="800" letter-spacing="2" font-family="\'Helvetica Neue\',Helvetica,Arial,sans-serif" fill="#EAF4FF">COMMIT HISTORY</text>']

    weeks = data["weeks"] if data else [[((date.today() - timedelta(days=(52 - w) * 7 + 6 - d)).isoformat(), 0, d) for d in range(7)] for w in range(53)]
    days = [(dt, n) for wk in weeks for dt, n, _ in wk]
    rng = f"{days[0][0]}  →  {days[-1][0]}"
    o.append(f'<text x="870" y="74" font-size="12" letter-spacing="2" text-anchor="end" class="m d">{rng}</text>')
    mx = max([n for _, n in days] + [1])

    # ---- skyline
    x0, base, cw, bw, sx, sy, rdx, rdy, maxh = 40, 326, 15.0, 11.0, 4.5, 3.5, 3.4, 8.0, 92
    cells = []
    for w, wk in enumerate(weeks):
        for dt, n, wd in wk:
            cells.append((wd, w, dt, n))
    cells.sort(key=lambda c: (-c[0], c[1]))
    g = []
    for wd, w, dt, n in cells:
        x = x0 + w * cw + wd * rdx
        yb = base - wd * rdy
        h = 2.0 if n == 0 else 5 + (maxh - 5) * (n / mx) ** 0.75
        if n == 0:
            col = "#2C5B96"
        else:
            lvl = n / mx
            col = AMBER if n == mx else mix(CYAN, .55 if lvl < .25 else .32 if lvl < .5 else .14 if lvl < .75 else 0)
        yt = yb - h
        front = f'<rect x="{x:.1f}" y="{yt:.1f}" width="{bw}" height="{h:.1f}" fill="{mix(col, .32)}"/>'
        right = f'<polygon points="{x + bw:.1f},{yt:.1f} {x + bw + sx:.1f},{yt - sy:.1f} {x + bw + sx:.1f},{yb - sy:.1f} {x + bw:.1f},{yb:.1f}" fill="{mix(col, .55)}"/>'
        top = f'<polygon points="{x:.1f},{yt:.1f} {x + bw:.1f},{yt:.1f} {x + bw + sx:.1f},{yt - sy:.1f} {x + sx:.1f},{yt - sy:.1f}" fill="{col}"/>'
        g.append(f'<g opacity="{0.55 if n == 0 else 1}">{front}{right}{top}</g>')
    o.append("".join(g))
    # scanning band
    o.append(f'<rect y="120" width="70" height="{base - 100}" fill="url(#scan)" opacity="0">'
             f'<animate attributeName="x" from="36" to="850" dur="8s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0;.9;.9;0" keyTimes="0;.1;.9;1" dur="8s" repeatCount="indefinite"/></rect>')
    # baseline + month ticks
    o.append(f'<path d="M36 {base + 12}H864" stroke="{LINE}" stroke-opacity=".5"/>')
    marks, last_m = [], None
    for w, wk in enumerate(weeks):
        m = datetime.fromisoformat(wk[0][0]).strftime("%b")
        if m != last_m:
            marks.append((w, m))
            last_m = m
    if len(marks) > 1 and marks[1][0] - marks[0][0] < 4:
        marks = marks[1:]
    for w, m in marks:
        if w < len(weeks) - 2:
            x = x0 + w * cw
            o.append(f'<path d="M{x:.0f} {base + 12}v6" stroke="{LINE}" stroke-opacity=".7"/>'
                     f'<text x="{x + 3:.0f}" y="{base + 32}" font-size="11" letter-spacing="1.5" class="m d">{m.upper()}</text>')

    # ---- stat tiles
    cur, best = streaks(days) if data else ("-", "-")
    tiles = [("CONTRIBUTIONS", data["total"] if data else "-"), ("COMMITS", data["commits"] if data else "-"),
             ("PULL REQUESTS", data["prs"] if data else "-"), ("ISSUES", data["issues"] if data else "-"),
             ("REVIEWS", data["reviews"] if data else "-"), ("STREAK · DAYS", cur)]
    tw, gap, ty = 128, 12, 378
    for i, (k, v) in enumerate(tiles):
        x = 36 + i * (tw + gap)
        hot = i == 5
        o.append(f'<rect x="{x}" y="{ty}" width="{tw}" height="66" rx="8" fill="{NODE}" stroke="{AMBER if hot else LINE}" stroke-opacity="{1 if hot else .6}" stroke-width="1.6"/>'
                 f'<text x="{x + 12}" y="{ty + 22}" font-size="9.5" letter-spacing="2" class="m d">{k}</text>'
                 f'<text x="{x + 12}" y="{ty + 52}" font-size="28" font-weight="800" font-family="\'Helvetica Neue\',Helvetica,Arial,sans-serif" fill="{AMBER if hot else "#EAF4FF"}">{fmt(v)}</text>')
    busiest = max(days, key=lambda d: d[1]) if data else None
    info = (f"LONGEST STREAK  {best} DAYS   ·   BUSIEST DAY  {busiest[0]}  ({busiest[1]} CONTRIBUTIONS)" if data
            else "DATA LOADS AFTER THE FIRST WORKFLOW RUN  ·  ACTIONS → UPDATE ACTIVITY → RUN WORKFLOW")
    o.append(f'<text x="36" y="470" font-size="11.5" letter-spacing="1.8" class="m {"d" if data else "a"}">{info}</text>')

    # ---- languages
    o.append(f'<path d="M36 488H864" stroke="{LINE}" stroke-opacity=".3"/>'
             f'<text x="36" y="516" font-size="13" font-weight="700" letter-spacing="4" class="m c">LANGUAGES</text>')
    langs = sorted((data or {}).get("langs", {}).items(), key=lambda kv: -kv[1])[:6]
    tot = sum(v for _, v in langs) or 1
    bx, by, bwid = 36, 530, 828
    o.append(f'<rect x="{bx}" y="{by}" width="{bwid}" height="18" rx="4" fill="{NODE}" stroke="{LINE}" stroke-opacity=".5"/>')
    x = bx
    for i, (name, v) in enumerate(langs):
        wseg = bwid * v / tot
        o.append(f'<rect x="{x + 1:.1f}" y="{by + 1}" width="{max(wseg - 2, 1):.1f}" height="16" rx="3" fill="{LANG_COLORS[i]}"/>')
        lx, ly = 36 + (i % 3) * 280, 576 + (i // 3) * 22
        o.append(f'<rect x="{lx}" y="{ly - 10}" width="11" height="11" rx="2" fill="{LANG_COLORS[i]}"/>'
                 f'<text x="{lx + 18}" y="{ly}" font-size="13.5" class="m w">{escape(name)}</text>'
                 f'<text x="{lx + 18 + 8.2 * len(name) + 10:.0f}" y="{ly}" font-size="13.5" class="m d">{100 * v / tot:.0f}%</text>')
        x += wseg
    if not langs:
        o.append(f'<text x="36" y="578" font-size="13" class="m d">-</text>')
    return svg(W, H, "".join(o), defs, "GitHub activity over the last year: contribution skyline, totals, streak and language breakdown")


if __name__ == "__main__":
    token, login = os.environ.get("GITHUB_TOKEN"), os.environ.get("USERNAME", "reda-trouki")
    if "--demo" in sys.argv:
        data = demo()
        target = Path(sys.argv[sys.argv.index("--demo") + 1]) if len(sys.argv) > sys.argv.index("--demo") + 1 else OUT
    elif token:
        data, target = fetch(login, token), OUT
    else:
        data, target = None, OUT
        print("No GITHUB_TOKEN: writing placeholder")
    target.write_text(render(data), encoding="utf-8")
    print("wrote", target)
