#!/usr/bin/env python3
"""Builds the activity card (contribution heatmap + streaks), light and dark.

Runs every day in GitHub Actions; needs a GITHUB_TOKEN in the environment.

    GITHUB_TOKEN=... python3 .github/scripts/build_activity.py [out_dir]
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_assets import MONO, SANS, THEMES  # noqa: E402

USER = os.environ.get("PROFILE_USER", "Kwickos")
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
RAMPS = {
    "dark": ["rgba(255,255,255,0.05)", "#4A2314", "#80321A", "#C2441C", "#FF5A1F"],
    "light": ["rgba(0,0,0,0.06)", "#F8C9B1", "#F29C74", "#EC6F3C", "#E5480E"],
}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection {
  contributionCalendar { totalContributions weeks { contributionDays {
    date weekday contributionCount contributionLevel } } } } } }"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GitHub API error: {payload['errors']}")
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def streaks(days):
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today isn't over yet
        i -= 1
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    return current, longest


def days_label(n):
    return f"{n} day" if n == 1 else f"{n} days"


def card(cal, theme):
    t = THEMES[theme]
    ramp = RAMPS[theme]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    current, longest = streaks(days)
    total = cal["totalContributions"]

    W, pad = 860, 26
    pitch = min(15.0, (W - 2 * pad) / len(weeks))
    cell = pitch - 3
    grid_w = len(weeks) * pitch - 3
    gx = (W - grid_w) / 2
    gy = 132
    H = int(gy + 7 * pitch - 3 + pad)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="{total} contributions in the last year, current streak '
        f'{days_label(current)}, longest streak {days_label(longest)}">',
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18" fill="{t["surface"]}" stroke="{t["border"]}"/>',
        f'<text x="{gx}" y="60" font-family="{SANS}" font-size="34" font-weight="700" '
        f'letter-spacing="-1" fill="{t["text"]}">{total:,}</text>',
        f'<text x="{gx}" y="84" font-family="{SANS}" font-size="14" fill="{t["muted"]}">'
        'contributions in the last year</text>',
    ]
    right = gx + grid_w
    for x, value, label in ((right, days_label(current), "CURRENT STREAK"),
                            (right - 170, days_label(longest), "LONGEST STREAK")):
        out.append(f'<text x="{x}" y="56" text-anchor="end" font-family="{SANS}" font-size="22" '
                   f'font-weight="650" fill="{t["text"]}">{escape(value)}</text>')
        out.append(f'<text x="{x}" y="80" text-anchor="end" font-family="{MONO}" font-size="11" '
                   f'letter-spacing="1.3" fill="{t["faint"]}">{label}</text>')

    # Month labels
    last_month, last_col = None, -10
    for col, w in enumerate(weeks):
        month = dt.date.fromisoformat(w["contributionDays"][0]["date"]).month
        if month != last_month:
            if col - last_col >= 3 and col < len(weeks) - 1:
                out.append(f'<text x="{gx + col * pitch:.1f}" y="{gy - 10}" font-family="{MONO}" '
                           f'font-size="10.5" fill="{t["faint"]}">{MONTHS[month - 1]}</text>')
                last_col = col
            last_month = month

    # Cells, revealed column by column when the image loads
    for col, w in enumerate(weeks):
        delay = round(col * 0.014, 3)
        dur = round(delay + 0.35, 3)
        for d in w["contributionDays"]:
            fill = ramp[LEVELS.index(d["contributionLevel"])]
            out.append(
                f'<rect x="{gx + col * pitch:.1f}" y="{gy + d["weekday"] * pitch:.1f}" '
                f'width="{cell:.1f}" height="{cell:.1f}" rx="2.6" fill="{fill}">'
                f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{delay / dur:.3f};1" '
                f'dur="{dur}s" fill="freeze"/></rect>'
            )
    out.append('</svg>')
    return "\n".join(out)


def main():
    cal = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (OUT / f"activity-{theme}.svg").write_text(card(cal, theme), encoding="utf-8")
    print(f"OK: {cal['totalContributions']} contributions -> {OUT}/activity-*.svg")


if __name__ == "__main__":
    main()
