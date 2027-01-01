#!/usr/bin/env python3
"""Render the hriday111 profile skin in the RawBlock v2 language."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
USERNAME = "hriday111"

DISPLAY = "Space Grotesk, Inter, ui-sans-serif, system-ui, Noto Sans, sans-serif"
SANS = "Inter, ui-sans-serif, system-ui, -apple-system, Noto Sans, sans-serif"
MONO = "JetBrains Mono, SF Mono, Menlo, Consolas, Liberation Mono, monospace"

SKILLS = [
    ("LANGUAGES", "Python, Go, C, C++, C#, Bash / POSIX shell, SQL"),
    ("SYSTEMS", "Linux internals, POSIX IPC, signals, daemons, FIFOs, Buildroot"),
    ("INFRA", "Docker, GitHub Actions, GNU Make, Azure, DNS, firewall hardening"),
    ("BACKEND", "REST APIs, JSON / HTTP, TCP/IP, multi-process concurrency"),
    ("QUALITY", "pytest, xUnit, CodeQL, structured logs, core-dump debugging"),
]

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
    },
    "dark": {
        "text": "#F4F5F7",
        "muted": "#A2A5AD",
        "faint": "#6C6F77",
        "line": "#F4F5F7",
    },
}


def api_headers() -> dict[str, str]:
    headers = {
        "User-Agent": "hriday111-profile-skin",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"bearer {token}"
    return headers


def fetch_json(url: str) -> dict | list:
    req = urllib.request.Request(url, headers=api_headers())
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def load_live_stats() -> dict[str, int]:
    user = fetch_json(f"https://api.github.com/users/{USERNAME}")
    stars = 0
    page = 1
    while True:
        repos = fetch_json(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={page}&type=owner"
        )
        if not repos:
            break
        stars += sum(int(repo.get("stargazers_count", 0)) for repo in repos)
        if len(repos) < 100:
            break
        page += 1
    return {
        "public_repos": int(user["public_repos"]),
        "followers": int(user["followers"]),
        "stars": stars,
    }


def svg_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def section_title(y: int, label: str, text: str) -> str:
    return (
        f'<text x="0" y="{y}" fill="{text}" font-family="{DISPLAY}" '
        f'font-size="16" font-weight="700" letter-spacing="0.8">{label}</text>'
    )


def profile_svg(stats: dict[str, int], theme: str) -> str:
    tokens = THEMES[theme]
    text, muted, faint, line = tokens["text"], tokens["muted"], tokens["faint"], tokens["line"]
    width = 860
    live = (
        f'{stats["public_repos"]} REPOS   ·   {stats["stars"]} STARS   ·   '
        f'{stats["followers"]} FOLLOWERS'
    )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="HEIGHT" viewBox="0 0 {width} HEIGHT" fill="none">',
        f'  <text x="0" y="16" fill="{muted}" font-family="{MONO}" font-size="12" letter-spacing="1.2">SYSTEMS / LINUX / BACKENDS</text>',
        f'  <text x="0" y="50" fill="{text}" font-family="{DISPLAY}" font-size="28" font-weight="700" letter-spacing="-0.4">HRIDAY BAROT</text>',
        f'  <text x="0" y="76" fill="{muted}" font-family="{SANS}" font-size="14">CS at Warsaw University of Technology  ·  Warsaw</text>',
        f'  <text x="0" y="98" fill="{text}" font-family="{SANS}" font-size="14">I work where software meets a process, a host, or a board.</text>',
        f'  <text x="0" y="122" fill="{text}" font-family="{MONO}" font-size="13">github.com/hriday111</text>',
        f'  <text x="0" y="150" fill="{muted}" font-family="{MONO}" font-size="12">{live}</text>',
        f'  <line x1="0" y1="166" x2="{width}" y2="166" stroke="{line}" stroke-width="2"/>',
        f'  {section_title(192, "ABOUT", text)}',
        f'  <text x="0" y="218" fill="{text}" font-family="{SANS}" font-size="14">Computer science student at WUT. Software and embedded Linux intern at EMG Systems.</text>',
        f'  <text x="0" y="240" fill="{muted}" font-family="{SANS}" font-size="14">PCEP certified. I build Linux services, POSIX process pipelines, Go backends, and small hardware.</text>',
        f'  <text x="0" y="262" fill="{muted}" font-family="{SANS}" font-size="14">English C1, Polish B1. Robotics from the ground up, and piano when I am not in a terminal.</text>',
        f'  <line x1="0" y1="280" x2="{width}" y2="280" stroke="{line}" stroke-width="1"/>',
        f'  {section_title(306, "SKILLS AND TOOLSET", text)}',
    ]

    y = 334
    for label, value in SKILLS:
        parts.append(
            f'  <text x="0" y="{y}" fill="{text}" font-family="{MONO}" font-size="12">{label}</text>'
            f'<text x="132" y="{y}" fill="{muted}" font-family="{SANS}" font-size="14">{svg_escape(value)}</text>'
        )
        y += 28

    y += 8
    parts.append(f'  <line x1="0" y1="{y}" x2="{width}" y2="{y}" stroke="{line}" stroke-width="1"/>')
    y += 26
    parts.append(f'  {section_title(y, "SELECTED WORK", text)}')
    y += 28
    for slug, desc in PROJECTS:
        parts.append(
            f'  <text x="0" y="{y}" fill="{text}" font-family="{MONO}" font-size="13">{svg_escape(slug)}</text>'
            f'<text x="176" y="{y}" fill="{muted}" font-family="{SANS}" font-size="14">{svg_escape(desc)}</text>'
            f'<line x1="0" y1="{y + 14}" x2="{width}" y2="{y + 14}" stroke="{line}" stroke-width="1"/>'
        )
        y += 36

    height = y + 8
    svg = "\n".join(parts) + "\n</svg>\n"
    return svg.replace("HEIGHT", str(height))


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def main() -> int:
    try:
        stats = load_live_stats()
    except (urllib.error.URLError, KeyError, TimeoutError, TypeError) as exc:
        print(f"GitHub stats fetch failed: {exc}", file=sys.stderr)
        return 1

    ASSETS.mkdir(exist_ok=True)
    write(ASSETS / "profile-light.svg", profile_svg(stats, "light"))
    write(ASSETS / "profile-dark.svg", profile_svg(stats, "dark"))

    snapshot = {
        "generated_on": date.today().isoformat(),
        **stats,
    }
    write(ASSETS / "stats.json", json.dumps(snapshot, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
