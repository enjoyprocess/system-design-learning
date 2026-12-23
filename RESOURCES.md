# System Design Resources

## Knowledge

- [GitHub: _The System Design Primer_ by Donne Martin](https://github.com/donnemartin/system-design-primer)
  Kho tàng mở chuẩn mực nhất để bắt đầu: bao quát các building blocks (Load Balancer, CDN, Cache, SQL/NoSQL), cách giải các bài toán phỏng vấn và bộ câu hỏi ôn tập. Dùng cho: Giai đoạn 1 & 2 (nắm các khối kiến trúc cơ bản và khung phỏng vấn).
- [Book: _Designing Data-Intensive Applications (DDIA)_ by Martin Kleppmann](https://dataintensive.net/)
  "Kinh thánh" về bản chất hệ thống phân tán và dữ liệu. Không dạy mẹo phỏng vấn mà giải thích sâu *vì sao* database, replication, partitioning, transaction và consensus hoạt động như vậy. Dùng cho: Giai đoạn 2 & 3 khi cần hiểu sâu bản chất để trả lời câu hỏi Deep Dive.
- [Book & Site: _System Design Interview – An Insider's Guide (Vol 1 & 2)_ by Alex Xu (ByteByteGo)](https://bytebytego.com/)
  Minh họa trực quan, đi từng bước từ 1 server lên hàng triệu người dùng và giải chi tiết các bài toán phỏng vấn phổ biến (Rate Limiter, Consistent Hashing, Notification System, News Feed). Dùng cho: Giai đoạn 1, 3 & 4.
- [Guide: _System Design in a Hurry_ by Hello Interview](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction)
  Tài liệu thực chiến tập trung vào quy trình 45 phút phỏng vấn, cách giao tiếp với interviewer và các pattern thiết kế hiện đại. Dùng cho: Giai đoạn 3 & 4 (luyện phỏng vấn).
- [Archive: _High Scalability_](https://highscalability.com/)
  Tổng hợp kiến trúc thực tế của các công ty công nghệ lớn (Netflix, Uber, WhatsApp, Discord). Dùng cho: Mở rộng góc nhìn thực tế khi phân tích case study.
- [Article: "Timeouts, retries, and backoff with jitter" by Marc Brooker (Amazon Builders' Library)](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
  Chuẩn mực thực chiến từ AWS về cách thiết kế Timeout, Retry Budget, Exponential Backoff + Full Jitter và Idempotency. Dùng cho: Bài 0002 & mọi thiết kế Client-Server / Microservices.
- [Book: _High Performance Browser Networking_ by Ilya Grigorik](https://hpbn.co/)
  Tài liệu mở kinh điển về TCP, TLS, HTTP/2, HTTP/3 (QUIC), WebSockets, SSE và tối ưu mạng di động. Dùng cho: Bài 0002 & phần Hybrid Mobile-Backend.
- [Docs: _Redis Documentation — Key Eviction & Caching Patterns_](https://redis.io/docs/latest/develop/reference/eviction/)
  Tài liệu chính thức từ Redis về cơ chế đào thải bộ nhớ (LRU, LFU, TTL), `SET NX EX` distributed lock và các pattern bộ nhớ đệm phân tán. Dùng cho: Bài 0004 & DroidPulse Lab v2.

## Wisdom (Communities)

- [r/systemdesign](https://www.reddit.com/r/systemdesign/)
  Cộng đồng chuyên thảo luận các bài toán kiến trúc, review sơ đồ thiết kế và mổ xẻ trade-offs. Dùng khi: Bạn muốn đăng thiết kế của mình lên để nhận phản biện thực tế.
- [r/ExperiencedDevs](https://www.reddit.com/r/ExperiencedDevs/)
  Cộng đồng kỹ sư giàu kinh nghiệm thảo luận về những va vấp thực tế trong distributed systems và phỏng vấn. Dùng khi: Tìm hiểu các tình huống lỗi thực tế (post-mortems, scaling bottlenecks).
- [Discord: ByteByteGo / System Design Communities](https://bytebytego.com/)
  Nơi tìm bạn luyện Mock Interview (phỏng vấn thử) chéo 1-1.
