import json
import os
from pathlib import Path
from typing import Any

import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql
from psycopg2.extensions import connection, cursor

from src.utils import timeit


def get_cursor() -> tuple[connection, cursor]:
    load_dotenv()
    conn = psycopg2.connect(
        host="localhost",
        database=os.getenv("DB"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS"),
    )
    return conn, conn.cursor()


def chunks(a: list, n: int) -> list:
    results = []
    for i in range(0, len(a), n):
        results.append(a[i : i + n])
    return results


def format_dict(d: dict[str, Any]) -> dict[str, Any]:
    return {"id": d["id"], "data": d}


@timeit
def load_json() -> list[dict]:
    fname = "2025-09-01-15.json"
    source = Path(__file__).parents[2] / "data" / f"gh_archive_{fname}"

    with source.open("r") as f:
        all_json_data = list(map(json.loads, f))

    return all_json_data


def truncate_table(table_name: str) -> None:
    print("truncating", table_name)
    con, cur = get_cursor()
    with con, cur:
        cur.execute(f"TRUNCATE TABLE {target}")
        con.commit()


@timeit
def insert_batch(chunk: list[dict]) -> None:
    insert_query = sql.SQL("""
        INSERT INTO {target} (id, data)
        SELECT * FROM json_populate_recordset(NULL::{target}, %s)
        ON CONFLICT (id) DO NOTHING;
    """).format(
        target=sql.Identifier(target),
    )

    con, cur = get_cursor()
    with con, cur:
        cur.execute(insert_query, (json.dumps(chunk),))
        con.commit()


def insert_from_stg(stg_table: str, prod_table: str, cols: list[str]) -> None:
    cols_sql = sql.SQL(", ").join(map(sql.Identifier, cols))

    insert_query = sql.SQL("""
        INSERT INTO {prod_table} ({cols})
        SELECT {cols} FROM {stg_table}
        WHERE data->>'type' in ('PushEvent', 'CreateEvent', 'PullRequestEvent')
        ON CONFLICT (id) DO NOTHING;
    """).format(
        prod_table=sql.Identifier(prod_table),
        stg_table=sql.Identifier(stg_table),
        cols=cols_sql,
    )

    con, cur = get_cursor()
    with con, cur:
        cur.execute(insert_query)
        con.commit()


@timeit
def main():
    all_json_data = load_json()

    json_chunks = chunks(all_json_data, 5000)
    for i, chunk in enumerate(json_chunks, 1):
        print(i, "/", len(json_chunks))
        clean_chunk = [format_dict(record) for record in chunk]
        insert_batch(clean_chunk)

    insert_from_stg(target, prod_target, ["id", "data"])


target = "stg__github"
prod_target = "github"
main()
