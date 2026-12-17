# Nền tảng Android System và xuất phát điểm CRUD ở Backend

Học viên hiện làm việc trong mảng Android System và đã nắm CRUD cơ bản, nhưng mới bắt đầu với các hệ thống phân tán (Distributed Systems) ở phía Backend.

## Implications
- Không cần giải thích lại các khái niệm khoa học máy tính cơ bản (thread, process, queue, cache trong bộ nhớ, SQL cơ bản).
- Có thể bắc cầu cực nhanh từ kiến trúc Android System sang Distributed Systems:
  - `Handler / Looper / MessageQueue` (Android) ↔ `Asynchronous Message Queue` (Kafka / RabbitMQ)
  - `Binder IPC & ServiceManager` (Android) ↔ `RPC (gRPC) & Service Discovery` (Microservices)
  - `LruCache / Memory vs Disk cache` (Android) ↔ `Distributed Cache (Redis) & Cache Eviction`
  - `ANR (Application Not Responding) & Watchdog` ↔ `Timeouts, Heartbeats, Circuit Breaker & Cascading Failures`
- Cần tập trung lấp khoảng trống về **Network Fallacies** (mạng có độ trễ, mất gói tin, đứt kết nối), **Multi-node Data Consistency** (Replication, Sharding, CAP), và **Khung trả lời phỏng vấn System Design**.
