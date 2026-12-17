# Mission: System Design (Hybrid Mobile/Android + Distributed Backend Mastery)

## Why
Vượt qua vòng phỏng vấn System Design (cả mảng **Distributed Backend thuần** lẫn **Hybrid Mobile/Android System**) tại các công ty sản phẩm lớn / Big Tech, không để hổng kiến thức hệ thống phân tán cốt lõi và làm chủ tư duy thiết kế từ thiết bị đầu cuối đến hạ tầng backend.

## Success looks like
- Tự tin dẫn dắt buổi phỏng vấn System Design 45 phút (Backend & Hybrid Mobile-Backend) theo khung 4 bước chuẩn (Clarify & Estimate → High-Level Design → Deep Dive → Wrap Up).
- Tự tay xây dựng và tiến hóa xuyên suốt dự án xương sống **DroidPulse** (`./labs/droidpulse/`, Python FastAPI + Docker Compose) từ **100 QPS → 100,000+ QPS** qua đủ các tầng: Nginx Load Balancer, Redis Cache, PostgreSQL Read Replicas, Kafka/Message Queue, và Redis Lua Rate Limiter.
- Vượt qua định kỳ các bài **Mini-Mock / Architecture Debugging (15 phút)** mỗi 2 tuần và hoàn thành **2 buổi Full Mock Interview 45 phút** ở Tuần 16 (1 đề Backend thuần + 1 đề Hybrid Mobile-Backend).
- Liên hệ nhuần nhuyễn thế mạnh Android System (Binder IPC, Looper/MessageQueue, LruCache, ANR/Watchdog, Offline-first/Battery) sang kiến trúc Distributed Systems.

## Constraints
- **Lộ trình:** 16 tuần (3–6 tháng), nhịp độ ổn định **30–60 phút/ngày**, học theo mô hình **Xoắn ốc (Spiral)** — chia rõ **Core Tier** (bắt buộc cho phỏng vấn) và **Deep-Dive Tier**.
- **Stack thực hành:** **Python (FastAPI) + Docker Compose** cho toàn bộ chuỗi Lab **DroidPulse** để tập trung tối đa vào tư duy kiến trúc và kiểm chứng tải.
- **Điểm xuất phát:** Đã nắm CRUD cơ bản và có nền tảng Android System; mới bắt đầu với Distributed Systems phía Backend.

## Out of scope
- Học **Rust** song song từ con số 0 trong Giai đoạn 1–2 (Tuần 1–8) để tránh quá tải nhận thức (cognitive overload). Chỉ cân nhắc viết lại 1 module độc lập (như Rate Limiter hoặc Consistent Hashing) bằng Rust sau Tuần 8 hoặc tách thành workspace riêng.
- Đi sâu vào Big Data Analytics chuyên biệt (Spark, Hadoop internals) hoặc vận hành hạ tầng production phức tạp (Kubernetes hardening, Terraform multi-cloud) trước khi vững Core System Design.
