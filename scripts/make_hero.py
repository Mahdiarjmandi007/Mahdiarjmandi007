"""Build assets/hero.svg: a terminal-style identity panel.

Left:  the GitHub avatar framed like a pixel CRT.
Right: an animated MAHDI pixel wordmark, role, stack and prompt.

    python scripts/make_hero.py
"""

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
AVATAR = ASSETS / "avatar.jpg"

W, H = 860, 432

BG = "#0d1117"
PANEL = "#0a1117"
SCREEN = "#05090d"
BAR = "#161b22"
STROKE = "#1f2d3a"
TEXT = "#e6edf3"
VAL = "#c9d1d9"
DIM = "#8b949e"
GREEN = "#3fb950"
MINT = "#7ee787"
BLUE = "#79c0ff"
RUST = "#f0883e"
YELLOW = "#ffd166"

MONO = (
    "ui-monospace, SFMono-Regular, Menlo, Consolas, "
    "&quot;DejaVu Sans Mono&quot;, monospace"
)

GLYPHS = {
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
}


def wordmark_rects(word: str, x: float, y: float, pitch: float, pixel: float) -> str:
    rects = []
    for index, letter in enumerate(word):
        gx = x + index * (5 * pitch + 10)
        for row, line in enumerate(GLYPHS[letter]):
            for col, bit in enumerate(line):
                if bit == "1":
                    rects.append(
                        f'<rect x="{gx + col * pitch:.1f}" y="{y + row * pitch:.1f}" '
                        f'width="{pixel:.1f}" height="{pixel:.1f}" rx="1.8"/>'
                    )
    return "".join(rects)


def chip(x: float, y: float, label: str, color: str, bg: str, border: str) -> tuple[str, float]:
    width = len(label) * 6.3 + 20
    return (
        f'<g><rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="23" rx="6" '
        f'fill="{bg}" stroke="{border}"/>'
        f'<text x="{x + width / 2:.1f}" y="{y + 15.5}" text-anchor="middle" '
        f'font-size="10.5" font-weight="700" fill="{color}">{label}</text></g>',
        width,
    )


def build() -> str:
    avatar = base64.b64encode(AVATAR.read_bytes()).decode("ascii")
    word = wordmark_rects("MAHDI", 392, 106, 14, 11)

    chips = ""
    cx = 390.0
    for label, color, bg, border in [
        ("Rust", RUST, "#2a1a10", "#5a3418"),
        ("C/C++", BLUE, "#0e2233", "#1f4b6e"),
        ("Python", YELLOW, "#2a2410", "#5c4a16"),
        ("SQLite", MINT, "#0f2a18", "#1f5a34"),
        ("Linux", VAL, "#1a2028", "#303a45"),
    ]:
        piece, width = chip(cx, 300, label, color, bg, border)
        chips += piece
        cx += width + 8

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Mahdi Arjmandi — Rust backend developer">
<defs>
  <linearGradient id="frame" x1="0" y1="0" x2="1" y2="1">
    <stop stop-color="{BLUE}"/><stop offset=".48" stop-color="{GREEN}"/><stop offset="1" stop-color="{RUST}"/>
  </linearGradient>
  <linearGradient id="word" gradientUnits="userSpaceOnUse" x1="392" y1="106" x2="779" y2="201">
    <stop stop-color="{MINT}"/><stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="{RUST}"/>
  </linearGradient>
  <radialGradient id="blueGlow">
    <stop stop-color="{BLUE}" stop-opacity=".20"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="rustGlow">
    <stop stop-color="{RUST}" stop-opacity=".14"/><stop offset="1" stop-color="{RUST}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="vignette">
    <stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/>
  </radialGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">
    <stop stop-color="{BLUE}" stop-opacity="0"/><stop offset=".5" stop-color="{BLUE}" stop-opacity=".22"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
  </linearGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="1.2" fill="#000" opacity=".42"/>
  </pattern>
  <filter id="blur" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="18"/></filter>
  <clipPath id="avatarClip"><rect x="41" y="100" width="288" height="288" rx="8"/></clipPath>
  <clipPath id="rightClip"><rect x="370" y="64" width="476" height="354" rx="12"/></clipPath>
  <clipPath id="wordClip">{word.replace('<rect ', '<rect fill="#fff" ')}</clipPath>
  <style>
    @keyframes shine {{ 0% {{ transform: translateX(-320px) skewX(-18deg); }} 55%, 100% {{ transform: translateX(660px) skewX(-18deg); }} }}
    @keyframes blink {{ 0%, 48% {{ opacity: 1; }} 49%, 100% {{ opacity: 0; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .25; }} }}
    .shine {{ animation: shine 5.6s cubic-bezier(.4,0,.2,1) infinite; }}
    .cursor {{ animation: blink 1.1s steps(1, end) infinite; }}
    .dot {{ animation: pulse 2.4s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .shine, .cursor, .dot {{ animation: none; }} }}
  </style>
</defs>

<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="13" fill="none" stroke="url(#frame)" opacity=".75"/>

<path d="M0 14A14 14 0 0 1 14 0h{W - 28}a14 14 0 0 1 14 14v38H0z" fill="{BAR}"/>
<line x1="0" y1="52" x2="{W}" y2="52" stroke="{STROKE}"/>
<circle cx="24" cy="26" r="6" fill="#ff5f56"/><circle cx="46" cy="26" r="6" fill="#ffbd2e"/><circle cx="68" cy="26" r="6" fill="#27c93f"/>
<text x="{W / 2}" y="31" text-anchor="middle" font-size="13" fill="{DIM}">mahdi@github: ~ — ./identity.sh</text>
<text x="{W - 24}" y="31" text-anchor="end" font-size="10" fill="{DIM}" letter-spacing="1">BASH</text>

<rect x="14" y="64" width="342" height="354" rx="12" fill="{PANEL}" stroke="{STROKE}"/>
<text x="30" y="86" font-size="10" font-weight="700" letter-spacing="1.4" fill="{BLUE}">AVATAR.PNG</text>
<text x="340" y="86" text-anchor="end" font-size="10" fill="{DIM}">288 × 288</text>

<rect x="27" y="92" width="316" height="304" rx="12" fill="{SCREEN}" stroke="#223140"/>
<rect x="30" y="94" width="310" height="298" rx="10" fill="{BG}" stroke="{STROKE}" stroke-width=".6"/>
<rect x="41" y="100" width="288" height="288" fill="#000" opacity=".55" filter="url(#blur)"/>
<image href="data:image/jpeg;base64,{avatar}" x="41" y="100" width="288" height="288" preserveAspectRatio="xMidYMid slice" clip-path="url(#avatarClip)"/>
<g clip-path="url(#avatarClip)">
  <rect x="41" y="100" width="288" height="288" fill="url(#scan)" opacity=".55"/>
  <rect x="41" y="100" width="288" height="288" fill="url(#vignette)"/>
  <rect x="41" y="0" width="288" height="30" fill="url(#beam)">
    <animate attributeName="y" from="70" to="410" dur="6.5s" repeatCount="indefinite"/>
  </rect>
</g>
<rect x="41" y="100" width="288" height="288" rx="8" fill="none" stroke="{BLUE}" stroke-opacity=".22"/>
<path d="M41 112v-9a3 3 0 0 1 3-3h9M329 100h9a3 3 0 0 1 3 3v9M341 376v9a3 3 0 0 1-3 3h-9M53 388h-9a3 3 0 0 1-3-3v-9" fill="none" stroke="{MINT}" stroke-width="1.4" opacity=".85"/>
<text x="30" y="410" font-size="10" fill="{DIM}"><tspan fill="{MINT}">“Hello, World!”</tspan> — still running</text>

<rect x="370" y="64" width="476" height="354" rx="12" fill="{PANEL}" stroke="{STROKE}"/>
<g clip-path="url(#rightClip)">
  <circle cx="690" cy="190" r="220" fill="url(#blueGlow)"/>
  <circle cx="820" cy="390" r="180" fill="url(#rustGlow)"/>
</g>
<text x="390" y="86" font-size="10" font-weight="700" letter-spacing="1.4" fill="{BLUE}">IDENTITY.SYS</text>
<circle class="dot" cx="778" cy="82" r="3" fill="{GREEN}"/>
<text x="826" y="86" text-anchor="end" font-size="10" letter-spacing="1" fill="{GREEN}">ONLINE</text>

<g fill="url(#word)">{word}</g>
<g clip-path="url(#wordClip)">
  <rect class="shine" x="380" y="94" width="70" height="130" fill="#fff" opacity=".15"/>
</g>

<text x="390" y="241" font-size="21" font-weight="700" letter-spacing=".4" fill="{TEXT}">Mahdi Arjmandi</text>
<text x="390" y="265" font-size="12" fill="{VAL}">Rust backend developer <tspan fill="{DIM}">@</tspan> <tspan fill="{RUST}" font-weight="700">Arka</tspan></text>
<text x="390" y="286" font-size="10" fill="{DIM}">Tabriz, Iran · University of Tabriz · ICPC team</text>

{chips}

<line x1="390" y1="342" x2="826" y2="342" stroke="{STROKE}"/>
<text x="390" y="373" font-size="12.5" fill="{VAL}"><tspan fill="{GREEN}" font-weight="700">mahdi@github</tspan><tspan fill="{BLUE}">:~$</tspan> building fast, reliable systems<tspan class="cursor" fill="{MINT}">█</tspan></text>

<text x="{W - 24}" y="410" text-anchor="end" font-size="10" fill="{DIM}">systems · performance · open source</text>
</svg>'''


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    dst = ASSETS / "hero.svg"
    dst.write_text(build(), encoding="utf-8")
    print(f"wrote {dst} ({dst.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
