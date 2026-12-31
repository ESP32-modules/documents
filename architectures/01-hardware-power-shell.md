# 01 — Phần cứng, nguồn điện, vỏ

## Mục tiêu

Dựng robot trên bàn đủ tin cậy để chạy firmware: camera/audio/motor/cảm biến/pin hoạt động độc lập, trước khi đóng vỏ và giao người.

Tham chiếu hình dự kiến: `assets/de47269f-4bad-4e31-897c-daa27da8b646.jpg`.

## Bước 1 — Chốt BOM thật

- [ ] Mỗi dòng ghi mã cụ thể, shop, giá, số lượng, ETA, trạng thái mua.
- [ ] ESP32-S3 có PSRAM + Flash đủ dual-OTA.
- [ ] Camera OV5640/OV2640, INMP441, MAX98357A + loa, TFT, TB6612FNG/DRV8833.
- [ ] VL53L0X phía trước; nếu dùng 2 con phải có `XSHUT` để đổi địa chỉ I2C.
- [ ] Bumper switch + vật liệu đệm mềm.
- [ ] Pin 1S mới sản xuất + mạch sạc USB-C có bảo vệ + boost đủ tải + MAX17048.
- [ ] DS3231 cho RTC; kiểm tra module không sạc sai pin dự phòng.
- [ ] Nút giữ 5 giây, công tắc nguồn, LED trạng thái.
- [ ] JST/dây, tụ hóa + tụ gốm chống nhiễu motor, điện trở kéo/mạch chia áp nếu cần.
- [ ] Polyfuse/cầu chì tự hồi ở nhánh motor.

## Bước 2 — Kiểm tra nguồn trước khi nối tải lớn

```text
Pin 1S → mạch sạc/boost 5V → ESP32-S3 + loa
                         └→ TB6612 → 2 motor N20
```

- [ ] Đo dòng tối đa khi: Wi-Fi phát, camera chạy, loa kêu to, 2 motor khởi động.
- [ ] Nếu boost 5V/2A sụt áp/reset: tăng công suất boost hoặc tách nhánh motor.
- [ ] Có tụ hóa lớn sát driver motor; tụ 100nF ở hai đầu motor.
- [ ] Không dựa diode nối tiếp làm giảm áp sạc một cách mù quáng; tính lại đường sạc dock/USB-C.
- [ ] Đặt dòng sạc ≤ 0.5C cho pin LiPo; ghi rõ vào BOM và cấu hình phần cứng.

## Bước 3 — Bench test từng cụm

| Cụm | Test | Đạt khi |
|---|---|---|
| ESP32-S3 | Boot + log + Wi-Fi scan | Không reset 30 phút |
| Camera | Chụp/stream JPEG | Ảnh rõ, không vỡ khung |
| Mic/loa | Thu 10 giây rồi phát lại | Rõ tiếng, không hú |
| Màn hình | 6 trạng thái online/setup/update/sleep/offline/error | Vẽ đúng, không nhiễu |
| Motor | Tiến/lùi/quay/dừng | Đúng chiều, dừng ngay khi bumper nhấn |
| ToF | Đưa vật lại gần | Giảm tốc → dừng → lùi → quay |
| Pin/sạc | Đọc %, cắm sạc, đầy | Sai số nhỏ, tự ngắt đúng |
| RTC | Cắt nguồn 1 giờ | Sai lệch nhỏ, đủ dùng alarm |
| Nút cứu hộ | Giữ 5 giây | Vào SoftAP cấu hình |

## Bước 4 — Vỏ theo hình dự kiến

- [ ] Camera có cửa sổ riêng, hơi lõm, không nằm sau kính màn hình.
- [ ] ToF ở cằm/bumper dưới, có cửa sổ IR phù hợp; bumper mềm chạy ngang.
- [ ] Mic có lỗ nhỏ + lưới chắn bụi, tránh xa motor.
- [ ] Loa có khe thoát âm ở hông/sau; tai mèo làm light-pipe LED.
- [ ] Đáy máy có lỗ nút pinhole, công tắc nguồn, cổng USB-C, nhãn AP + UUID.
- [ ] Đo kích thước thật của board/màn/pin/motor trước khi xuất file in.
- [ ] Tách vỏ thành chi tiết màu để thay thế khi nứt/trầy.
- [ ] Dock pogo-pin để Phase 2; MVP sạc USB-C.

## Đầu ra

- BOM đóng băng + sơ đồ nguồn/nối dây.
- Log test bench từng cụm.
- File vỏ đã đo lại theo linh kiện thật.

## Gate qua bước 02

```text
[ ] Không reset khi chạy đồng thời camera + Wi-Fi + loa + motor
[ ] ToF/bumper dừng được
[ ] Nút 5 giây mở AP được
[ ] Pin mới, mạch sạc có mã và dòng sạc rõ ràng
```
