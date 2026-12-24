import os
from html import escape

PROJECTS = [
    {
        "perm": "drwxr-xr-x",
        "name": "Caelus",
        "stack": "Python / TS",
        "desc": "Local-first AI desktop companion & agentic workspace for Windows",
    },
    {
        "perm": "drwxr-xr-x",
        "name": "GItAuto",
        "stack": "Python",
        "desc": "Automated Git CLI for commits, diffs, changelogs & secret scanning",
    },
    {
        "perm": "drwxr-xr-x",
        "name": "BUSify",
        "stack": "JavaScript",
        "desc": "Demand-aware college fleet allocation & capacitated routing",
    },
    {
        "perm": "drwxr-xr-x",
        "name": "polyphonic-instrument-tagging",
        "stack": "Python / ML",
        "desc": "Multi-label audio classification for musical instrument recognition",
    },
]


def build_projects_svg(filepath, is_dark=True):
    w, h = 985, 250
    if is_dark:
        bg = "#050a07"
        border = "#163824"
        divider = "#102b1b"
        green = "#33ff66"
        red = "#ff2a2a"
        dim = "#4f7a5f"
        text = "#c9d1d9"
        scan_opacity = "0.22"
    else:
        bg = "#f3f6f4"
        border = "#d0d7de"
        divider = "#dde3e8"
        green = "#1a7f37"
        red = "#cf222e"
        dim = "#57606a"
        text = "#1f2328"
        scan_opacity = "0.03"

    rows_svg = []
    start_y = 76
    row_gap = 40

    for i, p in enumerate(PROJECTS):
        y = start_y + i * row_gap
        rows_svg.append(
            f'<text x="24" y="{y}" font-family="\'Lucida Console\', \'Courier New\', monospace" font-size="13px">'
            f'<tspan fill="{dim}">{escape(p["perm"])}</tspan>'
            f'<tspan dx="14" fill="{red}" font-weight="bold">./</tspan>'
            f'<tspan fill="{green}" font-weight="bold">{escape(p["name"])}</tspan>'
            f'<tspan x="345" fill="{dim}">[{escape(p["stack"])}]</tspan>'
            f'<tspan x="468" fill="{text}">{escape(p["desc"])}</tspan>'
            f'</text>'
        )
        if i < len(PROJECTS) - 1:
            rows_svg.append(
                f'<line x1="24" y1="{y + 15}" x2="{w - 24}" y2="{y + 15}" '
                f'stroke="{divider}" stroke-width="1" stroke-dasharray="3,4"/>'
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
    root@fsociety:~/projects# ls -la --featured
  </text>
  <text x="{w - 24}" y="29" font-family="'Lucida Console', 'Courier New', monospace" font-size="11px"
        fill="{red}" font-weight="bold" text-anchor="end">
    4 DIR(S)
  </text>

  <line x1="18" y1="42" x2="{w - 18}" y2="42" stroke="{divider}" stroke-width="1"/>

  {"".join(rows_svg)}

  <text x="24" y="{h - 16}" font-family="'Lucida Console', 'Courier New', monospace" font-size="11px" fill="{dim}" opacity="0.85">
    EOF // connection encrypted // github.com/Sudhan-io?tab=repositories
  </text>

  <rect x="0" y="0" width="{w}" height="{h}" rx="14" fill="url(#crt-scanlines)" pointer-events="none"/>
</svg>
'''
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated {filepath} (dark={is_dark})")


if __name__ == "__main__":
    build_projects_svg("dist/projects-dark.svg", is_dark=True)
    build_projects_svg("dist/projects-light.svg", is_dark=False)
