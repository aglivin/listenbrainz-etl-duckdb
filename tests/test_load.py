import duckdb

from listenbrainz_etl.generate import generate_listens
from listenbrainz_etl.load import load, make_id
from listenbrainz_etl.validate import is_valid


def valid_listens():
    return [listen for listen in generate_listens(users=3, days=5, seed=1) if is_valid(listen)]


def test_second_load_adds_nothing():
    con = duckdb.connect()
    listens = valid_listens()
    assert load(con, listens) == len(listens)
    assert load(con, listens) == 0
    assert con.execute("select count(*) from stg.raw").fetchone()[0] == len(listens)


def test_incremental_load_adds_only_new_rows():
    con = duckdb.connect()
    listens = valid_listens()
    half = len(listens) // 2
    load(con, listens[:half])
    assert load(con, listens) == len(listens) - half


def test_id_is_deterministic_sha1():
    listen = valid_listens()[0]
    assert make_id(listen) == make_id(dict(listen))
    assert len(make_id(listen)) == 40


def test_nested_fields_are_flattened():
    con = duckdb.connect()
    load(con, valid_listens())
    row = con.execute("select artist_name, track_name, tracknumber from stg.raw limit 1").fetchone()
    assert row[0] and row[1]


def test_empty_batch_loads_nothing():
    assert load(duckdb.connect(), []) == 0
