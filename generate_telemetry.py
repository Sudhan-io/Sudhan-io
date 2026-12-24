import os
import time
from datetime import datetime, timezone
from html import escape
import requests

GITHUB_USER = os.environ.get("USER_NAME", "Sudhan-io")
GITHUB_TOKEN = os.environ.get("ACCESS_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
LEETCODE_USER = os.environ.get("LEETCODE_USER", "sudhan-io")

QUOTES = [
    "Control is an illusion. — Mr. Robot",
    "The obstacle is the way. — Marcus Aurelius",
    "We are what we repeatedly do. Excellence is not an act, but a habit.",
    "A bug is never just a mistake. It represents something bigger. — Elliot Alderson",
    "Simplicity is prerequisite for reliability. — Edsger W. Dijkstra",
    "First, solve the problem. Then, write the code.",
    "He who has a why to live can bear almost any how. — Friedrich Nietzsche",
    "Talk is cheap. Show me the code. — Linus Torvalds",
    "Hello, friend. That's lame. Maybe I should give you a name. — Elliot Alderson",
    "Waste no more time arguing what a good man should be. Be one. — Marcus Aurelius",
]


def truncate(text, max_len):
    text = (text or "").replace("\n", " ").strip()
    return text if len(text) <= max_len else text[: max_len - 1].rstrip() + "…"


def fetch_github_telemetry():
    """Fetch byte-weighted languages & latest 3 non-bot commits via GraphQL."""
    if not GITHUB_TOKEN:
        return [], []

    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(ownerAffiliations: OWNER, isFork: false, first: 100, orderBy: {field: PUSHED_AT, direction: DESC}) {
          nodes {
            name
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
            defaultBranchRef {
              target {
                ... on Commit {
                  history(first: 6) {
                    nodes {
                      messageHeadline
                      committedDate
                      author {
                        name
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    }
    """
    try:
        resp = requests.post(
            "https://api.github.com/graphql",
            json={"query": query, "variables": {"login": GITHUB_USER}},
            headers={"Authorization": f"bearer {GITHUB_TOKEN}"},
            timeout=15,
        )
        resp.raise_for_status()
        nodes = (
            resp.json()
            .get("data", {})
            .get("user", {})
            .get("repositories", {})
            .get("nodes", [])
        )
    except Exception as exc:
        print(f"GitHub telemetry fetch warning: {exc}")
        return [], []

    lang_bytes = {}
    commits = []

    for repo in nodes or []:
        if not repo:
            continue
        repo_name = repo.get("name", "")

        # Aggregate language bytes
        edges = (repo.get("languages") or {}).get("edges") or []
        for edge in edges:
            if not edge or not edge.get("node"):
                continue
            lname = edge["node"]["name"]
            lang_bytes[lname] = lang_bytes.get(lname, 0) + (edge.get("size") or 0)

        # Collect commits (skip automated profile bot commits)
        ref = repo.get("defaultBranchRef") or {}
        history = ((ref.get("target") or {}).get("history") or {}).get("nodes") or []
        for c in history:
            if not c:
                continue
            author_name = ((c.get("author") or {}).get("name") or "").lower()
            msg = (c.get("messageHeadline") or "").strip()
            if "bot" in author_name or "github-actions" in author_name:
                continue
            if repo_name.lower() == GITHUB_USER.lower() and msg.lower().startswith(
                ("update readme", "auto:", "chore: update")
            ):
                continue
            commits.append(
                {
                    "date": c.get("committedDate", ""),
                    "repo": repo_name,
                    "msg": msg,
                }
            )

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:4]
    langs_out = [(name, (sz / total_bytes) * 100.0) for name, sz in top_langs]

    commits.sort(key=lambda x: x["date"], reverse=True)
    recent_commits = commits[:3]

    return langs_out, recent_commits


def fetch_leetcode_stats():
    """Fetch live Easy/Medium/Hard solved stats from LeetCode GraphQL."""
    query = """
    query getUserProfile($username: String!) {
      allQuestionsCount {
        difficulty
        count
      }
      matchedUser(username: $username) {
        profile {
          ranking
        }
        submitStatsGlobal {
          acSubmissionNum {
            difficulty
            count
          }
        }
      }
    }
    """
    try:
        resp = requests.post(
            "https://leetcode.com/graphql",
            json={"query": query, "variables": {"username": LEETCODE_USER}},
            headers={
                "Content-Type": "application/json",
                "Referer": "https://leetcode.com",
                "User-Agent": "Mozilla/5.0",
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json().get("data", {})
        matched = data.get("matchedUser")
        if not matched:
            return None

        totals = {
            item["difficulty"]: item["count"]
            for item in (data.get("allQuestionsCount") or [])
        }
        solved = {
            item["difficulty"]: item["count"]
            for item in (matched.get("submitStatsGlobal", {}).get("acSubmissionNum") or [])
        }
        ranking = (matched.get("profile") or {}).get("ranking", 0)

        return {
            "easy": (solved.get("Easy", 0), totals.get("Easy", 1)),
            "medium": (solved.get("Medium", 0), totals.get("Medium", 1)),
            "hard": (solved.get("Hard", 0), totals.get("Hard", 1)),
            "total": (solved.get("All", 0), totals.get("All", 1)),
            "ranking": ranking,
        }
    except Exception as exc:
        print(f"LeetCode fetch warning: {exc}")
        return None


def render_segmented_bar(x, y, pct, fill_color, empty_color, cells=16):
    """Render a crisp 16-cell CRT phosphor progress bar (189px wide)."""
    filled = max(0, min(cells, round((pct / 100.0) * cells)))
    if pct > 0 and filled == 0:
        filled = 1
    rects = []
    for i in range(cells):
        cx = x + i * 12
        color = fill_color if i < filled else empty_color
        rects.append(
            f'<rect x="{cx}" y="{y}" width="9" height="10" rx="1.5" fill="{color}"/>'
        )
    return "".join(rects)


def build_telemetry_svg(filepath, langs, commits, lc, is_dark=True):
    w, h = 985, 304
    if is_dark:
        bg = "#050a07"
        border = "#163824"
        divider = "#102b1b"
        green = "#33ff66"
        amber = "#ffb000"
        red = "#ff2a2a"
        dim = "#4f7a5f"
        text = "#c9d1d9"
        bar_empty = "#0e2417"
        scan_opacity = "0.22"
    else:
        bg = "#f3f6f4"
        border = "#d0d7de"
        divider = "#dde3e8"
        green = "#1a7f37"
        amber = "#bf8700"
        red = "#cf222e"
        dim = "#57606a"
        text = "#1f2328"
        bar_empty = "#dce5df"
        scan_opacity = "0.03"

    # Left pane: Language Bars
    lang_svg = []
    if langs:
        for i, (name, pct) in enumerate(langs):
            y = 92 + i * 24
            lang_svg.append(
                f'<text x="24" y="{y}" font-family="\'Lucida Console\', \'Courier New\', monospace" '
                f'font-size="12px" fill="{text}">{escape(truncate(name, 14))}</text>'
            )
            lang_svg.append(render_segmented_bar(168, y - 9, pct, green, bar_empty))
            lang_svg.append(
                f'<text x="468" y="{y}" font-family="\'Lucida Console\', \'Courier New\', monospace" '
                f'font-size="11.5px" fill="{green}" text-anchor="end">{pct:5.1f}%</text>'
            )
    else:
        lang_svg.append(
            f'<text x="24" y="116" font-family="\'Lucida Console\', \'Courier New\', monospace" '
            f'font-size="12px" fill="{dim}">[awaiting github api sync...]</text>'
        )

    # Right pane: LeetCode DSA Bars
    lc_svg = []
    if lc:
        lc_rows = [
            ("EASY", lc["easy"][0], lc["easy"][1], green),
            ("MEDIUM", lc["medium"][0], lc["medium"][1], amber),
            ("HARD", lc["hard"][0], lc["hard"][1], red),
        ]
        for i, (label, solved_n, total_n, color) in enumerate(lc_rows):
            y = 92 + i * 24
            pct = (solved_n / total_n * 100.0) if total_n else 0.0
            lc_svg.append(
                f'<text x="516" y="{y}" font-family="\'Lucida Console\', \'Courier New\', monospace" '
                f'font-size="12px" font-weight="bold" fill="{color}">{label}</text>'
            )
            lc_svg.append(render_segmented_bar(598, y - 9, pct, color, bar_empty))
            lc_svg.append(
                f'<text x="961" y="{y}" font-family="\'Lucida Console\', \'Courier New\', monospace" '
                f'font-size="11.5px" fill="{text}" text-anchor="end">{solved_n} / {total_n}</text>'
            )
        tot_s, tot_a = lc["total"]
        rank_str = f"#{lc['ranking']:,}" if lc["ranking"] else "N/A"
        lc_svg.append(
            f'<text x="516" y="164" font-family="\'Lucida Console\', \'Courier New\', monospace" '
            f'font-size="11px" fill="{dim}">total solved: <tspan fill="{green}" font-weight="bold">{tot_s}</tspan> / {tot_a}</text>'
            f'<text x="961" y="164" font-family="\'Lucida Console\', \'Courier New\', monospace" '
            f'font-size="11px" fill="{dim}" text-anchor="end">global rank: <tspan fill="{text}">{rank_str}</tspan></text>'
        )
    else:
        lc_svg.append(
            f'<text x="516" y="116" font-family="\'Lucida Console\', \'Courier New\', monospace" '
            f'font-size="12px" fill="{dim}">[leetcode feed offline // retrying next sync]</text>'
        )

    # Bottom pane: Recent Commits (tail -n 3)
    commits_svg = []
    if commits:
        for i, c in enumerate(commits):
            y = 234 + i * 24
            short_date = c["date"][5:10] if len(c["date"]) >= 10 else "--"
            repo_disp = truncate(c["repo"], 22)
            msg_disp = truncate(c["msg"], 74)
            commits_svg.append(
                f'<text x="24" y="{y}" font-family="\'Lucida Console\', \'Courier New\', monospace" font-size="12px">'
                f'<tspan fill="{dim}">[{escape(short_date)}]</tspan>'
                f'<tspan x="92" fill="{green}" font-weight="bold">{escape(repo_disp)}</tspan>'
                f'<tspan x="272" fill="{red}">::</tspan>'
                f'<tspan x="296" fill="{text}">{escape(msg_disp)}</tspan>'
                f'</text>'
            )
    else:
        commits_svg.append(
            f'<text x="24" y="246" font-family="\'Lucida Console\', \'Courier New\', monospace" '
            f'font-size="12px" fill="{dim}">[no recent commits found]</text>'
        )

    svg = f'''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <pattern id="crt-scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="{scan_opacity}"/>
    </pattern>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14"
        fill="{bg}" stroke="{border}" stroke-width="1.5"/>

  <text x="24" y="29" font-family="'Lucida Console', 'Courier New', monospace" font-size="12px" fill="{green}" opacity="0.9">
    root@fsociety:~/telemetry# ./sysmon --live
  </text>
  <text x="{w - 24}" y="29" font-family="'Lucida Console', 'Courier New', monospace" font-size="11px"
        fill="{red}" font-weight="bold" text-anchor="end">
    ● SYNCED
  </text>

  <line x1="18" y1="42" x2="{w - 18}" y2="42" stroke="{divider}" stroke-width="1"/>

  <text x="24" y="65" font-family="'Lucida Console', 'Courier New', monospace" font-size="11px" fill="{dim}">
    // LANGUAGE DISTRIBUTION
  </text>
  {"".join(lang_svg)}

  <line x1="492" y1="54" x2="492" y2="174" stroke="{divider}" stroke-width="1" stroke-dasharray="3,4"/>

  <text x="516" y="65" font-family="'Lucida Console', 'Courier New', monospace" font-size="11px" fill="{dim}">
    // LEETCODE DSA ({escape(LEETCODE_USER)})
  </text>
  {"".join(lc_svg)}

  <line x1="18" y1="186" x2="{w - 18}" y2="186" stroke="{divider}" stroke-width="1"/>

  <text x="24" y="209" font-family="'Lucida Console', 'Courier New', monospace" font-size="11px" fill="{dim}">
    root@fsociety:~# tail -n 3 ~/.git_log
  </text>
  {"".join(commits_svg)}

  <rect x="0" y="0" width="{w}" height="{h}" rx="14" fill="url(#crt-scanlines)" pointer-events="none"/>
</svg>
'''
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated {filepath} (dark={is_dark})")


def build_motd_svg(filepath, quote, is_dark=True):
    w, h = 985, 46
    if is_dark:
        bg = "#050a07"
        border = "#163824"
        green = "#33ff66"
        red = "#ff2a2a"
        dim = "#4f7a5f"
        text = "#9fd8b0"
        scan_opacity = "0.22"
    else:
        bg = "#f3f6f4"
        border = "#d0d7de"
        green = "#1a7f37"
        red = "#cf222e"
        dim = "#57606a"
        text = "#1f2328"
        scan_opacity = "0.03"

    svg = f'''<?xml version="1.0" encoding="utf-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <pattern id="crt-scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="{scan_opacity}"/>
    </pattern>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12"
        fill="{bg}" stroke="{border}" stroke-width="1.5"/>

  <text x="24" y="27" font-family="'Lucida Console', 'Courier New', monospace" font-size="11.5px">
    <tspan fill="{red}" font-weight="bold">[motd]</tspan>
    <tspan dx="10" fill="{text}">{escape(truncate(quote, 96))}</tspan>
  </text>
  <text x="{w - 24}" y="27" font-family="'Lucida Console', 'Courier New', monospace" font-size="10.5px"
        fill="{dim}" text-anchor="end">
    ROTATES / 12H
  </text>

  <rect x="0" y="0" width="{w}" height="{h}" rx="12" fill="url(#crt-scanlines)" pointer-events="none"/>
</svg>
'''
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated {filepath} (dark={is_dark})")


if __name__ == "__main__":
    langs, commits = fetch_github_telemetry()
    lc = fetch_leetcode_stats()

    slot = int(time.time() // 43200) % len(QUOTES)
    quote = QUOTES[slot]

    build_telemetry_svg("dist/telemetry-dark.svg", langs, commits, lc, is_dark=True)
    build_telemetry_svg("dist/telemetry-light.svg", langs, commits, lc, is_dark=False)
    build_motd_svg("dist/motd-dark.svg", quote, is_dark=True)
    build_motd_svg("dist/motd-light.svg", quote, is_dark=False)
