import duckdb

from listenbrainz_etl.cli import main


def test_run_then_report(tmp_path, capsys):
    db = tmp_path / "listens.duckdb"
    assert main(["run", "--users", "5", "--days", "40", "--seed", "3", "--db", str(db)]) == 0
    out = capsys.readouterr().out
    assert "generated" in out and "valid" in out and "loaded" in out
    assert duckdb.connect(str(db)).execute("select count(*) from stg.raw").fetchone()[0] > 0
    assert main(["report", "--db", str(db)]) == 0
    assert "users_on_day" in capsys.readouterr().out
