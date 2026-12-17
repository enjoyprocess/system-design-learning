# Nắm vững Back-of-the-Envelope Estimation và 3 bước mở rộng cơ bản (Lesson 0001)

Học viên đã hoàn thành xuất sắc phần thực hành của [[0001-from-single-server-to-scale.html]]: tính nhẩm chính xác tải ghi và dung lượng lưu trữ cho bài toán DroidPulse (50M DAU, 2 logs/ngày, 10 KB/log → 1,000 Avg QPS, 3,000 Peak QPS, 1 TB/ngày), đồng thời chẩn đoán đúng cả 3 nút cổ chai cốt lõi trong kịch bản bão 50,000 QPS của DroidPulse v0 (tách Web/DB + Stateless Horizontal Scaling sau Load Balancer + Leader-Follower Replication; chuyển in-memory `dict` session sang Redis; áp dụng Redis Cache-Aside cho Remote Config).

## Evidence
- Tính đúng 100% Write QPS trung bình, Peak Write QPS (3x), và dung lượng lưu trữ 1 ngày.
- Tự đề xuất đúng kiến trúc Stateless Web Tier + Redis Session + Redis Cache-Aside + Load Balancer + Read Replicas trong bài Architecture Debugging.

## Implications
- **Sẵn sàng chuyển sang Tuần 2:** Bài 0002 (Networking & Client-Server Resilience + Mini-Mock #1).
- **Điểm cần bồi đắp ở các tuần tới (ZPD):**
  - *Thứ tự ưu tiên khi bão ghi (Write Storm) & Rủi ro Hot Shard:* Học viên có xu hướng nhảy thẳng sang geo-sharding SQL ngay từ đầu; cần rèn phản xạ đệm tải ghi đột biến bằng **Message Queue (Kafka) + batching** và **Rate Limiting / client-side sampling** trước khi sharding, đồng thời lưu ý geo-sharding dễ gây **Hot Shard** khi rollout bản cập nhật Android theo từng quốc gia (sẽ đào sâu ở Tuần 7–8).
  - *Cache Stampede & Hot Key:* Khi `remote_config` bị cache miss ở mức 50k QPS, hàng chục nghìn request sẽ đập cùng lúc vào DB nếu chưa có cơ chế chống Stampede (sẽ đào sâu ở Tuần 4).
