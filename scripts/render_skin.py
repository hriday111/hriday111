#!/usr/bin/env python3
"""Render the hriday111 profile skin in the Aime minimal-technical language."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
USERNAME = "hriday111"

# Aime v2 tokens.
BRAND = "#3DBF3D"
TEXT_BRAND = "#33A033"
BG_PAGE = "#F3F3F5"
BG_PANEL = "#FFFFFF"
GRAY_1 = "#F5F6F7"
GRAY_2 = "#E8EAED"
GRAY_4 = "#A6ADBD"
GRAY_5 = "#747B8A"
GRAY_6 = "#5B6475"
GRAY_7 = "#444C5C"
GRAY_9 = "#232938"
GRAY_10 = "#060E1F"
LINE = "rgba(77,101,148,0.20)"
LINE_SUBTLE = "rgba(77,101,148,0.10)"
OVERLAY = "rgba(91,100,117,0.06)"

SANS = "PingFang SC, SF Pro Text, -apple-system, BlinkMacSystemFont, Noto Sans, sans-serif"
MONO = "JetBrains Mono, SF Mono, Menlo, Consolas, Liberation Mono, monospace"

PROJECTS = [
    ("devops-mini-k8s", "Mini Kubernetes-style job orchestrator in Go"),
    ("sprint1", "Multi-process C controller: motor, illumination, camera, FIFOs"),
    ("konsol", "C console and launcher for a minimal Linux userspace"),
    ("optilab", "Design, validate, then lab for Containerlab topologies"),
    ("tinyGpt", "Character-level GPT in PyTorch, trained on Azure ML"),
    ("picoWheel", "DIY racing wheel on Raspberry Pi Pico, USB HID"),
]


def fetch_json(url: str, headers: dict | None = None) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "hriday111-profile-skin",
            "Accept": "application/json",
            **(headers or {}),
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def load_contributions() -> list[dict]:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        query = {
            "query": """
            query($login: String!) {
              user(login: $login) {
                contributionsCollection {
                  contributionCalendar {
                    weeks {
                      contributionDays { date contributionCount }
                    }
                  }
                }
              }
            }
            """,
            "variables": {"login": USERNAME},
        }
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps(query).encode(),
            headers={
                "User-Agent": "hriday111-profile-skin",
                "Authorization": f"bearer {token}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = json.load(resp)
        weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        days = []
        for week in weeks:
            for day in week["contributionDays"]:
                days.append({"date": day["date"], "count": day["contributionCount"]})
        return sorted(days, key=lambda d: d["date"])

    data = fetch_json(f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=all")
    return sorted(data["contributions"], key=lambda d: d["date"])


def display_year(today: date | None = None) -> int:
    today = today or date.today()
    if today.month == 1 and today.day < 14:
        return today.year - 1
    return today.year


def heat_level(count: int) -> int:
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 5:
        return 2
    if count <= 9:
        return 3
    return 4


def svg_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def island_open(width: int, height: int) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <filter id="island" x="-2%" y="-4%" width="104%" height="112%">
      <feDropShadow dx="0" dy="2" stdDeviation="1.5" flood-color="#000000" flood-opacity="0.05"/>
    </filter>
  </defs>
  <rect width="{width}" height="{height}" fill="{BG_PAGE}"/>
'''


def hero_svg() -> str:
    tags = ["Go", "C", "Python", "Linux", "POSIX", "DevOps"]
    tag_svg = []
    x = 308
    for tag in tags:
        width = 24 + len(tag) * 8
        tag_svg.append(
            f'<rect x="{x}" y="156" width="{width}" height="28" rx="6" fill="{OVERLAY}"/>'
            f'<text x="{x + width / 2:.1f}" y="175" text-anchor="middle" fill="{GRAY_7}" '
            f'font-family="{SANS}" font-size="13" font-weight="400">{tag}</text>'
        )
        x += width + 8

    return island_open(1200, 220) + f'''
  <g filter="url(#island)">
    <rect x="8" y="8" width="1184" height="204" rx="20" fill="{BG_PANEL}"/>
    <path d="M8 28 A20 20 0 0 1 28 8 H268 V212 H28 A20 20 0 0 1 8 192 Z" fill="{BG_PAGE}"/>
    <path d="M268 8 V212" stroke="{LINE_SUBTLE}"/>
  </g>
  <rect x="28" y="28" width="24" height="24" rx="6" fill="{GRAY_10}"/>
  <circle cx="40" cy="40" r="4" fill="{BRAND}"/>
  <text x="64" y="45" fill="{GRAY_10}" font-family="{SANS}" font-size="14" font-weight="500">hriday111</text>
  <text x="28" y="84" fill="{GRAY_5}" font-family="{MONO}" font-size="13">@hriday111</text>
  <text x="28" y="112" fill="{GRAY_7}" font-family="{SANS}" font-size="13">Warsaw</text>
  <text x="28" y="136" fill="{GRAY_7}" font-family="{SANS}" font-size="13">WUT Computer Science</text>
  <rect x="28" y="160" width="72" height="28" rx="6" fill="{OVERLAY}"/>
  <text x="64" y="179" text-anchor="middle" fill="{GRAY_7}" font-family="{SANS}" font-size="13">PCEP</text>
  <text x="308" y="56" fill="{GRAY_10}" font-family="{SANS}" font-size="20" font-weight="500" letter-spacing="0.3">Hriday Barot</text>
  <text x="308" y="88" fill="{GRAY_9}" font-family="{SANS}" font-size="14" letter-spacing="0.3">CS at Warsaw University of Technology</text>
  <text x="308" y="116" fill="{GRAY_7}" font-family="{SANS}" font-size="14" letter-spacing="0.3">I work where software meets a process, a host, or a board.</text>
  <text x="308" y="144" fill="{TEXT_BRAND}" font-family="{MONO}" font-size="13">github.com/hriday111</text>
  {''.join(tag_svg)}
</svg>
'''


def projects_svg() -> str:
    rows = []
    y = 64
    for index, (slug, desc) in enumerate(PROJECTS):
        fill = GRAY_1 if index == 0 else "none"
        stroke = f'stroke="{LINE}"' if index == 0 else ""
        rows.append(
            f'<rect x="24" y="{y}" width="1152" height="56" rx="8" fill="{fill}" {stroke}/>'
            f'<text x="40" y="{y + 24}" fill="{TEXT_BRAND}" font-family="{MONO}" font-size="13">{svg_escape(slug)}</text>'
            f'<text x="40" y="{y + 44}" fill="{GRAY_5}" font-family="{SANS}" font-size="13">{svg_escape(desc)}</text>'
        )
        y += 64
    height = y + 16
    return island_open(1200, height) + f'''
  <g filter="url(#island)">
    <rect x="8" y="8" width="1184" height="{height - 16}" rx="20" fill="{BG_PANEL}"/>
  </g>
  <text x="28" y="44" fill="{GRAY_10}" font-family="{SANS}" font-size="16" font-weight="500" letter-spacing="0.3">Selected work</text>
  {''.join(rows)}
</svg>
'''


def activity_svg(days: list[dict], year: int) -> str:
    by_date = {d["date"]: d["count"] for d in days}
    start = date(year, 1, 1)
    end = date(year, 12, 31)
    grid_start = start - timedelta(days=(start.weekday() + 1) % 7)
    weeks = []
    cursor = grid_start
    while cursor <= end:
        week = []
        for _ in range(7):
            week.append(cursor)
            cursor += timedelta(days=1)
        weeks.append(week)

    span = (end - start).days + 1
    total = sum(by_date.get((start + timedelta(days=i)).isoformat(), 0) for i in range(span))
    active = sum(1 for i in range(span) if by_date.get((start + timedelta(days=i)).isoformat(), 0) > 0)

    heat = [GRAY_1, GRAY_2, GRAY_4, GRAY_6, GRAY_10]
    cell, gap = 12, 4
    grid_w = len(weeks) * cell + (len(weeks) - 1) * gap
    origin_x = (1200 - grid_w) / 2
    origin_y = 88
    squares = []
    month_labels = []
    seen = set()
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

    for wi, week in enumerate(weeks):
        for di, day in enumerate(week):
            if day.year != year:
                continue
            count = by_date.get(day.isoformat(), 0)
            x = origin_x + wi * (cell + gap)
            y = origin_y + di * (cell + gap)
            squares.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" fill="{heat[heat_level(count)]}"/>'
            )
            if day.day <= 7 and day.month not in seen:
                seen.add(day.month)
                month_labels.append(
                    f'<text x="{x:.1f}" y="76" fill="{GRAY_5}" font-family="{SANS}" font-size="12">{months[day.month - 1]}</text>'
                )

    legend_x = 1004
    legend = "".join(
        f'<rect x="{legend_x + i * 16}" y="36" width="12" height="12" rx="2" fill="{color}"/>'
        for i, color in enumerate(heat)
    )
    height = 220
    return island_open(1200, height) + f'''
  <g filter="url(#island)">
    <rect x="8" y="8" width="1184" height="204" rx="20" fill="{BG_PANEL}"/>
  </g>
  <text x="28" y="44" fill="{GRAY_10}" font-family="{SANS}" font-size="16" font-weight="500">{year}</text>
  <text x="76" y="44" fill="{GRAY_5}" font-family="{SANS}" font-size="13">{total} contributions  |  {active} active days</text>
  <text x="{legend_x - 36}" y="46" fill="{GRAY_5}" font-family="{SANS}" font-size="12">Less</text>
  {legend}
  <text x="{legend_x + 84}" y="46" fill="{GRAY_5}" font-family="{SANS}" font-size="12">More</text>
  {''.join(month_labels)}
  {''.join(squares)}
</svg>
'''


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def main() -> int:
    year = display_year()
    try:
        days = load_contributions()
    except (urllib.error.URLError, KeyError, TimeoutError) as exc:
        print(f"contribution fetch failed: {exc}", file=sys.stderr)
        return 1

    ASSETS.mkdir(exist_ok=True)
    write(ASSETS / "hero.svg", hero_svg())
    write(ASSETS / "projects.svg", projects_svg())
    write(ASSETS / "activity.svg", activity_svg(days, year))

    snapshot = {
        "generated_on": date.today().isoformat(),
        "year": year,
        "year_contributions": sum(d["count"] for d in days if d["date"].startswith(str(year))),
        "year_active_days": sum(1 for d in days if d["date"].startswith(str(year)) and d["count"] > 0),
    }
    write(ASSETS / "stats.json", json.dumps(snapshot, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
