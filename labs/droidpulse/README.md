# DroidPulse Lab v1 — Nginx L7 Load Balancer + Stateless FastAPI + PostgreSQL

Mục tiêu Lab v1 (Tuần 3):
- Tách tầng Web (`api-1`, `api-2`) và DB (`postgres`).
- Dùng **Nginx** làm **Layer 7 Load Balancer** phân phối theo **Round Robin** và tự động **failover** khi 1 node sập.
- Kiểm chứng **Idempotency** (`ON CONFLICT (event_id) DO NOTHING`) khi Android client retry `POST /v1/crashes`.

## 1. Khởi chạy hệ thống
```powershell
cd d:\system_design_learning\labs\droidpulse
docker compose up -d --build
docker compose ps
```

## 2. Chạy test Round Robin & Idempotency
```powershell
python test_lab_v1.py
```
Kết quả mong đợi:
- 10 request `GET /v1/config` được chia đều **5 cho `api-1`**, **5 cho `api-2`**.
- 2 lần `POST /v1/crashes` cùng `event_id`: lần 1 có `deduplicated=False`, lần 2 có `deduplicated=True`.

## 3. Thử nghiệm Failover thực tế (tắt nóng 1 node)
```powershell
docker compose stop api-1
python test_lab_v1.py
```
Quan sát: Toàn bộ 10 request vẫn trả `HTTP 200` (zero-downtime đối với người dùng!) và tự động dồn sang `api-2`.

## 4. Bật lại node & Dọn dẹp
```powershell
docker compose start api-1
# Khi học xong muốn tắt toàn bộ (thêm -v nếu muốn xóa luôn dữ liệu DB):
docker compose down
```
