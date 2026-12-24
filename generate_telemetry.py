import os
import time
from datetime import datetime, timezone
from html import escape
import requests

GITHUB_USER = os.environ.get("USER_NAME", "Sudhan-io")
GITHUB_TOKEN = os.environ.get("ACCESS_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
LEETCODE_USER = os.environ.get("LEETCODE_USER", "sudhan-io")

QUOTES = [
    # Core / Original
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

    # Mr. Robot & Hacker Ethos
    "People always make the best exploits. — Elliot Alderson",
    "The world is dangerous not because of evil, but because of onlookers.",
    "Give a man a gun and he can rob a bank. Give him a bank, he robs the world.",
    "Is any of it real? Look at it. A world built on fantasy. — Elliot Alderson",
    "Power belongs to the people that take it. — Mr. Robot",
    "I'm only supposed to be your prophet. You're supposed to be my god. — Mr. Robot",
    "Exciting time in the world right now. Exciting time. — Mr. Robot",
    "A daemon is a process that runs in the background without our control.",
    "Even if you're only a zero, you still hold a place in the system.",
    "Privacy is not an option, and it shouldn't be the price of getting online.",
    "Arguing you don't care about privacy is like saying you have nothing to say.",
    "Security is a process, not a product. — Bruce Schneier",
    "Given enough eyeballs, all bugs are shallow. — Eric S. Raymond",
    "There is no patch for human stupidity. — Kevin Mitnick",
    "Never trust, always verify.",

    # Computer Science & Engineering
    "Make it work, make it right, make it fast. — Kent Beck",
    "Premature optimization is the root of all evil. — Donald Knuth",
    "Programs must be written for people to read, and only incidentally for machines.",
    "Any fool can write code a computer understands. Good devs write for humans.",
    "Debugging is twice as hard as writing the code in the first place. — B. Kernighan",
    "Perfection is achieved not when nothing is left to add, but to take away.",
    "Deleting code is the best kind of refactoring.",
    "The best optimization is going from nonworking state to working state.",
    "Weeks of coding can save you hours of planning.",
    "Before software can be reusable it first has to be usable. — Ralph Johnson",
    "Controlling complexity is the essence of computer programming. — B. Kernighan",
    "Code never lies; comments sometimes do. — Ron Jeffries",
    "The computer was born to solve problems that did not exist before. — Bill Gates",
    "Measuring progress by lines of code is like measuring aircraft by weight.",
    "It's not a bug; it's an undocumented feature.",
    "Good design adds value faster than it adds cost. — Thomas C. Gale",
    "Simple things should be simple, complex things should be possible. — Alan Kay",
    "The best way to predict the future is to invent it. — Alan Kay",
    "If you can't explain it simply, you don't understand it well enough.",
    "Bad programmers worry about code. Good programmers worry about data structures.",
    "Unix is simple. It just takes a genius to understand its simplicity. — D. Ritchie",
    "When in doubt, use brute force. — Ken Thompson",
    "A language that doesn't change how you think isn't worth knowing. — Alan Perlis",
    "What I cannot create, I do not understand. — Richard Feynman",
    "Any sufficiently advanced technology is indistinguishable from magic. — A. C. Clarke",

    # Stoicism & Philosophy
    "We suffer more often in imagination than in reality. — Seneca",
    "You have power over your mind—not outside events. Realize this, and find strength.",
    "Luck is what happens when preparation meets opportunity. — Seneca",
    "No man is free who is not master of himself. — Epictetus",
    "It is not what happens to you, but how you react to it that matters. — Epictetus",
    "Difficulties strengthen the mind, as labor does the body. — Seneca",
    "The soul becomes dyed with the color of its thoughts. — Marcus Aurelius",
    "If it is not right, do not do it; if it is not true, do not say it. — Marcus Aurelius",
    "Begin at once to live, and count each separate day as a separate life. — Seneca",
    "First say to yourself what you would be; then do what you must do. — Epictetus",
    "He who fears death will never do anything worthy of a living man. — Seneca",
    "Man is worried less by real problems than by imagined anxieties. — Epictetus",
    "Amor fati — love your fate, whatever it brings. — Friedrich Nietzsche",
    "Without music, life would be a mistake. — Friedrich Nietzsche",
    "Beware that, when fighting monsters, you yourself do not become a monster.",
    "Out of chaos comes order. — Friedrich Nietzsche",
    "The unexamined life is not worth living. — Socrates",
    "Knowing yourself is the beginning of all wisdom. — Aristotle",
    "Quality is not an act, it is a habit. — Aristotle",
    "Knowing others is intelligence; knowing yourself is true wisdom. — Lao Tzu",
    "A journey of a thousand miles begins with a single step. — Lao Tzu",
    "To be is to do. — Socrates",
    "Act only on maxims you would will to become universal law. — Immanuel Kant",
    "In the midst of winter, I found within me an invincible summer. — Albert Camus",
    "One must imagine Sisyphus happy. — Albert Camus",

    # Neuroscience, Psychology & Mind
    "Until you make the unconscious conscious, it will direct your life. — Carl Jung",
    "Neurons that fire together, wire together. — Donald Hebb",
    "Between stimulus and response there is a space. In it lies our power. — V. Frankl",
    "The mind is its own place, and in itself can make a heaven of hell. — John Milton",
    "Attention is the rarest and purest form of generosity. — Simone Weil",
    "What you pay attention to becomes your reality. — William James",
    "The brain is a prediction machine, constantly updating its model of the world.",
    "Memory is not a recording; it is a reconstruction.",
    "Thinking is the hardest work there is, which is why so few engage in it.",
    "Clarity of thought precedes clarity of execution.",
    "Your habits are the compound interest of self-improvement. — James Clear",
    "Discipline is choosing between what you want now and what you want most.",
    "Nothing in life is as important as you think while thinking about it. — Kahneman",
    "The first principle is that you must not fool yourself. — Richard Feynman",
    "Perception is reality—until the data proves it wrong.",

    # Builder Mindset, Focus & Grit
    "Ship early, iterate relentlessly.",
    "Done is better than perfect—ship it, then sharpen it.",
    "Stay hungry, stay foolish. — Steve Jobs",
    "Real artists ship. — Steve Jobs",
    "Amateurs wait for inspiration; the rest of us just get up and go to work.",
    "Action cures fear. Indecision feeds it.",
    "Consistency beats intensity over a long enough timeline.",
    "Build tools you wish existed.",
    "Quiet work in the dark produces loud results in the light.",
    "Small daily improvements eventually turn into massive advantages.",
    "You don't rise to the level of your goals; you fall to the level of your systems.",
    "Learn the rules like a pro, so you can break them like an artist. — Picasso",
    "Energy flows where focus goes.",
    "Fall seven times, stand up eight.",
    "Do the hard things first; everything else gets lighter.",
    "Every expert was once a beginner who refused to quit.",
    "Curiosity is the engine of achievement.",
    "Move fast, build things that last.",
    "Keep your head down, write clean code, let the commits speak.",
    "Still compiling. Never finished.",
    
        # Poetic / Metaphorical (Original + Custom)
    "Glimmering light, forever undying. — Sudhan",
    "Glimmering light, never undying. — Sudhan",
    "A glimmering ray of never-ending hope. — Sudhan",
    "Even a single ember outlives the longest night.",
    "Quiet roots crack the heaviest stone.",
    "A compass trembles only until it finds its north.",
    "Shadows prove the light is still burning somewhere.",
    "The quietest lantern guides the farthest ship.",
    "Still waters remember every storm they survived.",
    "Ash is only fire waiting for wind.",
    "A faint pulse in the static is still a heartbeat.",
    "Stars do not beg the dark for permission to shine.",
    "The horizon moves so we never stop walking.",
    "Cracks are where the buried gold first shows.",
    "Dawn arrives without announcing its footsteps.",
    "An anchor holds steady only when the tide turns violent.",
    "Silence carries the truths noise is too afraid to speak.",
    "Even fractured glass catches the sun.",
    "A lone spark rewrites the whole dark room.",
    "The deepest ocean hides no panic beneath its waves.",
    "Dust settles only on things that stopped moving.",
    "Every scar is a map of a war you walked out of.",
    "A flicker in the fog is enough to keep steering.",
    "Iron remembers the fire long after it cools.",
    "Night sharpens the eyes that refuse to close.",
    "The river carves the canyon by refusing to rush.",
    "A whisper of light undoes a century of dark.",
    "Storms strip the leaves so the trunk grows deeper.",
    "Not all who burn turn to smoke; some turn to glass.",
    "The moon borrows nothing from the dark around it.",
    "A quiet mind hears the signal beneath the static.",
    "Even the smallest flame casts a giant shadow.",
    "Winter never asks if the seed is ready.",
    "Gold does not fear the furnace that proves it.",
    "An echo outlives the voice that dared to shout.",
    "A lighthouse never chases ships; it simply stays lit.",
    "Time polishes the stone that refuses to crumble.",
    "Beneath the frost, the spring is already awake.",
    "The blade learns its edge only against the whetstone.",
    "Some fires burn quiet so they can burn forever.",
    "A thread of dawn unravels the heaviest sky.",
    "Gravity pulls hardest on the wings about to lift.",
    "Darkness is just a canvas waiting for one honest stroke.",
    "The mountain never argues with the wind.",
    "A stray beam through the keyhole wakes the whole house.",
    "Rust eats stillness, never motion.",
    "The tide retreats only to gather its next wave.",
    "No shadow can swallow the candle that birthed it.",
    "Quiet persistence bends what loud force cannot break.",
    "A drift of embers still remembers how to roar.",
    "The sky breaks open right where the clouds grew thickest.",
    "In the coldest void, a single signal still finds home.",
    "Light does not fight the dark; it simply arrives.",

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
