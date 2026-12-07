#!/usr/bin/env python3
"""Builds the README visuals: animated header, project cards and stack.

Every visual comes in a light and a dark version; the README picks one from
the visitor's GitHub theme. Edit the data below, then run:

    python3 .github/scripts/build_assets.py
"""
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"

SANS = ("-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', "
        "'Helvetica Neue', Helvetica, Arial, sans-serif")
MONO = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Liberation Mono', monospace")

ACCENT = "#FF5A1F"

THEMES = {
    "dark": dict(
        bg="#0B0B0D", surface="#141417", border="#26262B", text="#F3F1EC",
        muted="#9A978F", faint="#5E5C57", accent="#FF5A1F",
        bar="rgba(255,255,255,0.035)", hair="rgba(255,255,255,0.07)",
        grid="rgba(255,255,255,0.07)", dock="rgba(255,255,255,0.05)",
        dock_border="rgba(255,255,255,0.10)", shadow=0.55, glow=0.26,
        pill="rgba(255,255,255,0.04)",
    ),
    "light": dict(
        bg="#F4F2ED", surface="#FFFFFF", border="#E2DED5", text="#151514",
        muted="#66635D", faint="#A29E95", accent="#E5480E",
        bar="rgba(0,0,0,0.03)", hair="rgba(0,0,0,0.07)",
        grid="rgba(0,0,0,0.08)", dock="rgba(255,255,255,0.72)",
        dock_border="rgba(0,0,0,0.08)", shadow=0.10, glow=0.20,
        pill="rgba(0,0,0,0.025)",
    ),
}

TAGLINE = "I build native macOS apps and AI tools."
LANGS_LINE = ["RUST", "SWIFT", "TYPESCRIPT"]

# Order = dock order = card order.
PROJECTS = [
    dict(id="kowo-studio", name="Kowo Studio", notch="screen recorder",
         desc="Screen recorder for macOS with automatic zoom, smooth cursor and motion blur.",
         lang="TypeScript"),
    dict(id="better-harness", name="Better Harness", notch="Claude CLI, as a Mac app",
         desc="Lightweight macOS app for the Claude CLI, built to replace Claude Desktop's Code tab.",
         lang="TypeScript"),
    dict(id="unicorn-rewrite", name="Unicorn Rewrite", notch="fix text anywhere",
         desc="Fix or rewrite the selected text in any macOS app with a single shortcut.",
         lang="Rust"),
    dict(id="livechat", name="Livechat", notch="Discord overlay for games",
         desc="Streams photos and videos from a Discord channel as a live overlay on top of your games.",
         lang="Rust"),
]

LANG_COLORS = {"TypeScript": "#3178C6", "Rust": "#DEA584", "Python": "#3572A5", "Swift": "#F05138"}

STACK = [
    ("languages", ["TypeScript", "Rust", "Swift", "Python"]),
    ("frameworks", ["Tauri", "Electron", "Next.js", "Tailwind CSS", "Prisma"]),
    ("ai & infra", ["Claude", "OpenRouter", "MCP", "Railway", "Supabase"]),
]


# --------------------------------------------------------------------------
# App icons (drawn in a 56 x 56 square)
# --------------------------------------------------------------------------
def tile(fill, glyph, light_tile=False):
    edge = "rgba(0,0,0,0.07)" if light_tile else "rgba(255,255,255,0.10)"
    return (
        f'<rect width="56" height="56" rx="14" fill="{fill}"/>'
        f'<rect width="56" height="28" rx="14" fill="#FFFFFF" opacity="0.06"/>'
        f'{glyph}'
        f'<rect x="0.5" y="0.5" width="55" height="55" rx="13.5" fill="none" stroke="{edge}"/>'
    )


def arc(cx, cy, r, a0, a1, sweep):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    return f"M{x0:.2f} {y0:.2f}A{r} {r} 0 0 {sweep} {x1:.2f} {y1:.2f}"


ICONS = {
    "kowo-studio": tile("#1D1D20",
        '<circle cx="28" cy="28" r="14.5" fill="none" stroke="#FFFFFF" stroke-opacity="0.28" stroke-width="2.5"/>'
        f'<circle cx="28" cy="28" r="8.5" fill="{ACCENT}"/>'),
    "better-harness": tile("#0E0E10",
        '<path d="M17 19.5 L25.5 28 L17 36.5" fill="none" stroke="#F3F1EC" stroke-width="3.4" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="28.5" y="34" width="12" height="3.4" rx="1.7" fill="{ACCENT}"/>'),
    "unicorn-rewrite": tile("#F4F1EA",
        '<rect x="14" y="16.5" width="28" height="3.6" rx="1.8" fill="#1D1D20" opacity="0.8"/>'
        f'<rect x="12" y="23.6" width="27" height="9" rx="2.5" fill="{ACCENT}" opacity="0.28"/>'
        '<rect x="14" y="26.3" width="22" height="3.6" rx="1.8" fill="#1D1D20"/>'
        '<rect x="14" y="36" width="17" height="3.6" rx="1.8" fill="#1D1D20" opacity="0.8"/>'
        f'<rect x="38.5" y="21.5" width="2.4" height="13" rx="1.2" fill="{ACCENT}"/>',
        light_tile=True),
    "livechat": tile("#3B6CF6",
        '<rect x="11" y="18" width="31" height="21" rx="3.5" fill="none" stroke="#FFFFFF" stroke-width="2.6"/>'
        '<rect x="21" y="41.5" width="11" height="2.6" rx="1.3" fill="#FFFFFF"/>'
        '<rect x="29" y="11" width="17" height="13" rx="3" fill="#FFFFFF"/>'
        '<path d="M31.5 21.5 L35 17.2 L37.6 19.8 L39.6 17.8 L43.5 21.5 Z" fill="#3B6CF6"/>'),
}


# --------------------------------------------------------------------------
# Animation helpers (SMIL animates inside GitHub's <img> tags)
# --------------------------------------------------------------------------
EASE = "0.3 0.7 0.2 1"
EASE_IN = "0.55 0 0.85 0.35"
LINEAR = "0 0 1 1"


def animate(attr, frames, total, kind="animate", extra=""):
    """frames: list of (time, value, spline into this frame)."""
    times = ";".join(f"{t / total:.4f}" for t, _, _ in frames)
    values = ";".join(str(v) for _, v, _ in frames)
    splines = ";".join(s for _, _, s in frames[1:])
    tag = "animateTransform" if kind == "transform" else "animate"
    return (f'<{tag} attributeName="{attr}" {extra} dur="{total}s" repeatCount="indefinite" '
            f'calcMode="spline" keyTimes="{times}" values="{values}" keySplines="{splines}"/>')


# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
W, H = 1200, 440
LEAD, SLOT, REST = 0.5, 2.6, 1.2
LOOP = round(LEAD + SLOT * len(PROJECTS) + REST, 2)
NOTCH_IDLE = (176, 34)
NOTCH_OPEN = (400, 46)


def slot_start(i):
    return LEAD + i * SLOT


def per_slot(idle, open_, t_open=(-0.1, 0.32), t_close=(0.72, 0.4)):
    frames = [(0, idle, LINEAR)]
    for i in range(len(PROJECTS)):
        s = slot_start(i)
        frames += [(s + t_open[0], idle, LINEAR), (s + t_open[1], open_, EASE),
                   (s + SLOT - t_close[0], open_, LINEAR), (s + SLOT - t_close[1], idle, EASE)]
    frames.append((LOOP, idle, LINEAR))
    return frames


def header(theme):
    t = THEMES[theme]
    cx = W / 2
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="Kwick. {escape(TAGLINE)}">',
        '<defs>',
        f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>',
        f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="11" cy="11" r="1" fill="{t["grid"]}"/></pattern>',
        '<radialGradient id="fade" cx="50%" cy="42%" r="62%">'
        '<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>',
        f'<mask id="dotmask"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>',
        '<radialGradient id="glow" cx="50%" cy="100%" r="62%">'
        f'<stop offset="0" stop-color="{t["accent"]}" stop-opacity="{t["glow"]}"/>'
        f'<stop offset="0.55" stop-color="{t["accent"]}" stop-opacity="{t["glow"] * 0.25:.3f}"/>'
        f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>',
        '<filter id="dockshadow" x="-20%" y="-40%" width="140%" height="200%">'
        f'<feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#000" flood-opacity="{t["shadow"]}"/></filter>',
        '</defs>',
        '<g clip-path="url(#frame)">',
        f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
        f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#dotmask)"/>',
        f'<rect x="0" y="150" width="{W}" height="{H - 150}" fill="url(#glow)"/>',
    ]

    # Menu bar
    wx, wy = 1052, 25.5
    out += [
        f'<rect width="{W}" height="36" fill="{t["bar"]}"/>',
        f'<rect y="35.5" width="{W}" height="0.8" fill="{t["hair"]}"/>',
        f'<rect x="24" y="11.5" width="13" height="13" rx="3.5" fill="{t["accent"]}"/>',
        f'<text x="50" y="23" font-family="{SANS}" font-size="13.5" font-weight="650" fill="{t["text"]}">Kwick</text>',
        "".join(f'<path d="{arc(wx, wy, r, -135, -45, 1)}" fill="none" stroke="{t["muted"]}" '
                f'stroke-width="1.7" stroke-linecap="round"/>' for r in (5, 9.5)),
        f'<circle cx="{wx}" cy="{wy}" r="1.7" fill="{t["muted"]}"/>',
        f'<rect x="1080" y="12.5" width="24" height="11.5" rx="3.2" fill="none" stroke="{t["muted"]}" stroke-width="1.2"/>',
        f'<rect x="1082.5" y="15" width="15" height="6.5" rx="1.6" fill="{t["muted"]}"/>',
        f'<rect x="1105.5" y="16.3" width="1.8" height="4" rx="0.9" fill="{t["muted"]}"/>',
        f'<text x="1176" y="23" text-anchor="end" font-family="{SANS}" font-size="13.5" '
        f'font-weight="500" fill="{t["muted"]}">9:41</text>',
    ]

    # Notch that opens like the Dynamic Island
    def nx(w):
        return round(cx - w / 2, 2)

    out.append(
        f'<rect x="{nx(NOTCH_IDLE[0])}" y="-24" width="{NOTCH_IDLE[0]}" height="{NOTCH_IDLE[1] + 24}" rx="17" fill="#000">'
        + animate("x", per_slot(nx(NOTCH_IDLE[0]), nx(NOTCH_OPEN[0])), LOOP)
        + animate("width", per_slot(NOTCH_IDLE[0], NOTCH_OPEN[0]), LOOP)
        + animate("height", per_slot(NOTCH_IDLE[1] + 24, NOTCH_OPEN[1] + 24), LOOP)
        + '</rect>'
    )
    out.append(f'<circle cx="{cx + 52}" cy="17" r="4" fill="#15151A" stroke="#24242C" stroke-width="1.2">'
               + animate("opacity", per_slot(1, 0, (-0.1, 0.1), (0.6, 0.35)), LOOP) + '</circle>')
    for i, p in enumerate(PROJECTS):
        s = slot_start(i)
        op = [(0, 0, LINEAR), (s + 0.16, 0, LINEAR), (s + 0.38, 1, EASE),
              (s + SLOT - 0.86, 1, LINEAR), (s + SLOT - 0.7, 0, EASE), (LOOP, 0, LINEAR)]
        out.append(
            f'<g opacity="0">{animate("opacity", op, LOOP)}'
            f'<text x="{cx}" y="28.5" text-anchor="middle" font-family="{SANS}" font-size="15">'
            f'<tspan fill="{ACCENT}">●</tspan>'
            f'<tspan dx="8" fill="#F3F1EC" font-weight="650">{escape(p["name"])}</tspan>'
            f'<tspan dx="8" fill="#8F8C86">{escape(p["notch"])}</tspan>'
            '</text></g>'
        )

    # Title
    spans = f'<tspan fill="{t["accent"]}">  ·  </tspan>'.join(escape(l) for l in LANGS_LINE)
    out += [
        f'<text x="{cx}" y="214" text-anchor="middle" font-family="{SANS}" font-size="132" '
        f'font-weight="700" letter-spacing="-5" fill="{t["text"]}">Kwick<tspan fill="{t["accent"]}">.</tspan></text>',
        f'<text x="{cx}" y="264" text-anchor="middle" font-family="{SANS}" font-size="23" '
        f'fill="{t["muted"]}">{escape(TAGLINE)}</text>',
        f'<text x="{cx}" y="300" text-anchor="middle" font-family="{MONO}" font-size="13" '
        f'letter-spacing="1.6" fill="{t["faint"]}" xml:space="preserve">{spans}</text>',
    ]

    # Dock
    n, size, gap, pad = len(PROJECTS), 56, 14, 12
    dw = n * size + (n - 1) * gap + 2 * pad
    dh = size + 2 * pad - 2
    dx, dy = cx - dw / 2, 336
    out.append(f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" rx="24" fill="{t["dock"]}" '
               f'stroke="{t["dock_border"]}" filter="url(#dockshadow)"/>')
    for i, p in enumerate(PROJECTS):
        ix, iy, s = dx + pad + i * (size + gap), dy + pad - 2, slot_start(i)
        bounce = [(0, "0 0", LINEAR), (s, "0 0", LINEAR), (s + 0.24, "0 -22", EASE),
                  (s + 0.48, "0 0", EASE_IN), (s + 0.66, "0 -9", EASE), (s + 0.84, "0 0", EASE_IN),
                  (LOOP, "0 0", LINEAR)]
        out.append(f'<g transform="translate({ix} {iy})"><g>'
                   + animate("transform", bounce, LOOP, kind="transform", extra='type="translate"')
                   + ICONS[p["id"]] + '</g></g>')
        dot = [(0, 0, LINEAR), (s, 0, LINEAR), (s + 0.2, 1, EASE),
               (s + SLOT - 0.7, 1, LINEAR), (s + SLOT - 0.4, 0, EASE), (LOOP, 0, LINEAR)]
        dcx = ix + size / 2
        out.append(f'<circle cx="{dcx}" cy="{dy + dh - 5}" r="2" fill="{t["faint"]}"/>')
        out.append(f'<circle cx="{dcx}" cy="{dy + dh - 5}" r="2.2" fill="{t["accent"]}" opacity="0">'
                   + animate("opacity", dot, LOOP) + '</circle>')

    out += ['</g>',
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="21.5" fill="none" stroke="{t["border"]}"/>',
            '</svg>']
    return "\n".join(out)


# --------------------------------------------------------------------------
# Project cards
# --------------------------------------------------------------------------
CW, CH = 420, 142


def wrap(text, width):
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}" if line else word
    return lines + [line]


def card(p, theme):
    t = THEMES[theme]
    lines = wrap(p["desc"], 50)
    assert len(lines) <= 2, f"description too long for {p['id']}: {lines}"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" '
        f'role="img" aria-label="{escape(p["name"])}: {escape(p["desc"])}">',
        f'<rect x="0.5" y="0.5" width="{CW - 1}" height="{CH - 1}" rx="16" fill="{t["surface"]}" stroke="{t["border"]}"/>',
        f'<g transform="translate(22 22) scale({44 / 56:.4f})">{ICONS[p["id"]]}</g>',
        f'<text x="80" y="41" font-family="{SANS}" font-size="19" font-weight="650" fill="{t["text"]}">{escape(p["name"])}</text>',
        f'<circle cx="84" cy="57" r="4" fill="{LANG_COLORS[p["lang"]]}"/>',
        f'<text x="94" y="61" font-family="{MONO}" font-size="11.5" fill="{t["faint"]}">{escape(p["lang"])}</text>',
        f'<path d="M392 37 L401 28 M394 28 H401 V35" fill="none" stroke="{t["muted"]}" '
        f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
    ]
    for k, line in enumerate(lines):
        out.append(f'<text x="22" y="{98 + k * 21}" font-family="{SANS}" font-size="14.5" '
                   f'fill="{t["muted"]}">{escape(line)}</text>')
    out.append('</svg>')
    return "\n".join(out)


# --------------------------------------------------------------------------
# Stack
# --------------------------------------------------------------------------
SW = 860


def stack(theme):
    t = THEMES[theme]
    row_h, top, left = 42, 26, 150
    h = top * 2 + len(STACK) * row_h - 12
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{h}" viewBox="0 0 {SW} {h}" '
        f'role="img" aria-label="Stack: ' + escape(", ".join(i for _, items in STACK for i in items)) + '">',
        f'<rect x="0.5" y="0.5" width="{SW - 1}" height="{h - 1}" rx="18" fill="{t["surface"]}" stroke="{t["border"]}"/>',
    ]
    for r, (label, items) in enumerate(STACK):
        y = top + r * row_h
        out.append(f'<text x="26" y="{y + 18}" font-family="{MONO}" font-size="11.5" letter-spacing="1.4" '
                   f'fill="{t["faint"]}">{escape(label.upper())}</text>')
        x = left
        for item in items:
            dot = item in LANG_COLORS
            w = len(item) * 7.6 + 26 + (12 if dot else 0)
            assert x + w <= SW - 24, f"stack row '{label}' is too long"
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" rx="14" '
                       f'fill="{t["pill"]}" stroke="{t["border"]}"/>')
            tx = x + 13
            if dot:
                out.append(f'<circle cx="{x + 15:.1f}" cy="{y + 14}" r="4" fill="{LANG_COLORS[item]}"/>')
                tx += 12
            out.append(f'<text x="{tx:.1f}" y="{y + 18.5}" font-family="{MONO}" font-size="12.5" '
                       f'fill="{t["text"]}">{escape(item)}</text>')
            x += w + 8
    out.append('</svg>')
    return "\n".join(out)


def main():
    cards_dir = ASSETS / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)
    for old in cards_dir.glob("*.svg"):
        old.unlink()
    for theme in THEMES:
        (ASSETS / f"header-{theme}.svg").write_text(header(theme), encoding="utf-8")
        (ASSETS / f"stack-{theme}.svg").write_text(stack(theme), encoding="utf-8")
        for p in PROJECTS:
            (cards_dir / f"{p['id']}-{theme}.svg").write_text(card(p, theme), encoding="utf-8")
    print(f"OK: assets written to {ASSETS.relative_to(ROOT)}/ (header loop {LOOP}s)")


if __name__ == "__main__":
    main()
