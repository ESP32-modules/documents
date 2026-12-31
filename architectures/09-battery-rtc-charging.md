# 09 — Pin, sạc và RTC

## Mục tiêu

Đo pin đáng tin, bảo vệ pin khi yếu, khóa di chuyển lúc sạc và giữ giờ cho báo thức ngay cả khi mất Wi-Fi/mất nguồn ngắn.

## Bước 1 — Phần cứng nguồn

- [ ] Pin LiPo/18650 1S mới, có bảo vệ; ghi rõ dung lượng, ngày sản xuất, dòng sạc tối đa.
- [ ] Mạch sạc USB-C đúng mã và đặt dòng sạc ≤ 0.5C.
- [ ] Boost 5V chịu được tải đồng thời của ESP32-S3, loa, màn hình và motor; tách nhánh motor khi cần.
- [ ] MAX17048 đọc % pin; ADC chia áp chỉ là dự phòng nếu dùng.
- [ ] Không sạc pin không bảo vệ; không dùng cell cũ tự xả/phồng cho robot tặng trẻ.

## Bước 2 — Firmware pin/sạc

| Trạng thái | Hành vi |
|---|---|
| Đang sạc | Khóa motor; vẫn chat/OTA nếu cấu hình cho phép |
| Pin < ngưỡng motor | Cắt motor, báo cần sạc |
| Pin < ngưỡng OTA | Hoãn OTA, chờ sạc/đủ pin |
| Pin đầy | Báo đầy, ngắt sạc theo mạch sạc; không tự xả qua tải |
| Đọc pin lỗi | Coi như pin yếu: dừng motor, báo lỗi cảm biến pin |

- [ ] Màn hình/LED hiển thị `charging`, `full`, `low`, `error`.
- [ ] Heartbeat gửi `battery`, `charging`.
- [ ] Ngưỡng có thể cấu hình từ Cloud; giá trị mặc định phải an toàn cho pin thật.

## Bước 3 — RTC + alarm

- [ ] DS3231 là đồng hồ local; NTP là nguồn hiệu chỉnh khi online.
- [ ] Kiểm tra module DS3231 không sạc sai loại pin dự phòng.
- [ ] Alarm có cả bản Cloud (nguồn sự thật) và bản NVS/RTC (chạy offline).
- [ ] Lệch giờ sau mất nguồn phải được đo và ghi vào test log.

## Bước 4 — Test

- [ ] Đo % pin so với đồng hồ ngoài ở 100/50/20%.
- [ ] Pin yếu: motor cắt đúng ngưỡng.
- [ ] Cắm sạc: motor không chạy; rút sạc: trạng thái cập nhật.
- [ ] Cắt nguồn RTC 1 giờ rồi bật lại: alarm sai không quá ngưỡng chấp nhận.

## Đầu ra

- Cấu hình dòng sạc, ngưỡng pin và mã mạch được ghi rõ trong BOM.
- Log test pin/RTC.

## Gate qua bước 10

```text
[ ] Pin đọc được ổn định và cắt motor khi yếu
[ ] Không OTA khi pin thấp
[ ] Alarm đúng giờ khi offline trong khoảng đã test
```
