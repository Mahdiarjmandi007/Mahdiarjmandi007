"""Fetch public GitHub stats into data/stats.json.

Uses the REST API. Set GITHUB_TOKEN in CI to avoid the low anonymous rate
limit; locally it works without a token for a handful of requests.

    python scripts/fetch_stats.py
"""

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "stats.json"

API = "https://api.github.com"
USER = os.environ.get("GH_USERNAME", "Mahdiarjmandi007")


def get_json(url: str) -> dict | list:
    headers = {
        "User-Agent": "mahdi-profile-art",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main() -> int:
    try:
        user = get_json(f"{API}/users/{USER}")
        repos = get_json(f"{API}/users/{USER}/repos?per_page=100&type=owner&sort=updated")
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        if OUT.exists():
            print(f"warning: GitHub API unavailable ({error}); keeping {OUT}")
            return 0
        raise SystemExit(f"GitHub API unavailable: {error}")
    if isinstance(repos, dict):
        raise SystemExit(f"unexpected GitHub response: {repos}")

    stars = sum(int(repo.get("stargazers_count", 0)) for repo in repos)
    forks = sum(int(repo.get("forks_count", 0)) for repo in repos)
    payload = {
        "login": user["login"],
        "name": user.get("name"),
        "public_repos": int(user.get("public_repos", len(repos))),
        "followers": int(user.get("followers", 0)),
        "following": int(user.get("following", 0)),
        "stars": stars,
        "forks": forks,
        "updated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"wrote {OUT} - {payload['public_repos']} repos, "
        f"{payload['stars']} stars, {payload['followers']} followers"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
