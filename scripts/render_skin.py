#!/usr/bin/env python3
"""Render the hriday111 profile skin in the Dell 1996 catalog language."""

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

# Closed Dell 1996 palette from the design spec.
INK = "#000000"
CANVAS = "#FFFFFF"
RED = "#E91D2A"
YELLOW = "#FCC20F"
PURPLE = "#6A26A4"
OLIVE = "#8E8A25"
SAGE = "#B3BD95"
SALMON = "#D77A7A"
PEACH = "#E6915D"
LIME = "#C0D4A7"
SKY = "#9AB6C8"
STEEL = "#A5B8C0"
PERIWINKLE = "#8C9AE0"

DISPLAY = "Arial Black, Liberation Sans, Nimbus Sans, Arial, Helvetica, sans-serif"
UI = "Helvetica, Arial, Liberation Sans, Nimbus Sans, sans-serif"
BODY = "Times New Roman, Times, Liberation Serif, Nimbus Roman, serif"

PROJECTS = [
    {
        "slug": "devops-mini-k8s",
        "title": "DEVOPS-MINI-K8S",
        "body": "Mini Kubernetes-style job orchestrator in Go, with health probes and recovery.",
        "tint": PERIWINKLE,
        "new": True,
    },
    {
        "slug": "sprint1",
        "title": "SPRINT1",
        "body": "Multi-process C controller: motor, illumination, camera, named FIFOs.",
        "tint": SAGE,
        "new": False,
    },
    {
        "slug": "konsol",
        "title": "KONSOL",
        "body": "C console and launcher for a minimal Linux userspace.",
        "tint": STEEL,
        "new": False,
    },
    {
        "slug": "optilab",
        "title": "OPTILAB",
        "body": "Design, validate, then lab for Containerlab topologies.",
        "tint": SKY,
        "new": False,
    },
    {
        "slug": "tinyGpt",
        "title": "TINYGPT",
        "body": "Character-level GPT in PyTorch, trained on Azure ML.",
        "tint": PEACH,
        "new": True,
    },
    {
        "slug": "picoWheel",
        "title": "PICOWHEEL",
        "body": "DIY racing wheel on Raspberry Pi Pico, USB HID.",
        "tint": LIME,
        "new": False,
    },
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
    # Early January still belongs to the year that just closed.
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


def frame(width: int, height: int, inner: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="{width}" height="{height}" fill="{INK}"/>
  <rect x="8" y="8" width="{width - 16}" height="{height - 16}" fill="{CANVAS}"/>
  {inner}
</svg>
'''


def hero_svg() -> str:
    chips = ["GO", "C", "PYTHON", "LINUX", "POSIX", "DEVOPS"]
    chip_svg = []
    x = 28
    for chip in chips:
        width = 16 + len(chip) * 9
        chip_svg.append(
            f'<rect x="{x}" y="248" width="{width}" height="24" fill="{INK}"/>'
            f'<text x="{x + width / 2:.1f}" y="265" text-anchor="middle" fill="{CANVAS}" '
            f'font-family="{UI}" font-size="12" font-weight="700">{chip}</text>'
        )
        x += width + 8

    inner = f'''
  <rect x="8" y="8" width="1184" height="52" fill="{INK}"/>
  <text x="28" y="40" fill="{CANVAS}" font-family="{UI}" font-size="16" font-weight="700">SYSTEMS. LINUX. BACKENDS.</text>
  <text x="620" y="40" fill="{RED}" font-family="{UI}" font-size="16" font-weight="700">hridaybarot1@gmail.com</text>
  <rect x="1064" y="18" width="108" height="32" fill="{YELLOW}" stroke="{INK}"/>
  <rect x="1064" y="18" width="8" height="32" fill="{PURPLE}"/>
  <text x="1122" y="39" text-anchor="middle" fill="{INK}" font-family="{UI}" font-size="12" font-weight="700">WARSAW</text>
  <rect x="8" y="60" width="1184" height="78" fill="{OLIVE}"/>
  <text x="28" y="112" fill="{INK}" font-family="{DISPLAY}" font-size="36" font-weight="900">HRIDAY BAROT</text>
  <text x="28" y="164" fill="{INK}" font-family="{BODY}" font-size="16">CS at Warsaw University of Technology. @hriday111</text>
  <text x="28" y="190" fill="{INK}" font-family="{BODY}" font-size="16">I work where software meets a process, a host, or a board.</text>
  <text x="28" y="222" fill="{INK}" font-family="{UI}" font-size="12" font-weight="700">STACK</text>
  {''.join(chip_svg)}
  <circle cx="1108" cy="176" r="32" fill="{RED}"/>
  <circle cx="1108" cy="176" r="24" fill="{CANVAS}"/>
  <text x="1108" y="172" text-anchor="middle" fill="{INK}" font-family="{UI}" font-size="10" font-weight="700">PCEP</text>
  <text x="1108" y="186" text-anchor="middle" fill="{INK}" font-family="{BODY}" font-size="10">Python</text>
'''
    return frame(1200, 292, inner)


def ribbon_svg(project: dict) -> str:
    burst = ""
    if project["new"]:
        burst = f'''
  <g transform="translate(1048 18) rotate(-12)">
    <rect x="0" y="0" width="72" height="28" fill="{YELLOW}" stroke="{INK}"/>
    <text x="36" y="19" text-anchor="middle" fill="{INK}" font-family="{UI}" font-size="12" font-weight="700">NEW!</text>
  </g>'''
    inner = f'''
  <rect x="8" y="8" width="1184" height="30" fill="{CANVAS}"/>
  <path d="M8 38 H1192" stroke="{INK}"/>
  <text x="24" y="29" fill="{INK}" font-family="{UI}" font-size="14" font-weight="700">{svg_escape(project["title"])}</text>
  <rect x="8" y="38" width="1184" height="54" fill="{project["tint"]}"/>
  <rect x="8" y="8" width="1184" height="84" fill="none" stroke="{INK}"/>
  <text x="24" y="70" fill="{INK}" font-family="{BODY}" font-size="16">{svg_escape(project["body"])}</text>
  {burst}
'''
    return frame(1200, 100, inner)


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

    # Sequential scale from the closed catalog palette.
    heat = [CANVAS, LIME, SAGE, OLIVE, INK]
    cell, gap = 13, 4
    grid_w = len(weeks) * cell + (len(weeks) - 1) * gap
    origin_x = (1200 - grid_w) / 2
    origin_y = 82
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
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" fill="{heat[heat_level(count)]}" stroke="{INK}" stroke-width="0.6"/>'
            )
            if day.day <= 7 and day.month not in seen:
                seen.add(day.month)
                month_labels.append(
                    f'<text x="{x:.1f}" y="70" fill="{INK}" font-family="{BODY}" font-size="12">{months[day.month - 1]}</text>'
                )

    legend_x = 980
    legend = "".join(
        f'<rect x="{legend_x + i * 18}" y="22" width="12" height="12" fill="{color}" stroke="{INK}" stroke-width="0.6"/>'
        for i, color in enumerate(heat)
    )
    inner = f'''
  <rect x="8" y="8" width="1184" height="30" fill="{CANVAS}"/>
  <path d="M8 38 H1192" stroke="{INK}"/>
  <text x="24" y="29" fill="{INK}" font-family="{UI}" font-size="14" font-weight="700">{year} ACTIVITY</text>
  <text x="168" y="29" fill="{INK}" font-family="{BODY}" font-size="14">{total} contributions | {active} active days</text>
  <text x="{legend_x - 36}" y="32" fill="{INK}" font-family="{BODY}" font-size="12">Less</text>
  {legend}
  <text x="{legend_x + 96}" y="32" fill="{INK}" font-family="{BODY}" font-size="12">More</text>
  <rect x="8" y="38" width="1184" height="170" fill="{SKY}"/>
  <rect x="8" y="8" width="1184" height="200" fill="none" stroke="{INK}"/>
  {''.join(month_labels)}
  {''.join(squares)}
'''
    return frame(1200, 216, inner)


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
    for project in PROJECTS:
        write(ASSETS / f"ribbon-{project['slug']}.svg", ribbon_svg(project))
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
