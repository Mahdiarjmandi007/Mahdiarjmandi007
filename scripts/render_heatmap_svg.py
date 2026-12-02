"""Render data/contributions.json as a 53x7 forge-coloured heatmap card.

A tiny pixel buddy walks from one active day to the next, one cell at a time.
The sprite is pure SVG (no external assets) and freezes on the first active
cell when the renderer does not run SMIL.

    python scripts/render_heatmap_svg.py
    STATIC=1 python scripts/render_heatmap_svg.py   # frozen frame
"""

import json
import os
from datetime import date, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

PALETTE = ["#161b22", "#3a2213", "#6e3a15", "#b85c1c", "#f0883e"]
BG = "#0d1117"
BAR = "#161b22"
STROKE = "#242c36"
TEXT = "#c9d1d9"
DIM = "#8b949e"
KEY = "#f0883e"
MINT = "#7ee787"
BLUE = "#79c0ff"
BUDDY_YELLOW = "#f7d02c"

CELL = 12
GAP = 3
PITCH = CELL + GAP
PAD_L = 48
PAD_R = 20
BAR_H = 38
MONTH_Y = 92
GRID_T = 102
GRID_H = 7 * PITCH - GAP

W = 860
H = 304

MONO = (
    "ui-monospace, SFMono-Regular, Menlo, Consolas, "
    "&quot;DejaVu Sans Mono&quot;, monospace"
)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = {1: "Mon", 3: "Wed", 5: "Fri"}

# A 16x16 Pikachu-inspired pixel buddy, drawn from scratch.
BUDDY_SCALE = 2.0
BUDDY = [
    ".KK......KK.....",
    ".KKK....KKK.....",
    ".KYK....KYK.....",
    ".KYYK..KYYK.....",
    "..YYYYYYYYYY....",
    ".YYYYYYYYYYYY...",
    ".YYYYYYYYYYYYYY.",
    ".YYWYYYYYYWYYYY.",
    ".YYKYYYYYYKYYYY.",
    ".YRYYYYYYYRYYYY.",
    "..YYYYBBYYYY....",
    "..YYYYYYYYYY....",
    "...YYYYYYYY.....",
    "...YYY..YYY.....",
    "..YYYY..YYYY....",
    "..YYY....YYY....",
]
BUDDY_COLORS = {
    "Y": "#f7d02c",
    "K": "#2b2b2b",
    "W": "#ffffff",
    "R": "#e74c3c",
    "B": "#8b5a2b",
}


def load_stats() -> dict:
    path = ROOT / "data" / "stats.json"
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            pass
    return {"public_repos": 6, "stars": 5, "followers": 17}


def streaks(days: list[dict]) -> tuple[int, int, int]:
    longest = run = 0
    for day in days:
        if day["count"] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    index = len(days) - 1
    if index >= 0 and days[index]["count"] == 0:
        if days[index]["date"] == date.today().isoformat():
            index -= 1
        else:
            return 0, longest, sum(1 for day in days if day["count"] > 0)

    current = 0
    while index >= 0 and days[index]["count"] > 0:
        current += 1
        index -= 1
    return current, longest, sum(1 for day in days if day["count"] > 0)


def sprite_defs() -> str:
    rects = []
    size = BUDDY_SCALE
    for row_index, row in enumerate(BUDDY):
        for col_index, pixel in enumerate(row):
            color = BUDDY_COLORS.get(pixel)
            if color:
                rects.append(
                    f'<rect x="{col_index * size:.2f}" y="{row_index * size:.2f}" '
                    f'width="{size + 0.05:.2f}" height="{size + 0.05:.2f}" fill="{color}"/>'
                )
    return f'<g id="buddy-sprite" shape-rendering="crispEdges">{"".join(rects)}</g>'


def buddy_body(animated: bool) -> str:
    sprite_size = 16 * BUDDY_SCALE
    bob_class = ' class="buddy-bob"' if animated else ""
    return (
        '<ellipse cx="0" cy="21" rx="12" ry="3.5" fill="#000" opacity=".35"/>'
        '<circle cx="0" cy="6" r="16" fill="url(#buddyGlow)"/>'
        f'<g transform="translate({-sprite_size / 2:.2f},{22 - sprite_size:.2f})">'
        f'<g{bob_class}><use href="#buddy-sprite"/></g></g>'
    )


def buddy_static(cell: tuple[float, float], hidden: bool = False) -> str:
    x, y = cell
    style = ' style="display:none"' if hidden else ""
    return (
        f'<g class="buddy-static"{style} transform="translate({x:.1f},{y:.1f})">'
        f"{buddy_body(False)}</g>"
    )


def buddy_walk(cells: list[tuple[float, float]]) -> str:
    """Animate the buddy from active cell to active cell, pausing on each."""
    count = len(cells)
    if count < 2:
        return buddy_static(cells[0]) if cells else ""

    hold = max(0.055, (15.0 - (count - 1) * 0.09) / count)
    move = 0.09
    total = count * hold + (count - 1) * move

    values = [cells[0]]
    key_times = [0.0]
    elapsed = 0.0
    for index, cell in enumerate(cells):
        elapsed += hold
        key_times.append(elapsed / total)
        values.append(cell)
        if index < count - 1:
            elapsed += move
            key_times.append(elapsed / total)
            values.append(cells[index + 1])

    key_times[-1] = 1.0
    value_string = ";".join(f"{x:.1f},{y:.1f}" for x, y in values)
    time_string = ";".join(f"{value:.5f}" for value in key_times)
    x0, y0 = cells[0]

    return (
        f'<g class="buddy" transform="translate({x0:.1f},{y0:.1f})">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="{value_string}" keyTimes="{time_string}" '
        f'dur="{total:.2f}s" begin="2.4s" repeatCount="indefinite" calcMode="linear"/>'
        f"{buddy_body(True)}</g>"
        f"{buddy_static(cells[0], hidden=True)}"
    )


def build(payload: dict, stats: dict, static: bool) -> str:
    days = payload["days"]
    first = date.fromisoformat(days[0]["date"])
    last = date.fromisoformat(days[-1]["date"])
    origin = first - timedelta(days=(first.weekday() + 1) % 7)
    weeks = max(((last - origin).days // 7) + 1, 53)

    grid_w = weeks * PITCH - GAP
    assert PAD_L + grid_w + PAD_R == W, (weeks, PAD_L + grid_w + PAD_R)

    current, longest, active = streaks(days)

    parts = [
        f'<rect width="{W}" height="{H}" rx="10" fill="{BG}"/>',
        f'<path d="M0 10a10 10 0 0 1 10-10h{W - 20}a10 10 0 0 1 10 10v28H0z" fill="{BAR}"/>',
        f'<line x1="0" y1="{BAR_H}" x2="{W}" y2="{BAR_H}" stroke="{STROKE}"/>',
        '<circle cx="24" cy="19" r="6" fill="#ff5f56"/>',
        '<circle cx="46" cy="19" r="6" fill="#ffbd2e"/>',
        '<circle cx="68" cy="19" r="6" fill="#27c93f"/>',
        f'<text x="{W / 2}" y="24" text-anchor="middle" font-size="13" fill="{DIM}">'
        f'{escape(payload["username"])}@github: ~ — ./contributions.sh</text>',
        f'<text x="{W - 24}" y="24" text-anchor="end" font-size="10" fill="{DIM}" letter-spacing="1">12 MONTHS</text>',
        f'<text x="30" y="66" font-size="12.5" fill="{DIM}">'
        f'<tspan font-size="17" font-weight="700" fill="{KEY}">{payload["total"]:,}</tspan>'
        f' contributions in the last year</text>',
    ]

    lx = W - 24 - (30 + 5 * 17 + 26)
    parts.append(f'<text x="{lx}" y="65" font-size="10" fill="{DIM}">Less</text>')
    for i, color in enumerate(PALETTE):
        parts.append(
            f'<rect x="{lx + 30 + i * 17}" y="54" width="{CELL}" height="{CELL}" rx="2.5" '
            f'fill="{color}" stroke="{STROKE}" stroke-width=".5"/>'
        )
    parts.append(
        f'<text x="{lx + 30 + 5 * 17 + 4}" y="65" font-size="10" fill="{DIM}">More</text>'
    )

    for row, label in WEEKDAYS.items():
        parts.append(
            f'<text x="{PAD_L - 8}" y="{GRID_T + row * PITCH + CELL - 2}" text-anchor="end" '
            f'font-size="9.5" fill="{DIM}">{label}</text>'
        )

    # Label each month at the week that contains its first day. A partial first
    # month (< 8 days) is skipped so the first label is not squeezed at the edge.
    label_year, label_month = first.year, first.month
    if first.day > 7:
        label_month += 1
        if label_month == 13:
            label_year, label_month = label_year + 1, 1
    while True:
        month_start = date(label_year, label_month, 1)
        if month_start > last:
            break
        day = max(month_start, first)
        week = (day - origin).days // 7
        parts.append(
            f'<text x="{PAD_L + week * PITCH}" y="{MONTH_Y}" font-size="9.5" '
            f'fill="{DIM}">{MONTHS[label_month - 1]}</text>'
        )
        label_month += 1
        if label_month == 13:
            label_year, label_month = label_year + 1, 1

    active_cells: list[tuple[float, float]] = []
    for entry in days:
        day = date.fromisoformat(entry["date"])
        week = (day - origin).days // 7
        row = (day.weekday() + 1) % 7
        level = max(0, min(4, entry["level"]))
        x = PAD_L + week * PITCH
        y = GRID_T + row * PITCH
        delay = "" if static else f' style="animation-delay:{week * 0.012 + row * 0.03:.3f}s"'
        cls = "" if static else ' class="c"'
        plural = "" if entry["count"] == 1 else "s"
        parts.append(
            f'<rect{cls}{delay} x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" '
            f'fill="{PALETTE[level]}" stroke="{STROKE}" stroke-width=".5">'
            f'<title>{entry["count"]} contribution{plural} on {entry["date"]}</title></rect>'
        )
        if entry["count"] > 0:
            active_cells.append((x + CELL / 2, y + CELL / 2))

    if active_cells:
        parts.append(
            f'<text x="330" y="66" font-size="10" fill="{DIM}">· '
            f'<tspan fill="{BUDDY_YELLOW}">pixel buddy</tspan> walks your active days</text>'
        )
        if static:
            parts.append(buddy_static(active_cells[0]))
        else:
            parts.append(buddy_walk(active_cells))

    parts.append(f'<line x1="30" y1="222" x2="{W - 30}" y2="222" stroke="{STROKE}"/>')

    day_label = lambda n: f"{n} day" if n == 1 else f"{n} days"
    blocks = [
        ("CURRENT STREAK", day_label(current), MINT if current else DIM),
        ("LONGEST STREAK", day_label(longest), MINT),
        ("ACTIVE DAYS", str(active), BLUE),
        ("FOLLOWERS", str(stats.get("followers", 0)), TEXT),
        ("PUBLIC REPOS", str(stats.get("public_repos", 0)), TEXT),
        ("STARS", str(stats.get("stars", 0)), KEY),
    ]
    for i, (label, value, color) in enumerate(blocks):
        x = 30 + i * 136
        if i:
            parts.append(f'<line x1="{x - 16}" y1="236" x2="{x - 16}" y2="272" stroke="{STROKE}"/>')
        parts.append(
            f'<text x="{x}" y="243" font-size="8.5" letter-spacing=".9" fill="{DIM}">{label}</text>'
        )
        parts.append(
            f'<text x="{x}" y="267" font-size="17" font-weight="700" fill="{color}">{escape(value)}</text>'
        )

    start_label = f"{MONTHS[first.month - 1]} {first.day}, {first.year}"
    end_label = f"{MONTHS[last.month - 1]} {last.day}, {last.year}"
    parts.append(
        f'<text x="30" y="292" font-size="9.5" fill="{DIM}">'
        f'last 12 months · {start_label} → {end_label}</text>'
    )
    parts.append(
        f'<text x="{W - 24}" y="292" text-anchor="end" font-size="9.5" fill="{DIM}">'
        f'auto-refreshed daily · github actions</text>'
    )

    style = "" if static else (
        "<style>"
        "@keyframes rise{from{opacity:0;transform:translateY(-7px)}to{opacity:1;transform:translateY(0)}}"
        ".c{animation:rise .44s ease-out both}"
        "@keyframes buddyHop{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}"
        ".buddy-bob{animation:buddyHop .5s ease-in-out infinite}"
        "@media (prefers-reduced-motion:reduce){.c{animation:none}.buddy{display:none}"
        ".buddy-static{display:inline!important}.buddy-bob{animation:none}}"
        "</style>"
    )

    defs = (
        '<defs>'
        '<radialGradient id="buddyGlow">'
        f'<stop stop-color="{BUDDY_YELLOW}" stop-opacity=".20"/>'
        '<stop offset="1" stop-color="#f7d02c" stop-opacity="0"/>'
        '</radialGradient>'
        f"{sprite_defs()}"
        '</defs>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="{payload["total"]} GitHub contributions in the last year">'
        f"{defs}{style}"
        f'<g font-family="{MONO}">{"".join(parts)}</g></svg>'
    )


def main() -> int:
    src = ROOT / "data" / "contributions.json"
    if not src.exists():
        raise SystemExit("data/contributions.json missing — run fetch_contributions.py first")
    payload = json.loads(src.read_text(encoding="utf-8"))
    stats = load_stats()
    dst = ASSETS / "contrib-heatmap.svg"
    ASSETS.mkdir(parents=True, exist_ok=True)
    dst.write_text(build(payload, stats, os.environ.get("STATIC") == "1"), encoding="utf-8")
    print(f"wrote {dst} ({dst.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
