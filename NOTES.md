# Working Notes & User Preferences

- **Ngôn ngữ ưu tiên:** Tiếng Việt (giữ nguyên các thuật ngữ chuyên ngành tiếng Anh chuẩn như *Load Balancer, Latency, Throughput, Sharding, Replication, Idempotency* để phục vụ phỏng vấn).
- **Giao diện tài liệu (HTML Lessons & Reference):** Toàn bộ các bài học (`./lessons/*.html`) và tài liệu tham khảo (`./reference/*.html`) **mặc định hiển thị ở chế độ Dark Mode** (quản lý tập trung qua `./assets/style.css`, vẫn giữ giao diện sáng khi in `@media print`).
- **Nền tảng của học viên:**
  - Đang làm trong mảng **Android System** (nên rất quen thuộc với các khái niệm hệ điều hành / thiết bị như Binder IPC, Handler/Looper/MessageQueue, Zygote, Service lifecycle, SQLite, LruCache, ANR/Watchdog, giới hạn RAM/pin/mạng).
  - Đây là một **lợi thế cực lớn** (superpower): Hầu hết các khái niệm trong Distributed Systems chỉ là việc đưa các khái niệm của Operating System / Android System từ *1 máy (inter-process)* ra *nhiều máy qua mạng (inter-node)*. Luôn dùng phép tương đồng (analogy) từ Android System sang Backend để giúp học viên hiểu bản chất ngay lập tức!
  - Ở mảng Backend/Distributed Systems: Mới ở mức Junior / CRUD cơ bản.
- **Các quyết định thiết kế lộ trình v2 (đã chốt với học viên):**
  - **Định hướng (Track):** **Hybrid** — học đầy đủ Backend Distributed Systems (không để hổng kiến thức nền tảng) kết hợp thế mạnh Mobile/Android System Design.
  - **Mô hình học tập:** Lộ trình Xoắn ốc (Spiral) 16 tuần, nhịp độ 30–60 phút/ngày; tách rõ **Core Tier** (80% phỏng vấn dùng) và **Deep-Dive Tier** để tránh quá tải.
  - **Dự án xương sống xuyên suốt:** **DroidPulse** (`./labs/droidpulse/`) — nền tảng Device Telemetry, Crash Reporting & Remote Config/Push cho hàng triệu thiết bị Android.
  - **Ngôn ngữ & Stack thực hành:** **Python (FastAPI) + Docker Compose**. Không dùng Rust ở giai đoạn đầu vì học viên chưa có nền tảng Rust (tránh tốn 80% thời gian vật lộn với borrow checker/async thay vì học kiến trúc). Có thể cân nhắc viết lại 1 module độc lập bằng Rust sau Tuần 8 nếu muốn.
  - **Phương pháp kiểm tra & rèn phản xạ phòng thi:** Mỗi bài học có bài tập **Architecture Debugging (Chẩn đoán lỗi kiến trúc)**, kết hợp **Mini-Mock 15 phút mỗi 2 tuần** ngay từ Tuần 2 và **2 buổi Full Mock 45 phút** ở Tuần 16.
