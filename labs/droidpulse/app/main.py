import os
from contextlib import asynccontextmanager
from typing import Any

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

INSTANCE_ID = os.getenv("INSTANCE_ID", "api-local")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://droidpulse:droidpulse_dev_password@localhost:5432/droidpulse",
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


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="DroidPulse API (Lab v1)", lifespan=lifespan)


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
def get_remote_config(response: Response) -> dict[str, Any]:
    response.headers["X-Served-By"] = INSTANCE_ID
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT config_key, config_value FROM remote_configs ORDER BY config_key;")
            rows = cur.fetchall()
    configs = {row["config_key"]: row["config_value"] for row in rows}
    return {"served_by": INSTANCE_ID, "configs": configs}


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
