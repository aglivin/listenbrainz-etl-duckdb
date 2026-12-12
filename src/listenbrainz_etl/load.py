import hashlib
import json
from datetime import UTC, datetime

HASH_FIELDS = ("track_metadata", "listened_at", "recording_msid", "user_name")

COLUMNS = {
    "id": "VARCHAR NOT NULL",
    "listened_at": "TIMESTAMP NOT NULL",
    "recording_msid": "VARCHAR NOT NULL",
    "user_name": "VARCHAR NOT NULL",
    "artist_name": "VARCHAR NOT NULL",
    "track_name": "VARCHAR NOT NULL",
    "release_name": "VARCHAR",
    "release_msid": "VARCHAR",
    "release_mbid": "VARCHAR",
    "recording_mbid": "VARCHAR",
    "release_group_mbid": "VARCHAR",
    "isrc": "VARCHAR",
    "spotify_id": "VARCHAR",
    "tracknumber": "INTEGER",
    "track_mbid": "VARCHAR",
    "artist_msid": "VARCHAR",
    "dedup_tag": "DOUBLE",
    "artist_names": "VARCHAR",
    "discnumber": "INTEGER",
    "duration_ms": "INTEGER",
    "listening_from": "VARCHAR",
    "release_artist_name": "VARCHAR",
    "release_artist_names": "VARCHAR",
    "spotify_album_artist_ids": "VARCHAR",
    "spotify_album_id": "VARCHAR",
    "spotify_artist_ids": "VARCHAR",
}


def canonical(value) -> str:
    if value is None or (isinstance(value, float) and value != value):
        return ""
    if isinstance(value, dict | list):
        return json.dumps(value, sort_keys=True, separators=(",", ":"))
    return str(value)


def make_id(listen: dict) -> str:
    parts = [canonical(listen.get(field)) for field in HASH_FIELDS]
    return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()


def flatten(listen: dict) -> dict:
    metadata = listen["track_metadata"]
    info = metadata.get("additional_info") or {}
    flat = {key: value for key, value in metadata.items() if key != "additional_info"}
    flat.update(info)
    flat.update({key: value for key, value in listen.items() if key != "track_metadata"})
    flat["id"] = make_id(listen)
    flat["listened_at"] = datetime.fromtimestamp(listen["listened_at"], UTC).replace(tzinfo=None)
    return flat


def to_row(listen: dict) -> tuple:
    flat = flatten(listen)
    row = []
    for column in COLUMNS:
        value = flat.get(column)
        row.append(json.dumps(value) if isinstance(value, dict | list) else value)
    return tuple(row)


def create_table(con) -> None:
    con.execute("CREATE SCHEMA IF NOT EXISTS stg")
    columns = ", ".join(f"{name} {kind}" for name, kind in COLUMNS.items())
    con.execute(f"CREATE TABLE IF NOT EXISTS stg.raw ({columns}, PRIMARY KEY (id))")


def load(con, listens: list[dict]) -> int:
    create_table(con)
    if not listens:
        return 0
    rows = {row[0]: row for row in map(to_row, listens)}.values()
    con.execute("CREATE OR REPLACE TEMP TABLE batch AS SELECT * FROM stg.raw LIMIT 0")
    placeholders = ", ".join("?" for _ in COLUMNS)
    con.executemany(f"INSERT INTO batch VALUES ({placeholders})", [list(row) for row in rows])
    before = con.execute("SELECT count(*) FROM stg.raw").fetchone()[0]
    con.execute(
        "INSERT INTO stg.raw BY NAME SELECT * FROM batch "
        "WHERE NOT EXISTS (SELECT 1 FROM stg.raw r WHERE r.id = batch.id)"
    )
    con.execute("DROP TABLE batch")
    return con.execute("SELECT count(*) FROM stg.raw").fetchone()[0] - before
