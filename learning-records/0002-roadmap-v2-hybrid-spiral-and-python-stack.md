# Chuyển sang lộ trình Xoắn ốc Hybrid trên dự án xương sống DroidPulse (Python/FastAPI)

Học viên đã thống nhất tái cấu trúc kế hoạch học tập sang mô hình **Spiral Hybrid**: giữ trọn vẹn phần lõi Distributed Backend System Design (không làm hổng kiến thức), kết hợp chiều sâu Mobile/Android System, đồng thời neo toàn bộ thực hành vào một dự án xương sống duy nhất là **DroidPulse** (`./labs/droidpulse/`) dùng **Python (FastAPI) + Docker Compose**. Quyết định cũng tạm gác việc học Rust song song để bảo vệ băng thông nhận thức (working memory) ở mức 30–60 phút/ngày.

- **Liên kết:** [[MISSION.md]]
- **Implications:**
  - Mọi bài học lý thuyết mới đều phải gắn trực tiếp vào việc giải quyết một nút cổ chai cụ thể của **DroidPulse** (từ 100 QPS → 100k+ QPS), không dạy rời rạc kéo dài 8 tuần đầu.
  - Phân tách rõ **Core Tier** và **Deep-Dive Tier** (đặc biệt trong Giai đoạn 2: Replication, Sharding, Storage Internals) để tránh quá tải.
  - Đưa **Architecture Debugging** vào bài học và tổ chức **Mini-Mock 15 phút mỗi 2 tuần** bắt đầu ngay từ Tuần 2.
  - Toàn bộ code minh họa và lab Docker Compose sử dụng **Python (FastAPI)**; chỉ xem xét tách 1 module nhỏ sang Rust sau Tuần 8 nếu học viên vẫn có nhu cầu.
