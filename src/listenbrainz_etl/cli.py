import argparse
from pathlib import Path

import duckdb

from listenbrainz_etl.generate import generate_listens
from listenbrainz_etl.load import load
from listenbrainz_etl.validate import is_valid

QUERIES = ("top_users", "users_on_day", "first_song", "top_days", "active_users")
DEFAULT_DB = "data/listens.duckdb"
MAX_ROWS = 12


def sql_dir() -> Path:
    packaged = Path(__file__).parent / "sql"
    return packaged if packaged.is_dir() else Path(__file__).resolve().parents[2] / "sql"


def format_table(columns: list[str], rows: list[tuple]) -> str:
    cells = [columns] + [[str(value) for value in row] for row in rows]
    widths = [max(len(row[i]) for row in cells) for i in range(len(columns))]
    lines = [
        "  ".join(cell.ljust(width) for cell, width in zip(row, widths, strict=True))
        for row in cells
    ]
    lines.insert(1, "  ".join("-" * width for width in widths))
    return "\n".join(lines)


def run(args) -> int:
    listens = generate_listens(args.users, args.days, args.seed)
    valid = [listen for listen in listens if is_valid(listen)]
    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(args.db)
    loaded = load(con, valid)
    con.close()
    print(f"generated: {len(listens)}")
    print(f"valid:     {len(valid)}")
    print(f"loaded:    {loaded}")
    return 0


def report(args) -> int:
    con = duckdb.connect(args.db, read_only=True)
    for name in QUERIES:
        result = con.sql((sql_dir() / f"{name}.sql").read_text())
        rows = result.fetchall()
        print(f"\n{name}")
        print(format_table(result.columns, rows[:MAX_ROWS]))
        if len(rows) > MAX_ROWS:
            print(f"... {len(rows) - MAX_ROWS} more rows")
    con.close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="listenbrainz-etl")
    commands = parser.add_subparsers(dest="command", required=True)
    run_parser = commands.add_parser("run", help="generate, validate and load listens")
    run_parser.add_argument("--users", type=int, default=20)
    run_parser.add_argument("--days", type=int, default=30)
    run_parser.add_argument("--seed", type=int, default=42)
    run_parser.add_argument("--db", default=DEFAULT_DB)
    run_parser.set_defaults(handler=run)
    report_parser = commands.add_parser("report", help="run the analytics queries")
    report_parser.add_argument("--db", default=DEFAULT_DB)
    report_parser.set_defaults(handler=report)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.handler(args)
