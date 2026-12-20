# Hoàn thành Mini-Mock #1 (Lesson 0002) — Vững Backoff/Jitter & gRPC, đính chính bẫy SSE trên Android background

Học viên đã hoàn thành **Mini-Mock #1** trong [[0002-networking-and-client-resilience.html]]. Nắm chắc hướng xử lý cho (b) **Thundering Herd → Exponential Backoff + Full Jitter** và (c) **HTTP/1.1 JSON nội bộ → gRPC**, đồng thời nhận diện đúng bản chất truyền tải một chiều của **SSE**.

## Evidence
- (b) Chỉ ra đúng nguy cơ sập server do Thundering Herd khi fixed retry 1s và đề xuất Exponential Backoff + Full Jitter.
- (c) Đề xuất đúng gRPC cho giao tiếp nội bộ giữa các microservices.
- (a) Nhận diện đúng hướng 1 chiều (Server → Client) nhưng đề xuất **SSE** để đẩy lệnh xuống 2 triệu thiết bị Android đang tắt màn hình / chạy nền.

## Misconception Corrected
- **Bẫy SSE cho background mobile:** SSE vẫn giữ một kết nối HTTP/TCP mở liên tục (persistent connection) giống WebSocket. Với 2 triệu thiết bị Android chạy nền, hệ điều hành (**Doze / App Standby**) vẫn sẽ ngắt mạng, gây hao pin, và Backend vẫn phải gánh 2 triệu stateful sockets.
- **Cách tách chuẩn:** Dùng **SSE** cho **Live Crash Dashboard** (trình duyệt web kỹ sư), và dùng **FCM / APNs** (Push Notification) để đánh thức 2 triệu thiết bị Android khi app ở nền.

## Implications
- **Điểm cần củng cố (interview polish):**
  - Với (b), luôn nói kèm **Idempotency-Key (`event_id`)** cho lệnh `POST` khi retry, giới hạn số lần retry/Retry Budget, và trên Android dùng `WorkManager` / local queue thay vì vòng lặp `while` chặn thread/tốn pin.
  - Với (c), ngoài việc đổi sang **gRPC + Protobuf**, cần đặt câu hỏi ngược về kiến trúc: *tại sao một request lại cần 20 lời gọi đồng bộ nội bộ?* (cảnh giác với *chatty microservices* làm cộng dồn latency và giảm availability).
- **Sẵn sàng chuyển sang Tuần 3:** Bài 0003 (Load Balancing L4 vs L7, CDN) & khởi tạo **DroidPulse Lab v1** (Nginx + 2 FastAPI instances + PostgreSQL qua Docker Compose).
