"""Build the four project cards in assets/project-*.svg.

    python scripts/make_project_cards.py
"""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

W, H = 422, 206

BG = "#0d1117"
STROKE = "#21262d"
TEXT = "#e6edf3"
VAL = "#aeb9c5"
DIM = "#8b949e"

MONO = (
    "ui-monospace, SFMono-Regular, Menlo, Consolas, "
    "&quot;DejaVu Sans Mono&quot;, monospace"
)

PROJECTS = [
    {
        "slug": "linkedin-scraper",
        "index": "01",
        "title": "LinkedIn Scraper",
        "kind": "DATA TOOL",
        "description": (
            "Automatically extracts job posts from LinkedIn by location and field, "
            "stores them in SQLite and explores the results in Streamlit."
        ),
        "tags": ["Python", "Selenium", "Streamlit", "SQLite"],
        "accent": "#ffd166",
    },
    {
        "slug": "pixroot",
        "index": "02",
        "title": "PixRoot",
        "kind": "TEAM PROJECT",
        "description": (
            "Backend contributor: implements the CRUD data layer in Rust and connects "
            "frontend and backend through a Unix domain socket."
        ),
        "tags": ["Rust", "SQLite", "UDS", "Linux"],
        "accent": "#f0883e",
    },
    {
        "slug": "noteb-database",
        "index": "03",
        "title": "Noteb Database",
        "kind": "FORK · SQLITE",
        "description": (
            "Ported the Noteb laptop database from SQL to SQLite, then built tooling "
            "and tuned it for easier querying and analysis."
        ),
        "tags": ["Python", "SQL", "SQLite"],
        "accent": "#79c0ff",
    },
    {
        "slug": "data-structures",
        "index": "04",
        "title": "Data Structures & Algorithms",
        "kind": "C++ · FROM SCRATCH",
        "description": (
            "Open-addressing hash table, heap, circular linked list, binary tree and "
            "binary search — built from scratch for a deep understanding."
        ),
        "tags": ["C++", "STL", "Algorithms"],
        "accent": "#d2a8ff",
    },
]


def wrap(text: str, width: int, max_lines: int = 3) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if len(candidate) > width and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" .") + "…"
    return lines


def build(project: dict) -> str:
    accent = project["accent"]
    lines = wrap(project["description"], 52)
    desc = "".join(
        f'<text x="22" y="{108 + index * 17}" font-size="11.3" fill="{VAL}">{escape(line)}</text>'
        for index, line in enumerate(lines)
    )

    tags = ""
    tx = 22.0
    for tag in project["tags"]:
        width = len(tag) * 5.7 + 16
        tags += (
            f'<rect x="{tx:.1f}" y="164" width="{width:.1f}" height="21" rx="5" '
            f'fill="{accent}" fill-opacity=".08" stroke="{accent}" stroke-opacity=".3"/>'
            f'<text x="{tx + width / 2:.1f}" y="178.5" text-anchor="middle" font-size="9.5" '
            f'fill="{accent}">{escape(tag)}</text>'
        )
        tx += width + 7

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(project["title"])}">
<defs>
  <linearGradient id="panel" x1="0" y1="0" x2="0" y2="1">
    <stop stop-color="#0e141c"/><stop offset="1" stop-color="{BG}"/>
  </linearGradient>
  <linearGradient id="line" x1="0" y1="0" x2="1" y2="0">
    <stop stop-color="{accent}" stop-opacity=".7"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="glow"><stop stop-color="{accent}" stop-opacity=".13"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
  <clipPath id="cardClip"><rect width="{W}" height="{H}" rx="12"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="12" fill="url(#panel)"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="11" fill="none" stroke="{STROKE}"/>
<rect x="1" y="1" width="{W - 2}" height="2" rx="1" fill="url(#line)"/>
<circle cx="390" cy="0" r="95" fill="url(#glow)" clip-path="url(#cardClip)"/>

<text x="22" y="38" font-size="11" font-weight="700" letter-spacing="1.2" fill="{accent}">{project["index"]}</text>
<text x="{W - 22}" y="38" text-anchor="end" font-size="8.5" letter-spacing="1.1" fill="{DIM}">{escape(project["kind"])}</text>
<text x="22" y="72" font-size="20.5" font-weight="700" letter-spacing=".2" fill="{TEXT}">{escape(project["title"])}</text>
<line x1="22" y1="86" x2="{W - 22}" y2="86" stroke="{STROKE}"/>
{desc}
{tags}
<text x="390" y="184" text-anchor="end" font-size="9" fill="{accent}" opacity=".85">open repo</text>
<path d="M396 180.5h8m-3.5-3.5 3.5 3.5-3.5 3.5" fill="none" stroke="{accent}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" opacity=".85"/>
</svg>'''


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for project in PROJECTS:
        dst = ASSETS / f'project-{project["slug"]}.svg'
        dst.write_text(build(project), encoding="utf-8")
        print(f"wrote {dst} ({dst.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
