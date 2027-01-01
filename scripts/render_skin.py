#!/usr/bin/env python3
"""Render the hriday111 profile skin from public GitHub activity."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
USERNAME = "hriday111"

# Identicon purple sampled from the public GitHub avatar.
THEMES = {
    "dark": {
        "canvas": "#0D1117",
        "card": "#161B22",
        "border": "#30363D",
        "text": "#E6EDF3",
        "muted": "#8B949E",
        "faint": "#6E7681",
        "chip": "#21262D",
        "accent": "#C893D7",
        "heat": ["#21262D", "#3D2A45", "#6B4578", "#A56BB8", "#C893D7"],
    },
    "light": {
        "canvas": "#FFFFFF",
        "card": "#F6F8FA",
        "border": "#D0D7DE",
        "text": "#1F2328",
        "muted": "#656D76",
        "faint": "#6E7781",
        "chip": "#EEF1F4",
        "accent": "#7A4E8A",
        "heat": ["#D8DEE4", "#E4C6EC", "#C992D6", "#A86BB8", "#7A4E8A"],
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


def year_slice(days: list[dict], year: int) -> list[dict]:
    return [d for d in days if d["date"].startswith(str(year))]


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


def hero_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    chips = ["Go", "C", "Python", "Linux", "POSIX", "DevOps"]
    chip_svg = []
    x = 48
    for chip in chips:
        width = 18 + len(chip) * 8.2
        chip_svg.append(
            f'<rect x="{x:.1f}" y="196" width="{width:.1f}" height="26" rx="13" fill="{t["chip"]}" stroke="{t["border"]}"/>'
            f'<text x="{x + width / 2:.1f}" y="214" text-anchor="middle" fill="{t["muted"]}" '
            f'font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" font-size="12">{svg_escape(chip)}</text>'
        )
        x += width + 8

    accent = t["accent"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="248" viewBox="0 0 1200 248" role="img" aria-label="Hriday Barot, systems, Linux, and backends">
  <rect width="1200" height="248" fill="{t["canvas"]}"/>
  <rect x="0.5" y="0.5" width="1199" height="247" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>
  <rect x="0" y="18" width="4" height="212" rx="2" fill="{accent}"/>
  <circle cx="1092" cy="124" r="62" fill="none" stroke="{accent}" stroke-opacity="0.16"/>
  <circle cx="1092" cy="124" r="38" fill="none" stroke="{accent}" stroke-opacity="0.22"/>
  <circle cx="1092" cy="124" r="8" fill="{accent}" fill-opacity="0.28"/>
  <text x="48" y="48" fill="{accent}" font-family="DejaVu Sans Mono, Liberation Mono, monospace" font-size="12" letter-spacing="2.4">SYSTEMS  /  LINUX  /  BACKENDS</text>
  <text x="1152" y="48" text-anchor="end" fill="{t["faint"]}" font-family="DejaVu Sans Mono, Liberation Mono, monospace" font-size="12" letter-spacing="1.6">WARSAW</text>
  <text x="48" y="108" fill="{t["text"]}" font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" font-size="44" font-weight="700">Hriday Barot</text>
  <text x="48" y="142" fill="{t["muted"]}" font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" font-size="16">CS at Warsaw University of Technology  |  @hriday111</text>
  <text x="48" y="172" fill="{t["text"]}" font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" font-size="15">I work where software meets a process, a host, or a board.</text>
  {''.join(chip_svg)}
</svg>
'''


def activity_svg(theme_name: str, days: list[dict], year: int) -> str:
    t = THEMES[theme_name]
    by_date = {d["date"]: d["count"] for d in days}
    start = date(year, 1, 1)
    end = date(year, 12, 31)
    # GitHub weeks start on Sunday.
    grid_start = start - timedelta(days=(start.weekday() + 1) % 7)
    weeks = []
    cursor = grid_start
    while cursor <= end:
        week = []
        for _ in range(7):
            week.append(cursor)
            cursor += timedelta(days=1)
        weeks.append(week)

    total = sum(by_date.get(d.isoformat(), 0) for d in (start + timedelta(days=i) for i in range((end - start).days + 1)))
    active = sum(1 for i in range((end - start).days + 1) if by_date.get((start + timedelta(days=i)).isoformat(), 0) > 0)

    width = 1200
    height = 196
    cell = 13
    gap = 4
    grid_w = len(weeks) * cell + (len(weeks) - 1) * gap
    origin_x = (width - grid_w) / 2
    origin_y = 62
    squares = []
    month_labels = []
    seen_months = set()
    month_names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

    for wi, week in enumerate(weeks):
        for di, day in enumerate(week):
            if day.year != year:
                continue
            count = by_date.get(day.isoformat(), 0)
            level = heat_level(count)
            x = origin_x + wi * (cell + gap)
            y = origin_y + di * (cell + gap)
            fill = t["heat"][level]
            squares.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}">'
                f'<title>{day.isoformat()}: {count}</title></rect>'
            )
            if day.day <= 7 and day.month not in seen_months:
                seen_months.add(day.month)
                month_labels.append(
                    f'<text x="{x:.1f}" y="54" fill="{t["faint"]}" font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" font-size="11">{month_names[day.month - 1]}</text>'
                )

    legend_x = width - 196
    legend = []
    for i, color in enumerate(t["heat"]):
        legend.append(
            f'<rect x="{legend_x + i * 18}" y="24" width="12" height="12" rx="2.5" fill="{color}"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{year} contribution calendar, {total} contributions">
  <rect width="{width}" height="{height}" fill="{t["canvas"]}"/>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>
  <text x="48" y="34" fill="{t["text"]}" font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" font-size="14" font-weight="600">{year}</text>
  <text x="92" y="34" fill="{t["muted"]}" font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" font-size="13">{total} contributions  |  {active} active days</text>
  <text x="{legend_x - 38}" y="34" fill="{t["faint"]}" font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" font-size="11">Less</text>
  {''.join(legend)}
  <text x="{legend_x + 96}" y="34" fill="{t["faint"]}" font-family="DejaVu Sans, Liberation Sans, Arial, sans-serif" font-size="11">More</text>
  {''.join(month_labels)}
  {''.join(squares)}
</svg>
'''


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def main() -> int:
    year = datetime.now().year
    try:
        days = load_contributions()
    except (urllib.error.URLError, KeyError, TimeoutError) as exc:
        print(f"contribution fetch failed: {exc}", file=sys.stderr)
        return 1

    ASSETS.mkdir(exist_ok=True)
    for theme in THEMES:
        write(ASSETS / f"hero-{theme}.svg", hero_svg(theme))
        write(ASSETS / f"activity-{theme}.svg", activity_svg(theme, days, year))

    snapshot = {
        "generated_on": date.today().isoformat(),
        "year": year,
        "year_contributions": sum(d["count"] for d in year_slice(days, year)),
        "year_active_days": sum(1 for d in year_slice(days, year) if d["count"] > 0),
    }
    write(ASSETS / "stats.json", json.dumps(snapshot, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
