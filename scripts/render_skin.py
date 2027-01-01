#!/usr/bin/env python3
"""Render the hriday111 profile skin in the RawBlock v2 language."""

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

DISPLAY = "Space Grotesk, Inter, ui-sans-serif, system-ui, Noto Sans, sans-serif"
SANS = "Inter, ui-sans-serif, system-ui, -apple-system, Noto Sans, sans-serif"
MONO = "JetBrains Mono, SF Mono, Menlo, Consolas, Liberation Mono, monospace"
TAGS = "Go  ·  C  ·  Python  ·  Linux  ·  POSIX  ·  DevOps"

PROJECTS = [
    ("devops-mini-k8s", "Mini Kubernetes-style job orchestrator in Go"),
    ("sprint1", "Multi-process C controller: motor, illumination, camera, FIFOs"),
    ("konsol", "C console and launcher for a minimal Linux userspace"),
    ("optilab", "Design, validate, then lab for Containerlab topologies"),
    ("tinyGpt", "Character-level GPT in PyTorch, trained on Azure ML"),
    ("picoWheel", "DIY racing wheel on Raspberry Pi Pico, USB HID"),
]

THEMES = {
    "light": {
        "text": "#0A0A0C",
        "muted": "#54565C",
        "faint": "#8A8D94",
        "line": "#0A0A0C",
        "heat": ["#D8DBE0", "#8A8D94", "#54565C", "#2B2D33", "#0A0A0C"],
    },
    "dark": {
        "text": "#F4F5F7",
        "muted": "#A2A5AD",
        "faint": "#6C6F77",
        "line": "#F4F5F7",
        "heat": ["#16171B", "#2B2D33", "#6C6F77", "#A2A5AD", "#F4F5F7"],
    },
}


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


def year_stats(days: list[dict], year: int) -> tuple[int, int]:
    year_days = [d for d in days if d["date"].startswith(str(year))]
    total = sum(d["count"] for d in year_days)
    active = sum(1 for d in year_days if d["count"] > 0)
    return total, active


def calendar_weeks(year: int) -> list[list[date]]:
    start = date(year, 1, 1)
    end = date(year, 12, 31)
    cursor = start - timedelta(days=(start.weekday() + 1) % 7)
    weeks: list[list[date]] = []
    while cursor <= end:
        week = []
        for _ in range(7):
            week.append(cursor)
            cursor += timedelta(days=1)
        weeks.append(week)
    return weeks


def heatmap(
    days: list[dict],
    year: int,
    *,
    origin_x: float,
    origin_y: float,
    colors: list[str],
    label_fill: str,
) -> tuple[str, float]:
    by_date = {d["date"]: d["count"] for d in days}
    weeks = calendar_weeks(year)
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    cell, gap = 11, 3
    squares: list[str] = []
    labels: list[str] = []
    seen: set[int] = set()
    for wi, week in enumerate(weeks):
        for di, day in enumerate(week):
            if day.year != year:
                continue
            x = origin_x + wi * (cell + gap)
            y = origin_y + di * (cell + gap)
            fill = colors[heat_level(by_date.get(day.isoformat(), 0))]
            squares.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" fill="{fill}"/>'
            )
            if day.day <= 7 and day.month not in seen:
                seen.add(day.month)
                labels.append(
                    f'<text x="{x:.1f}" y="{origin_y - 8:.1f}" fill="{label_fill}" '
                    f'font-family="{MONO}" font-size="11">{months[day.month - 1]}</text>'
                )
    grid_w = len(weeks) * cell + (len(weeks) - 1) * gap
    return "".join(labels) + "".join(squares), grid_w


def profile_svg(days: list[dict], year: int, theme: str) -> str:
    tokens = THEMES[theme]
    text, muted, faint = tokens["text"], tokens["muted"], tokens["faint"]
    line, heat = tokens["line"], tokens["heat"]
    width = 860
    total, active = year_stats(days, year)

    rows = []
    y = 216
    for slug, desc in PROJECTS:
        rows.append(
            f'<text x="0" y="{y}" fill="{text}" font-family="{MONO}" font-size="13">{svg_escape(slug)}</text>'
            f'<text x="176" y="{y}" fill="{muted}" font-family="{SANS}" font-size="14">{svg_escape(desc)}</text>'
            f'<line x1="0" y1="{y + 14}" x2="{width}" y2="{y + 14}" stroke="{line}" stroke-width="1"/>'
        )
        y += 36

    year_y = y + 32
    legend_y = year_y - 10
    heat_y = year_y + 40
    _, grid_w = heatmap(
        days, year, origin_x=0, origin_y=heat_y, colors=heat, label_fill=faint
    )
    shift = (width - grid_w) / 2
    heat_markup, _ = heatmap(
        days, year, origin_x=shift, origin_y=heat_y, colors=heat, label_fill=faint
    )

    legend_x = width - 148
    legend = "".join(
        f'<rect x="{legend_x + i * 16}" y="{legend_y}" width="11" height="11" fill="{color}" stroke="{line}" stroke-width="1"/>'
        for i, color in enumerate(heat)
    )
    height = heat_y + 7 * 14 + 16
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none">
  <text x="0" y="16" fill="{muted}" font-family="{MONO}" font-size="12" letter-spacing="1.2">SYSTEMS / LINUX / BACKENDS</text>
  <text x="0" y="50" fill="{text}" font-family="{DISPLAY}" font-size="28" font-weight="700" letter-spacing="-0.4">HRIDAY BAROT</text>
  <text x="0" y="76" fill="{muted}" font-family="{SANS}" font-size="14">CS at Warsaw University of Technology</text>
  <text x="0" y="98" fill="{text}" font-family="{SANS}" font-size="14">I work where software meets a process, a host, or a board.</text>
  <text x="0" y="122" fill="{text}" font-family="{MONO}" font-size="13">github.com/hriday111</text>
  <text x="0" y="150" fill="{muted}" font-family="{MONO}" font-size="12">{TAGS}   ·   PCEP   ·   WARSAW</text>
  <line x1="0" y1="166" x2="{width}" y2="166" stroke="{line}" stroke-width="2"/>
  <text x="0" y="192" fill="{text}" font-family="{DISPLAY}" font-size="16" font-weight="700" letter-spacing="0.8">SELECTED WORK</text>
  {''.join(rows)}
  <text x="0" y="{year_y}" fill="{text}" font-family="{DISPLAY}" font-size="16" font-weight="700">{year}</text>
  <text x="64" y="{year_y}" fill="{muted}" font-family="{MONO}" font-size="12">{total} CONTRIBUTIONS  /  {active} DAYS</text>
  <text x="{legend_x - 40}" y="{year_y}" fill="{faint}" font-family="{MONO}" font-size="11">LESS</text>
  {legend}
  <text x="{legend_x + 84}" y="{year_y}" fill="{faint}" font-family="{MONO}" font-size="11">MORE</text>
  {heat_markup}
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
    write(ASSETS / "profile-light.svg", profile_svg(days, year, "light"))
    write(ASSETS / "profile-dark.svg", profile_svg(days, year, "dark"))

    for stale in ("hero.svg", "projects.svg", "activity.svg"):
        path = ASSETS / stale
        if path.exists():
            path.unlink()
            print(f"removed {path.relative_to(ROOT)}")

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
