# ETL of synthetic ListenBrainz-style listens into DuckDB: validation, idempotent load, five SQL reports

[![CI](https://github.com/aglivin/listenbrainz-etl-duckdb/actions/workflows/ci.yml/badge.svg)](https://github.com/aglivin/listenbrainz-etl-duckdb/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)

This is a small Python package. It makes fake music listens, checks them, loads them into DuckDB, and answers five questions with SQL.

## How it works

```mermaid
flowchart LR
    G[generate<br/>nested JSON listens] --> V[validate<br/>is_valid]
    V -->|valid rows| L[load<br/>flatten + sha1 id]
    V -->|invalid rows| X[dropped]
    L -->|NOT EXISTS| R[(stg.raw<br/>DuckDB)]
    R --> Q[sql/*.sql<br/>five reports]
```

## What it shows

- Nested JSON (`track_metadata`, `additional_info`) is flattened into one table.
- Each listen gets a deterministic sha1 `id`. The same listen always gets the same `id`.
- About 5 % of the generated listens are broken on purpose. Validation drops them.
- The load is incremental. A second run loads 0 new rows.
- Five SQL queries answer the analytics questions.

The data is synthetic. User names are `user_001`, `user_002`, and so on. The format follows ListenBrainz.

## Quick start

With uv (Python 3.12):

```bash
uv sync
uv run listenbrainz-etl run
uv run listenbrainz-etl report
```

With Docker:

```bash
docker compose run --rm etl run
docker compose run --rm etl report
```

Options for `run`: `--users 20 --days 30 --seed 42 --db data/listens.duckdb`.

## Example output

`run`, first time and second time with the same seed:

```text
generated: 2179
valid:     2073
loaded:    2073

generated: 2179
valid:     2073
loaded:    0
```

`report` (the first rows of two of the five queries):

```text
top_users
user_name  listens
---------  -------
user_016   154
user_001   149
user_003   127

users_on_day
users
-----
13
```

`users_on_day` counts distinct users on 2019-03-01, not listens.

## The five queries

| File | Question |
|---|---|
| `sql/top_users.sql` | Who are the top 10 users by number of listens? |
| `sql/users_on_day.sql` | How many users listened on 2019-03-01? |
| `sql/first_song.sql` | What was the first song of each user? One row per user. |
| `sql/top_days.sql` | What are the top 3 days of each user? |
| `sql/active_users.sql` | How many users were active in the last 7 days, and what share is that? |

## Repository structure

```text
src/listenbrainz_etl/   generate.py, validate.py, load.py, cli.py
sql/                    the five queries
tests/                  pytest tests
Dockerfile              python:3.12-slim, non-root user
docker-compose.yml      one service, data/ mounted
```

## Tests

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

CI runs the same three commands on every pull request and on every push to main.

## Limits

- The data is synthetic. It is not real ListenBrainz data.
- The format is modelled on ListenBrainz. Not every ListenBrainz field is covered.
- One process writes to the DuckDB file at a time.

## Author and license

Created by Andrei Glivinschi ([@aglivin](https://github.com/aglivin)). The code and the documentation are open under the [MIT License](LICENSE): you can use and change them, but the copyright notice with the author name must stay in every copy.
