"""Build assets/info-card.svg: a neofetch-style profile card.

Left column tells the story, right column is a tiny Rust-ish code block.
GitHub numbers are read from data/stats.json when available.

    python scripts/fetch_stats.py
    python scripts/make_info_card.py
"""

import json
import os
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

W, H = 860, 404

BG = "#0d1117"
PANEL = "#0a1117"
BAR = "#161b22"
STROKE = "#1f2d3a"
TEXT = "#c9d1d9"
DIM = "#8b949e"
GREEN = "#3fb950"
MINT = "#7ee787"
BLUE = "#79c0ff"
RUST = "#f0883e"
YELLOW = "#ffd166"
PURPLE = "#d2a8ff"
RED = "#ff7b72"
LIGHT_BLUE = "#a5d6ff"

MONO = (
    "ui-monospace, SFMono-Regular, Menlo, Consolas, "
    "&quot;DejaVu Sans Mono&quot;, monospace"
)

USER = "mahdi"
HOST = "github"
ROWS = [
    ("Now", "Backend developer @ Arka — writing Rust services"),
    ("Role", "CS student @ University of Tabriz · ICPC team #2"),
    ("Stack", "Rust · C/C++ · Python · SQLite · Linux"),
    ("Systems", "Unix domain sockets · data layers · performance"),
    ("Focus", "backend services · systems programming · fast tools"),
    ("Learning", "database internals · networking · algorithms"),
    ("Reach", "portfolioo-beryl-rho.vercel.app · @daedaluus"),
    ("Status", "building, learning, shipping"),
]

CODE = [
    f'<tspan fill="{RED}">struct</tspan> <tspan fill="{PURPLE}">Developer</tspan> {{',
    f'  name: <tspan fill="{LIGHT_BLUE}">"Mahdi Arjmandi"</tspan>,',
    f'  role: <tspan fill="{LIGHT_BLUE}">"Backend @ Arka"</tspan>,',
    f'  uni:  <tspan fill="{LIGHT_BLUE}">"Univ. of Tabriz"</tspan>,',
    f'  semester: <tspan fill="{BLUE}">5</tspan>,',
    f'  stack: [<tspan fill="{LIGHT_BLUE}">"Rust"</tspan>, <tspan fill="{LIGHT_BLUE}">"C/C++"</tspan>],',
    f'  loves: <tspan fill="{LIGHT_BLUE}">"systems"</tspan>,',
    "}",
    "",
    f'<tspan fill="{DIM}">// compiles without warnings</tspan>',
]

SWATCH = [BLUE, GREEN, RUST, MINT, YELLOW, PURPLE, TEXT, "#21262d"]


def load_stats() -> dict:
    path = ROOT / "data" / "stats.json"
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return {
                "repos": data.get("public_repos", 0),
                "stars": data.get("stars", 0),
                "followers": data.get("followers", 0),
            }
        except (ValueError, OSError):
            pass
    return {"repos": 6, "stars": 5, "followers": 17}


def build() -> str:
    static = os.environ.get("STATIC") == "1"
    stats = load_stats()
    key_w = max(len(key) for key, _ in ROWS) + 2

    parts = [
        f'<rect width="{W}" height="{H}" rx="10" fill="{BG}"/>',
        f'<path d="M0 10a10 10 0 0 1 10-10h{W - 20}a10 10 0 0 1 10 10v28H0z" fill="{BAR}"/>',
        f'<line x1="0" y1="38" x2="{W}" y2="38" stroke="{STROKE}"/>',
        '<circle cx="24" cy="19" r="6" fill="#ff5f56"/>',
        '<circle cx="46" cy="19" r="6" fill="#ffbd2e"/>',
        '<circle cx="68" cy="19" r="6" fill="#27c93f"/>',
        f'<text x="{W / 2}" y="24" text-anchor="middle" font-size="13" fill="{DIM}">'
        f'{USER}@{HOST}: ~ — whoami --verbose</text>',
        f'<text x="{W - 24}" y="24" text-anchor="end" font-size="10" fill="{DIM}" letter-spacing="1">NEOFETCH</text>',
        f'<text x="30" y="84" font-size="15" font-weight="700" fill="{GREEN}">{USER}@{HOST}</text>',
        f'<text x="30" y="104" font-size="13" fill="{DIM}">{"-" * (len(USER) + len(HOST) + 1)}</text>',
    ]

    y = 130
    for i, (key, value) in enumerate(ROWS):
        label = f"{key}:".ljust(key_w)
        delay = "" if static else f' style="animation-delay:{0.15 + i * 0.07:.2f}s"'
        cls = "" if static else ' class="ln"'
        color = MINT if key == "Status" else TEXT
        parts.append(
            f'<text{cls}{delay} x="30" y="{y}" xml:space="preserve">'
            f'<tspan fill="{GREEN}" font-weight="700">{escape(label)}</tspan>'
            f'<tspan fill="{color}">{escape(value)}</tspan></text>'
        )
        y += 24

    parts.append(
        f'<text x="30" y="322" font-size="11" fill="{DIM}">'
        f'<tspan fill="{BLUE}">github.com/Mahdiarjmandi007</tspan>'
        f'   {stats["repos"]} repos · {stats["stars"]} stars · {stats["followers"]} followers</text>'
    )
    parts.append(f'<line x1="30" y1="342" x2="554" y2="342" stroke="{STROKE}"/>')
    for i, color in enumerate(SWATCH):
        parts.append(
            f'<rect x="{30 + i * 26}" y="360" width="20" height="20" rx="4" '
            f'fill="{color}" stroke="{STROKE}"/>'
        )
    parts.append(
        f'<text x="554" y="375" text-anchor="end" font-size="11" fill="{BLUE}">./whoami --verbose</text>'
    )

    parts.append(
        f'<circle cx="810" cy="190" r="180" fill="url(#glow)" clip-path="url(#cardClip)"/>'
    )
    parts.append(
        f'<rect x="584" y="60" width="246" height="318" rx="11" fill="{PANEL}" stroke="{STROKE}"/>'
    )
    parts.append(
        f'<text x="600" y="82" font-size="10" font-weight="700" letter-spacing="1.2" fill="{RUST}">DEVELOPER.RS</text>'
    )
    parts.append(
        f'<text x="814" y="82" text-anchor="end" font-size="9.5" fill="{DIM}">rustc</text>'
    )
    parts.append(f'<line x1="600" y1="93" x2="814" y2="93" stroke="{STROKE}"/>')

    code_y = 116
    for i, line in enumerate(CODE):
        if not line:
            code_y += 18
            continue
        delay = "" if static else f' style="animation-delay:{0.2 + i * 0.055:.2f}s"'
        cls = "" if static else ' class="ln"'
        parts.append(
            f'<text{cls}{delay} x="600" y="{code_y}" font-size="10.5" '
            f'fill="{TEXT}" xml:space="preserve">{line}</text>'
        )
        code_y += 20

    parts.append(f'<line x1="600" y1="340" x2="814" y2="340" stroke="{STROKE}"/>')
    parts.append(
        f'<circle cx="605" cy="358" r="3" fill="{GREEN}"/>'
        f'<text x="616" y="362" font-size="10" fill="{GREEN}">compiles cleanly</text>'
        f'<text x="814" y="362" text-anchor="end" font-size="9" fill="{DIM}">v5.0</text>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Mahdi Arjmandi — backend developer profile">
<defs>
  <radialGradient id="glow"><stop stop-color="{RUST}" stop-opacity=".12"/><stop offset="1" stop-color="{RUST}" stop-opacity="0"/></radialGradient>
  <clipPath id="cardClip"><rect width="{W}" height="{H}" rx="10"/></clipPath>
  <style>
    @keyframes in {{ from {{ opacity: 0; transform: translateX(-14px); }} to {{ opacity: 1; transform: translateX(0); }} }}
    .ln {{ animation: in .42s ease-out both; }}
    @media (prefers-reduced-motion: reduce) {{ .ln {{ animation: none; }} }}
  </style>
</defs>
<g font-family="{MONO}">
{''.join(parts)}
</g>
</svg>'''


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    dst = ASSETS / "info-card.svg"
    dst.write_text(build(), encoding="utf-8")
    print(f"wrote {dst} ({dst.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
