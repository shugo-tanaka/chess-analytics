"""
pull_games.py

Pulls full chess.com game history for a given username and saves each
month's raw game data as JSON under data/raw/, one file per month
(e.g. data/raw/2019-03.json).
"""

import json
import time
from pathlib import Path

import requests

USERNAME = "Shugot"
OUTPUT_DIR = Path("data/raw")
REQUEST_DELAY_SECONDS = 0.5

headers = {
    "User-Agent": f"ChessDataExtractor/1.0 (contact: shugotan18@gmail.com)"
}


def fetch_rating_summary(username: str) -> None:
    """Print current ratings for rapid/blitz/bullet, just as a check."""
    url = f"https://api.chess.com/pub/player/{username}/stats"
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"Failed to fetch stats. Status code: {response.status_code}")
        return

    data = response.json()
    for category in ("chess_rapid", "chess_blitz", "chess_bullet"):
        rating = data.get(category, {}).get("last", {}).get("rating")
        if rating is not None:
            print(f"{username}'s {category.replace('chess_', '')} rating: {rating}")


def fetch_archive_urls(username: str) -> list[str]:
    """Get the list of monthly archive URLs for this player's full history."""
    url = f"https://api.chess.com/pub/player/{username}/games/archives"
    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        print(f"Failed to fetch archive list. Status code: {response.status_code}")
        return []

    return response.json().get("archives", [])


def month_key_from_archive_url(archive_url: str) -> str:
    """Turn '.../games/2019/03' into '2019-03' for use as a filename."""
    year, month = archive_url.rstrip("/").split("/")[-2:]
    return f"{year}-{month}"


def fetch_and_save_month(archive_url: str) -> None:
    """Fetch one month's games and save, unless already saved."""
    month_key = month_key_from_archive_url(archive_url)
    out_path = OUTPUT_DIR / f"{month_key}.json"

    if out_path.exists():
        print(f"Skipping {month_key} (already saved)")
        return

    response = requests.get(archive_url, headers=headers)
    if response.status_code != 200:
        print(f"Failed to fetch {month_key}. Status code: {response.status_code}")
        return

    games = response.json().get("games", [])
    out_path.write_text(json.dumps(games, indent=2))
    print(f"Saved {len(games)} games for {month_key}")

    time.sleep(REQUEST_DELAY_SECONDS)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    fetch_rating_summary(USERNAME)

    archive_urls = fetch_archive_urls(USERNAME)
    print(f"\nFound {len(archive_urls)} months of game history.\n")

    for archive_url in archive_urls:
        fetch_and_save_month(archive_url)

    print("\nDone.")


if __name__ == "__main__":
    main()