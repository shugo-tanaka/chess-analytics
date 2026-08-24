from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()

PROJECT_ID = os.environ["GCP_PROJECT_ID"]
DATASET_ID = "chess_analytics"
TABLE_ID = "raw_games"
LOCATION = "US"

RAW_DIR = Path("data/raw")


def sanitize_player(player: dict) -> dict:
    # BigQuery won't accept "@id" as a column name
    if "@id" in player:
        player["profile_url"] = player.pop("@id")
    return player


def load_all_games() -> list[dict]:
    all_games = []
    loaded_at = datetime.now(timezone.utc).isoformat()

    for path in sorted(RAW_DIR.glob("*.json")):
        games = json.loads(path.read_text())
        for game in games:
            sanitize_player(game["white"])
            sanitize_player(game["black"])
            game["_source_file"] = path.name
            game["_loaded_at"] = loaded_at
            all_games.append(game)

    return all_games


def main() -> None:
    client = bigquery.Client(project=PROJECT_ID)

    dataset_ref = bigquery.DatasetReference(PROJECT_ID, DATASET_ID)
    dataset = bigquery.Dataset(dataset_ref)
    dataset.location = LOCATION
    client.create_dataset(dataset, exists_ok=True)
    print(f"Dataset {PROJECT_ID}.{DATASET_ID} ready.")

    games = load_all_games()
    print(f"Read {len(games)} games from {RAW_DIR}/*.json.")

    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
        autodetect=True,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,  # switch to WRITE_APPEND once pulling weekly
    )

    load_job = client.load_table_from_json(games, table_ref, job_config=job_config)
    load_job.result()

    table = client.get_table(table_ref)
    print(f"\nLoaded {table.num_rows} rows into {table_ref}.")
    print("Detected schema:")
    for field in table.schema:
        nested = f" -> {[f.name for f in field.fields]}" if field.fields else ""
        print(f"  {field.name}: {field.field_type}{nested}")


if __name__ == "__main__":
    main()