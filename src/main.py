import logging
import os
import time
from typing import Callable
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import connection, cursor
from psycopg2.extras import RealDictCursor

from src.models import PushEvent, PushEventResponse
from src.utils import timeit

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


def get_cursor() -> tuple[connection, cursor]:
    load_dotenv()
    con = psycopg2.connect(
        host="localhost",
        database=os.getenv("DB"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS"),
    )
    cur = con.cursor(cursor_factory=RealDictCursor)
    return con, cur


logging.basicConfig(level=logging.INFO)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    end_time = time.perf_counter()
    process_time = end_time - start_time
    print(f"Request to {request.url.path} processed in {process_time * 1000:.3f} ms")
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.get("/push/", response_model=PushEventResponse)
async def get_push(push_id: str | None = None, repo_name: str | None = None):
    if push_id is None and repo_name is None:
        raise HTTPException(
            status_code=400, detail="Either push_id or repo_name must be provided."
        )
    if push_id is not None and repo_name is not None:
        raise HTTPException(
            status_code=400, detail="Provide either push_id or repo_name, not both."
        )

    where_conditions = [sql.SQL("data ->> 'type' = 'PushEvent'")]
    params = []

    fetch_one = False
    if push_id is not None:
        where_conditions.append(sql.SQL("id = %s"))
        params.append(push_id)
        fetch_one = True
    elif repo_name is not None:
        where_conditions.append(sql.SQL("data -> 'repo' ->> 'name' = %s"))
        params.append(repo_name)

    final_where_clause = sql.SQL(" AND ").join(where_conditions)

    query = sql.SQL("SELECT id, data FROM github WHERE {}").format(final_where_clause)

    con, cur = get_cursor()
    result = None
    with con, cur:
        cur.execute(query, tuple(params))
        if fetch_one:
            result = PushEvent.model_validate(cur.fetchone())
        else:
            result = [PushEvent.model_validate(row) for row in cur.fetchall()]

    if result:
        return {"message": "Push Event(s) found", "data": result}
    else:
        raise HTTPException(status_code=404, detail="Push Event not found")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
