"""
Kiểm chứng DroidPulse Lab v2 (chỉ dùng Python standard library):
Mô phỏng Cache Stampede (Thundering Herd) trên GET /v1/config với 50 concurrent requests:
1. mode=naive&simulate_slow_db=1  -> Nhiều request đồng thời đập thẳng xuống PostgreSQL.
2. mode=locked&simulate_slow_db=1 -> Redis Distributed Lock giúp chỉ ~1 request query PostgreSQL.
"""
import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib import error, request

BASE_URL = "http://localhost:8080"
CONCURRENCY = 50


def get_config(mode: str, simulate_slow_db: int = 1) -> tuple[int, str, str]:
    url = f"{BASE_URL}/v1/config?mode={mode}&simulate_slow_db={simulate_slow_db}"
    req = request.Request(url, method="GET")
    with request.urlopen(req, timeout=10) as resp:
        cache_status = resp.headers.get("X-Cache", "UNKNOWN")
        served_by = resp.headers.get("X-Served-By", "unknown")
        resp.read()
        return resp.status, cache_status, served_by


def post_empty(path: str) -> dict:
    req = request.Request(f"{BASE_URL}{path}", data=b"", method="POST")
    with request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_json(path: str) -> dict:
    req = request.Request(f"{BASE_URL}{path}", method="GET")
    with request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_stampede_test(mode: str) -> None:
    print(f"=== Test Cache Stampede: mode={mode} ({CONCURRENCY} concurrent requests, simulate_slow_db=1) ===")
    post_empty("/v1/config/invalidate")

    cache_counts: Counter[str] = Counter()
    instance_counts: Counter[str] = Counter()
    errors = 0
    start = time.perf_counter()

    with ThreadPoolExecutor(max_workers=CONCURRENCY) as executor:
        futures = [executor.submit(get_config, mode, 1) for _ in range(CONCURRENCY)]
        for fut in as_completed(futures):
            try:
                status, cache_status, served_by = fut.result()
                if status == 200:
                    cache_counts[cache_status] += 1
                    instance_counts[served_by] += 1
                else:
                    errors += 1
            except error.URLError as exc:
                errors += 1
                print(f"  Request FAILED: {exc}")

    elapsed_ms = (time.perf_counter() - start) * 1000
    metrics = get_json("/v1/config/metrics")

    print(f"  Thời gian hoàn tất : {elapsed_ms:.1f} ms (errors={errors})")
    print(f"  X-Cache headers    : {dict(cache_counts)}")
    print(f"  Phân phối instance : {dict(instance_counts)}")
    print(
        f"  Redis metrics      : db_queries={metrics['db_queries']} | "
        f"cache_hits={metrics['cache_hits']} | cache_misses={metrics['cache_misses']}\n"
    )


def main() -> None:
    run_stampede_test("naive")
    run_stampede_test("locked")


if __name__ == "__main__":
    main()
