"""Render data/contributions.json as a 53x7 forge-coloured heatmap card.

Morty's head walks from one active day to the next, one cell at a time. Rick
waits in the emptiest stretch of the grid, slides in from that side, and waves
a hand with the famous one-finger salute. Everything is pure SVG.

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
MORTY_GLOW = "#f7d02c"
MORTY_SKIN = "#f2c9a0"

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

# 16x16 Morty head, drawn from scratch.
MORTY_SCALE = 2.0
MORTY = [
    "....HHHHHHHH....",
    "...HHHHHHHHHH...",
    "..HHHHHHHHHHHH..",
    "..HHHFFFFFFHHH..",
    "..HFDDDFFFFDDDH.",
    "..HFWWWFFFFWWWH.",
    "..HFWKWFFFFWKWH.",
    "..HFWWWFFFFWWWH.",
    "..HFFFFSSFFFFH..",
    "..HFFFFFFFFFFH..",
    "..HFFFMMMMFFFH..",
    "..HHFFFFFFFFHH..",
    "....FFFFFFFF....",
    "...YYYYYYYYYY...",
    "..YYYYYYYYYYYY..",
    "..YYYYYYYYYYYY..",
]
MORTY_COLORS = {
    "H": "#6b4a2b",
    "D": "#4a3220",
    "F": MORTY_SKIN,
    "S": "#d9a77d",
    "W": "#ffffff",
    "K": "#2b2b2b",
    "M": "#8b5a2b",
    "Y": "#f7d02c",
}

# 16x24 Rick, drawn from scratch. The raised arm is a separate group so it can
# wave; the middle finger is the long skin pixel at the top right.
RICK_SCALE = 2.75
RICK_W = 18 * RICK_SCALE
RICK_H = 24 * RICK_SCALE
RICK_BODY_CORE = [
    "..H..H...H..H...",
    "..HHHHHHHHHHH...",
    "..HHHHHHHHHH....",
    "..HHHHHHHHHH....",
    "..HSSSSSSSSH....",
    "..HSSSSSSSSH....",
    "..HSKKSSKKSH....",
    "..HSKKSSKKSH....",
    "..HSSSSSSSSH....",
    "...SSSMMSSS.....",
    "....SSSSSS......",
    "...WWWWWWWW.....",
    "..WWWBBBBWWW....",
    "..WWWBBBBWWW....",
    "..WWWBBBBWWW....",
    "..WWWWWWWWWW....",
    "..WWWWWWWWWW....",
    "..WWWWWWWWWW....",
    "...WWWWWWWW.....",
    "...PPP..PPP.....",
    "...PPP..PPP.....",
    "...PPP..PPP.....",
    "..SSS....SSS....",
    "................",
]
# Shift the body two columns right so both raised arms fit on the 18-wide canvas.
RICK_BODY = [".." + row for row in RICK_BODY_CORE]
RICK_ARM_RIGHT = [
    (14, 12, 2, 2, "W"),
    (15, 10, 2, 2, "W"),
    (16, 8, 2, 2, "W"),
    (16, 4, 2, 4, "S"),
    (17, 1, 1, 4, "S"),
]
RICK_ARM_LEFT = [(18 - x - w, y, w, h, color) for x, y, w, h, color in RICK_ARM_RIGHT]
RICK_COLORS = {
    "H": "#8fb3cc",
    "S": MORTY_SKIN,
    "W": "#e6edf3",
    "B": "#79c0ff",
    "P": "#8b5a2b",
    "K": "#2b2b2b",
    "M": "#8b5a2b",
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


def pixel_rects(pixels: list[str], colors: dict, scale: float) -> str:
    rects = []
    for row_index, row in enumerate(pixels):
        for col_index, pixel in enumerate(row):
            color = colors.get(pixel)
            if color:
                rects.append(
                    f'<rect x="{col_index * scale:.2f}" y="{row_index * scale:.2f}" '
                    f'width="{scale + 0.05:.2f}" height="{scale + 0.05:.2f}" fill="{color}"/>'
                )
    return "".join(rects)


def morty_defs() -> str:
    return (
        '<g id="morty-sprite" shape-rendering="crispEdges">'
        f"{pixel_rects(MORTY, MORTY_COLORS, MORTY_SCALE)}</g>"
    )


def morty_body(animated: bool) -> str:
    sprite_size = 16 * MORTY_SCALE
    bob_class = ' class="morty-bob"' if animated else ""
    return (
        '<ellipse cx="0" cy="21" rx="12" ry="3.5" fill="#000" opacity=".35"/>'
        '<circle cx="0" cy="6" r="16" fill="url(#mortyGlow)"/>'
        f'<g transform="translate({-sprite_size / 2:.2f},{22 - sprite_size:.2f})">'
        f'<g{bob_class}><use href="#morty-sprite"/></g></g>'
    )


def morty_static(cell: tuple[float, float], hidden: bool = False) -> str:
    x, y = cell
    style = ' style="display:none"' if hidden else ""
    return (
        f'<g class="morty-static"{style} transform="translate({x:.1f},{y:.1f})">'
        f"{morty_body(False)}</g>"
    )


def morty_walk(cells: list[tuple[float, float]]) -> str:
    """Move Morty's head from active day to active day, pausing on each."""
    count = len(cells)
    if count < 2:
        return morty_static(cells[0]) if cells else ""

    hold = max(0.09, (26.0 - (count - 1) * 0.09) / count)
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
        f'<g class="morty" transform="translate({x0:.1f},{y0:.1f})">'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="{value_string}" keyTimes="{time_string}" '
        f'dur="{total:.2f}s" begin="2.4s" repeatCount="indefinite" calcMode="linear"/>'
        f"{morty_body(True)}</g>"
        f"{morty_static(cells[0], hidden=True)}"
    )


def rick_defs() -> str:
    body = pixel_rects(RICK_BODY, RICK_COLORS, RICK_SCALE)
    return f'<g id="rick-body" shape-rendering="crispEdges">{body}</g>'


def rick_arms(animated: bool) -> str:
    def arm_group(rects, pivot_x, pivot_y, angle):
        arm = "".join(
            f'<rect x="{x * RICK_SCALE:.2f}" y="{y * RICK_SCALE:.2f}" '
            f'width="{w * RICK_SCALE:.2f}" height="{h * RICK_SCALE:.2f}" '
            f'fill="{RICK_COLORS[color]}"/>'
            for x, y, w, h, color in rects
        )
        wave = (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'values="0 {pivot_x:.2f} {pivot_y:.2f};{angle} {pivot_x:.2f} {pivot_y:.2f};'
            f'0 {pivot_x:.2f} {pivot_y:.2f}" dur="1.6s" begin="3.4s" '
            f'repeatCount="indefinite"/>'
            if animated
            else ""
        )
        return f'<g class="rick-hand">{wave}{arm}</g>'

    left = arm_group(RICK_ARM_LEFT, 4 * RICK_SCALE, 13 * RICK_SCALE, 7)
    right = arm_group(RICK_ARM_RIGHT, 14 * RICK_SCALE, 13 * RICK_SCALE, -7)
    return left + right


def plan_rick(weeks: int, active_weeks: set[int]) -> dict | None:
    """Place Rick in the longest stretch of weeks with no contributions."""
    runs: list[tuple[int, int]] = []
    start = None
    for week in range(weeks):
        if week not in active_weeks:
            if start is None:
                start = week
        elif start is not None:
            runs.append((start, week - 1))
            start = None
    if start is not None:
        runs.append((start, weeks - 1))

    if not runs:
        return None
    start, end = max(runs, key=lambda run: run[1] - run[0] + 1)
    if end - start + 1 < 4:
        return None

    week = start + (end - start) // 2
    center_x = PAD_L + week * PITCH + CELL / 2
    x = round(center_x - RICK_W / 2)
    y = round(GRID_T + GRID_H - RICK_H)
    bubble_w, bubble_h = 140, 26
    bubble_x = round(min(max(center_x - bubble_w / 2, 52), W - 24 - bubble_w))
    bubble_y = GRID_T
    tail_x = round(min(max(center_x, bubble_x + 16), bubble_x + bubble_w - 16))
    return {
        "x": x,
        "y": y,
        "from_x": -80 if center_x < W / 2 else W + 80,
        "bubble_x": bubble_x,
        "bubble_y": bubble_y,
        "bubble_w": bubble_w,
        "bubble_h": bubble_h,
        "tail_x": tail_x,
    }


def rick_markup(plan: dict, animated: bool) -> str:
    x, y = plan["x"], plan["y"]
    bx, by = plan["bubble_x"], plan["bubble_y"]
    tx = plan["tail_x"]
    return (
        f'<g class="rick" transform="translate({x},{y})">'
        f'<ellipse cx="{RICK_W / 2:.2f}" cy="{RICK_H - 1:.2f}" '
        f'rx="{RICK_W / 2 - 2:.2f}" ry="{RICK_SCALE * 1.75:.2f}" '
        'fill="#000" opacity=".35"/>'
        f'<use href="#rick-body"/>{rick_arms(animated)}</g>'
        '<g class="rick-bubble">'
        f'<rect x="{bx}" y="{by}" width="{plan["bubble_w"]}" height="{plan["bubble_h"]}" '
        f'rx="8" fill="{MORTY_GLOW}" stroke="#b8860b"/>'
        f'<path d="M {tx - 7} {by + plan["bubble_h"]} L {tx + 7} {by + plan["bubble_h"]} '
        f'L {tx} {by + plan["bubble_h"] + 10} Z" fill="{MORTY_GLOW}"/>'
        f'<text x="{bx + plan["bubble_w"] / 2}" y="{by + 17}" text-anchor="middle" '
        f'font-size="9" font-weight="700" fill="#0d1117">Wubba lubba dub dub!</text>'
        "</g>"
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
    active_weeks: set[int] = set()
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
            active_weeks.add(week)

    rick = plan_rick(weeks, active_weeks)

    if active_cells:
        parts.append(
            f'<text x="330" y="66" font-size="10" fill="{DIM}">· '
            f'<tspan fill="{MORTY_SKIN}">Morty\'s head</tspan> checks your active days</text>'
        )
        if static:
            parts.append(morty_static(active_cells[0]))
        else:
            parts.append(morty_walk(active_cells))

    if rick:
        parts.append(rick_markup(rick, not static))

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

    style_parts = []
    if not static:
        style_parts.extend([
            "@keyframes rise{from{opacity:.35;transform:translateY(-7px)}to{opacity:1;transform:translateY(0)}}",
            ".c{animation:rise .44s ease-out both}",
            "@keyframes mortyHop{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}",
            ".morty-bob{animation:mortyHop .7s ease-in-out infinite}",
        ])
        if rick:
            style_parts.extend([
                f"@keyframes rickIn{{from{{transform:translate({rick['from_x']}px,{rick['y']}px);opacity:0}}"
                f"to{{transform:translate({rick['x']}px,{rick['y']}px);opacity:1}}}}",
                ".rick{animation:rickIn 1.8s cubic-bezier(.22,.9,.24,1) 1.2s both}",
                "@keyframes rickBubble{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}",
                ".rick-bubble{animation:rickBubble .45s ease-out 3s both}",
            ])
        style_parts.append(
            "@media (prefers-reduced-motion:reduce){.c{animation:none}.morty{display:none}"
            ".morty-static{display:inline!important}.morty-bob{animation:none}"
            ".rick{animation:none}.rick-bubble{animation:none}}"
        )
    style = f"<style>{''.join(style_parts)}</style>" if style_parts else ""

    defs = (
        '<defs>'
        '<radialGradient id="mortyGlow">'
        f'<stop stop-color="{MORTY_GLOW}" stop-opacity=".20"/>'
        f'<stop offset="1" stop-color="{MORTY_GLOW}" stop-opacity="0"/>'
        '</radialGradient>'
        f"{morty_defs()}"
        f"{rick_defs()}"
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
