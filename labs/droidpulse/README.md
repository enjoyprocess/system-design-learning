# DroidPulse Lab — v1 (Load Balancer + Idempotency) & v2 (Redis Cache + Stampede Protection)

## Lab v1 (Tuần 3): Nginx L7 Load Balancer + Stateless FastAPI + PostgreSQL

Mục tiêu Lab v1:
- Tách tầng Web (`api-1`, `api-2`) và DB (`postgres`).
- Dùng **Nginx** làm **Layer 7 Load Balancer** phân phối theo **Round Robin** và tự động **failover** khi 1 node sập.
- Kiểm chứng **Idempotency** (`ON CONFLICT (event_id) DO NOTHING`) khi Android client retry `POST /v1/crashes`.

### 1. Khởi chạy hệ thống
```powershell
cd d:\system_design_learning\labs\droidpulse
docker compose up -d --build
docker compose ps
```

### 2. Chạy test Round Robin & Idempotency
```powershell
python test_lab_v1.py
```
Kết quả mong đợi:
- 10 request `GET /v1/config` được chia đều **5 cho `api-1`**, **5 cho `api-2`**.
- 2 lần `POST /v1/crashes` cùng `event_id`: lần 1 có `deduplicated=False`, lần 2 có `deduplicated=True`.

### 3. Thử nghiệm Failover thực tế (tắt nóng 1 node)
```powershell
docker compose stop api-1
python test_lab_v1.py
```
Quan sát: Toàn bộ 10 request vẫn trả `HTTP 200` (zero-downtime đối với người dùng!) và tự động dồn sang `api-2`.

### 4. Bật lại node
```powershell
docker compose start api-1
```

---

## Lab v2 (Tuần 4): Redis Cache-Aside + Cache Stampede Protection

Mục tiêu Lab v2:
- Thêm **Redis (`redis:7-alpine`)** dùng chung giữa `api-1` và `api-2`.
- Bảo vệ `GET /v1/config` bằng **Cache-Aside** (`cache:remote_config`, TTL 15s).
- So sánh hiện tượng **Cache Stampede (Thundering Herd)** với 50 concurrent requests khi `simulate_slow_db=1` (sleep 150ms mỗi lần query PostgreSQL):
  - `mode=naive`: Mọi miss đồng thời đều đập thẳng vào PostgreSQL.
  - `mode=locked` (mặc định): Dùng **Redis Distributed Lock** (`SET lock:remote_config 1 NX EX 5`); request giữ lock nạp cache từ Postgres, các request còn lại chờ ngắn (polling 30ms x tối đa 20 lần) rồi đọc cache. Tự động fallback xuống Postgres nếu Redis gặp sự cố.

### Các endpoint mới
- `GET /v1/config?mode=naive|locked&simulate_slow_db=0|1` — trả header `X-Cache: HIT|MISS` và `X-Served-By: api-1|api-2`.
- `POST /v1/config/invalidate` — xóa `cache:remote_config`, `lock:remote_config` và reset bộ đếm metrics.
- `GET /v1/config/metrics` — trả `db_queries`, `cache_hits`, `cache_misses`.

### Chạy test Cache Stampede
```powershell
docker compose up -d --build
python test_lab_v2.py
```
Kết quả mong đợi:
- `mode=naive`: `db_queries` tăng vọt (~50 DB queries cho 50 concurrent requests).
- `mode=locked`: `db_queries` giảm xuống **~1 DB query**, phần lớn request trả `X-Cache: HIT`.

### Dọn dẹp
```powershell
# Khi học xong muốn tắt toàn bộ (thêm -v nếu muốn xóa luôn dữ liệu DB):
docker compose down
```
