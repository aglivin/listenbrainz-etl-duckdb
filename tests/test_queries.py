from datetime import datetime
from pathlib import Path

import duckdb
import pytest

SQL_DIR = Path(__file__).resolve().parents[1] / "sql"


def run(con, name):
    return con.sql((SQL_DIR / f"{name}.sql").read_text()).fetchall()


@pytest.fixture
def con():
    con = duckdb.connect()
    con.execute("create schema stg")
    con.execute(
        "create table stg.raw (id varchar, listened_at timestamp, user_name varchar,"
        " track_name varchar)"
    )
    return con


def add(con, rows):
    for index, (when, user, track) in enumerate(rows):
        con.execute("insert into stg.raw values (?, ?, ?, ?)", [str(index), when, user, track])


def test_users_on_day_counts_distinct_users(con):
    day = datetime(2019, 3, 1)
    add(
        con,
        [
            (day.replace(hour=h), user, "t")
            for h, user in [(1, "a"), (2, "a"), (3, "a"), (4, "b"), (5, "b")]
        ],
    )
    assert run(con, "users_on_day") == [(2,)]


def test_first_song_one_row_per_user_with_tie_break(con):
    moment = datetime(2019, 3, 1, 10)
    add(con, [(moment, "a", "zeta"), (moment, "a", "alpha"), (moment, "b", "beta")])
    assert run(con, "first_song") == [("a", "alpha"), ("b", "beta")]


def test_top_days_three_per_user_with_ties(con):
    rows = []
    for day, count in [(1, 2), (2, 2), (3, 2), (4, 2), (5, 1)]:
        rows += [(datetime(2019, 3, day, 8 + n), "a", "t") for n in range(count)]
    add(con, rows)
    result = run(con, "top_days")
    assert [r[1].isoformat() for r in result] == ["2019-03-01", "2019-03-02", "2019-03-03"]
    assert all(r[2] == 2 for r in result)


def test_top_users_orders_by_listens(con):
    add(
        con,
        [(datetime(2019, 3, 1, h), "a", "t") for h in range(3)]
        + [(datetime(2019, 3, 1), "b", "t")],
    )
    assert run(con, "top_users") == [("a", 3), ("b", 1)]


def test_active_users_rolling_window(con):
    add(con, [(datetime(2019, 3, 1), "a", "t"), (datetime(2019, 3, 9), "b", "t")])
    result = {str(r[0]): (r[1], r[2]) for r in run(con, "active_users")}
    assert result["2019-03-01"] == (1, 50.0)
    assert result["2019-03-07"] == (1, 50.0)
    assert result["2019-03-08"] == (0, 0.0)
    assert result["2019-03-09"] == (1, 50.0)
