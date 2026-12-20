"""
Kiểm chứng DroidPulse Lab v1 (chỉ dùng Python standard library):
1. Gửi 10 GET /v1/config qua Nginx LB để quan sát phân phối Round Robin giữa api-1 và api-2.
2. Gửi 2 POST /v1/crashes có CÙNG event_id để kiểm chứng Idempotency (chống ghi trùng khi retry).
"""
import json
import uuid
from collections import Counter
from urllib import request, error

BASE_URL = "http://localhost:8080"


def get_json(path: str) -> tuple[int, dict, str]:
    req = request.Request(f"{BASE_URL}{path}", method="GET")
    with request.urlopen(req, timeout=5) as resp:
        served_by = resp.headers.get("X-Served-By", "unknown")
        return resp.status, json.loads(resp.read().decode("utf-8")), served_by


def post_json(path: str, payload: dict) -> tuple[int, dict, str]:
    data = json.dumps(payload).encode("utf-8")
    req = request.Request(
        f"{BASE_URL}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=5) as resp:
        served_by = resp.headers.get("X-Served-By", "unknown")
        return resp.status, json.loads(resp.read().decode("utf-8")), served_by


def main() -> None:
    print("=== 1) Test Load Balancing (10 requests -> GET /v1/config) ===")
    counts: Counter[str] = Counter()
    for i in range(1, 11):
        try:
            status, body, served_by = get_json("/v1/config")
            counts[served_by] += 1
            print(f"  Req #{i:02d}: HTTP {status} | served_by={served_by}")
        except error.URLError as exc:
            print(f"  Req #{i:02d}: FAILED -> {exc}")
    print(f"  Phân phối tải: {dict(counts)}\n")

    print("=== 2) Test Idempotency (2 requests trùng event_id -> POST /v1/crashes) ===")
    event_id = f"crash-{uuid.uuid4().hex[:8]}"
    payload = {
        "event_id": event_id,
        "device_id": "pixel-9-pro-001",
        "app_version": "4.2.0",
        "error_type": "NullPointerException",
        "stack_trace": "MainActivity.onCreate(MainActivity.kt:42)",
    }
    for attempt in (1, 2):
        status, body, served_by = post_json("/v1/crashes", payload)
        print(
            f"  Attempt #{attempt}: HTTP {status} | served_by={served_by} "
            f"| deduplicated={body.get('deduplicated')} | event_id={event_id}"
        )

    _, stats, served_by = get_json("/v1/crashes/stats")
    print(f"\n=== 3) Thống kê hiện tại (served_by={served_by}) ===")
    print(f"  Tổng số crash logs duy nhất: {stats['total_crashes']}")
    print(f"  Theo node xử lý: {stats['by_instance']}")


if __name__ == "__main__":
    main()
