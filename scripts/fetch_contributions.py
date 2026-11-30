"""Fetch the last 12 months of contributions into data/contributions.json.

The public jogruber API mirrors GitHub's contribution calendar and needs no
token. If it is unreachable, the previous data file is kept so the daily
workflow does not overwrite a good heatmap with an error.

    python scripts/fetch_contributions.py
"""

import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "contributions.json"

USER = os.environ.get("GH_USERNAME", "Mahdiarjmandi007")
API = f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last"


def fetch() -> dict:
    request = urllib.request.Request(
        API, headers={"User-Agent": "mahdi-profile-art", "Accept": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main() -> int:
    payload = None
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            payload = fetch()
            break
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            last_error = error
            if attempt < 2:
                time.sleep(2 * (attempt + 1))

    if payload is None:
        if OUT.exists():
            print(f"warning: contributions API unavailable ({last_error}); keeping {OUT}")
            return 0
        raise SystemExit(f"contributions API unavailable: {last_error}")

    days = payload.get("contributions")
    total = (payload.get("total") or {}).get("lastYear")
    if not isinstance(days, list) or not days:
        raise SystemExit("unexpected contributions response: missing 'contributions'")
    if total is None:
        total = sum(int(day.get("count", 0)) for day in days)

    days = sorted(
        (
            {
                "date": day["date"],
                "count": int(day.get("count", 0)),
                "level": int(day.get("level", 0)),
            }
            for day in days
        ),
        key=lambda day: day["date"],
    )
    result = {
        "username": USER,
        "total": int(total),
        "fetched_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "days": days,
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} - {result['total']} contributions, {len(days)} days")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
