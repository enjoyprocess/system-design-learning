# Hoàn thành Bài 0003 & thực hành DroidPulse Lab v1 (LB Failover + SPOFs)

Học viên đã chạy thực tế **DroidPulse Lab v1** (`labs/droidpulse/`: Nginx L7 LB + 2 Stateless FastAPI + PostgreSQL) từ [[0003-load-balancing-and-cdn.html]], quan sát trực tiếp hiện tượng khựng lại khi tắt nóng `api-1` và trả lời chính xác cả 2 câu hỏi phản biện kiến trúc.

## Evidence
- Chỉ ra đúng 2 **SPOF** còn lại trong kiến trúc Lab v1 là **PostgreSQL DB** và **Nginx Load Balancer** (cả hai đều chỉ chạy 1 instance duy nhất).
- Tự tay dừng `api-1` và giải thích đúng nguyên nhân request đầu bị khựng: Nginx đang dùng Round Robin kết hợp **Passive Health Check** (`max_fails=2 fail_timeout=5s`), nên phải thử chạm vào node lỗi và đợi fail trước khi đánh dấu tạm loại khỏi pool.

## Implications
- **Điểm nâng cấp tư duy phòng thi (Active vs Passive Health Check):**
  - *Passive Health Check* (Nginx OSS mặc định) phải "hi sinh" 1–2 request thật của user (tốn thêm tối đa `proxy_connect_timeout` rồi mới retry sang node khác qua `proxy_next_upstream`), làm tăng nhẹ `p99 latency` lúc sự cố.
  - Ở production để gần như không khựng khi deploy/restart, người ta kết hợp **Active Health Check** (LB chủ động probe `GET /health` nền) và **Graceful Shutdown / Drain** (báo LB ngưng gửi traffic mới trước khi tắt container).
- **Sẵn sàng chuyển sang Tuần 4:** Bài 0004 (**Distributed Caching — Redis, Eviction, Cache Stampede & Hot Key**) + nâng cấp **DroidPulse Lab v2** (gắn Redis cho `/v1/config` & tự tay tái hiện + vá *Cache Stampede*) + **Mini-Mock #2**.
