import json
import os
import time
from contextlib import asynccontextmanager
from typing import Any, Literal

import psycopg
import redis
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException, Query, Response
from pydantic import BaseModel, Field

INSTANCE_ID = os.getenv("INSTANCE_ID", "api-local")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://droidpulse:droidpulse_dev_password@localhost:5432/droidpulse",
)
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

CACHE_KEY = "cache:remote_config"
LOCK_KEY = "lock:remote_config"
CACHE_TTL_SECONDS = 15
LOCK_TTL_SECONDS = 5
LOCK_WAIT_TRIES = 20
LOCK_WAIT_INTERVAL_SECONDS = 0.03

METRICS_DB_QUERIES = "metrics:config_db_queries"
METRICS_CACHE_HITS = "metrics:config_cache_hits"
METRICS_CACHE_MISSES = "metrics:config_cache_misses"

redis_client = redis.from_url(
    REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1,
)


def init_db() -> None:
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS remote_configs (
                    config_key TEXT PRIMARY KEY,
                    config_value TEXT NOT NULL,
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS crash_logs (
                    id BIGSERIAL PRIMARY KEY,
                    event_id TEXT UNIQUE NOT NULL,
                    device_id TEXT NOT NULL,
                    app_version TEXT NOT NULL,
                    error_type TEXT NOT NULL,
                    stack_trace TEXT NOT NULL DEFAULT '',
                    served_by TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
            # Seed cấu hình mặc định cho Android client
            defaults = [
                ("sampling_rate", "0.25"),
                ("max_batch_size", "50"),
                ("retry_base_seconds", "1"),
                ("retry_max_seconds", "30"),
            ]
            for key, value in defaults:
                cur.execute(
                    """
                    INSERT INTO remote_configs (config_key, config_value)
                    VALUES (%s, %s)
                    ON CONFLICT (config_key) DO NOTHING;
                    """,
                    (key, value),
                )
        conn.commit()


def fetch_configs_from_db(simulate_slow_db: int = 0) -> dict[str, str]:
    if simulate_slow_db == 1:
        time.sleep(0.15)
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT config_key, config_value FROM remote_configs ORDER BY config_key;")
            rows = cur.fetchall()
    return {row["config_key"]: row["config_value"] for row in rows}


def safe_incr(key: str) -> None:
    try:
        redis_client.incr(key)
    except redis.RedisError:
        pass


def safe_set_cache(configs: dict[str, str]) -> None:
    try:
        redis_client.set(CACHE_KEY, json.dumps(configs), ex=CACHE_TTL_SECONDS)
    except redis.RedisError:
        pass


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="DroidPulse API (Lab v2)", lifespan=lifespan)


class CrashReport(BaseModel):
    event_id: str = Field(..., min_length=1, description="Idempotency key do Android client tạo")
    device_id: str = Field(..., min_length=1)
    app_version: str = Field(..., min_length=1)
    error_type: str = Field(..., min_length=1)
    stack_trace: str = ""


@app.get("/health")
def health(response: Response) -> dict[str, str]:
    response.headers["X-Served-By"] = INSTANCE_ID
    try:
        with psycopg.connect(DATABASE_URL, connect_timeout=2) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"DB unavailable: {exc}") from exc
    return {"status": "ok", "served_by": INSTANCE_ID}


@app.get("/v1/config")
def get_remote_config(
    response: Response,
    mode: Literal["naive", "locked"] = Query(default="locked"),
    simulate_slow_db: Literal[0, 1] = Query(default=0),
) -> dict[str, Any]:
    response.headers["X-Served-By"] = INSTANCE_ID

    redis_available = True
    try:
        cached = redis_client.get(CACHE_KEY)
        if cached is not None:
            safe_incr(METRICS_CACHE_HITS)
            response.headers["X-Cache"] = "HIT"
            return {
                "served_by": INSTANCE_ID,
                "cache": "HIT",
                "mode": mode,
                "configs": json.loads(cached),
            }
    except redis.RedisError:
        redis_available = False

    if redis_available and mode == "locked":
        lock_acquired = False
        try:
            lock_acquired = bool(
                redis_client.set(LOCK_KEY, "1", nx=True, ex=LOCK_TTL_SECONDS)
            )
        except redis.RedisError:
            redis_available = False

        if redis_available and lock_acquired:
            try:
                # Double-check cache after acquiring lock in case previous holder just populated it.
                try:
                    cached = redis_client.get(CACHE_KEY)
                    if cached is not None:
                        safe_incr(METRICS_CACHE_HITS)
                        response.headers["X-Cache"] = "HIT"
                        return {
                            "served_by": INSTANCE_ID,
                            "cache": "HIT",
                            "mode": mode,
                            "configs": json.loads(cached),
                        }
                except redis.RedisError:
                    pass

                safe_incr(METRICS_CACHE_MISSES)
                safe_incr(METRICS_DB_QUERIES)
                configs = fetch_configs_from_db(simulate_slow_db=simulate_slow_db)
                safe_set_cache(configs)
                response.headers["X-Cache"] = "MISS"
                return {
                    "served_by": INSTANCE_ID,
                    "cache": "MISS",
                    "mode": mode,
                    "configs": configs,
                }
            finally:
                try:
                    redis_client.delete(LOCK_KEY)
                except redis.RedisError:
                    pass

        if redis_available and not lock_acquired:
            for _ in range(LOCK_WAIT_TRIES):
                time.sleep(LOCK_WAIT_INTERVAL_SECONDS)
                try:
                    cached = redis_client.get(CACHE_KEY)
                    if cached is not None:
                        safe_incr(METRICS_CACHE_HITS)
                        response.headers["X-Cache"] = "HIT"
                        return {
                            "served_by": INSTANCE_ID,
                            "cache": "HIT",
                            "mode": mode,
                            "configs": json.loads(cached),
                        }
                except redis.RedisError:
                    redis_available = False
                    break

    # mode=naive, Redis unavailable fallback, or lock-wait timeout fallback
    if redis_available:
        safe_incr(METRICS_CACHE_MISSES)
        safe_incr(METRICS_DB_QUERIES)
    configs = fetch_configs_from_db(simulate_slow_db=simulate_slow_db)
    if redis_available:
        safe_set_cache(configs)
    response.headers["X-Cache"] = "MISS"
    return {
        "served_by": INSTANCE_ID,
        "cache": "MISS",
        "mode": mode,
        "configs": configs,
    }


@app.post("/v1/config/invalidate")
def invalidate_remote_config(response: Response) -> dict[str, str]:
    response.headers["X-Served-By"] = INSTANCE_ID
    try:
        redis_client.delete(
            CACHE_KEY,
            LOCK_KEY,
            METRICS_DB_QUERIES,
            METRICS_CACHE_HITS,
            METRICS_CACHE_MISSES,
        )
    except redis.RedisError as exc:
        raise HTTPException(status_code=503, detail=f"Redis unavailable: {exc}") from exc
    return {"status": "invalidated", "served_by": INSTANCE_ID}


@app.get("/v1/config/metrics")
def get_config_metrics(response: Response) -> dict[str, Any]:
    response.headers["X-Served-By"] = INSTANCE_ID
    try:
        values = redis_client.mget(
            METRICS_DB_QUERIES,
            METRICS_CACHE_HITS,
            METRICS_CACHE_MISSES,
        )
    except redis.RedisError as exc:
        raise HTTPException(status_code=503, detail=f"Redis unavailable: {exc}") from exc
    db_queries = int(values[0] or 0)
    cache_hits = int(values[1] or 0)
    cache_misses = int(values[2] or 0)
    return {
        "served_by": INSTANCE_ID,
        "db_queries": db_queries,
        "cache_hits": cache_hits,
        "cache_misses": cache_misses,
    }


@app.post("/v1/crashes", status_code=201)
def ingest_crash(report: CrashReport, response: Response) -> dict[str, Any]:
    response.headers["X-Served-By"] = INSTANCE_ID
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO crash_logs (event_id, device_id, app_version, error_type, stack_trace, served_by)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (event_id) DO NOTHING
                RETURNING id;
                """,
                (
                    report.event_id,
                    report.device_id,
                    report.app_version,
                    report.error_type,
                    report.stack_trace,
                    INSTANCE_ID,
                ),
            )
            inserted = cur.fetchone()
        conn.commit()

    if inserted is None:
        return {
            "status": "ok",
            "deduplicated": True,
            "event_id": report.event_id,
            "served_by": INSTANCE_ID,
        }
    return {
        "status": "created",
        "deduplicated": False,
        "id": inserted[0],
        "event_id": report.event_id,
        "served_by": INSTANCE_ID,
    }


@app.get("/v1/crashes/stats")
def crash_stats(response: Response) -> dict[str, Any]:
    response.headers["X-Served-By"] = INSTANCE_ID
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total FROM crash_logs;")
            total = cur.fetchone()["total"]
            cur.execute(
                "SELECT served_by, COUNT(*) AS count FROM crash_logs GROUP BY served_by ORDER BY served_by;"
            )
            by_instance = cur.fetchall()
    return {"served_by": INSTANCE_ID, "total_crashes": total, "by_instance": by_instance}
