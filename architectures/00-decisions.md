# 00 — Quyết định kiến trúc

## Mục tiêu

Chốt các ranh giới không được đổi sau khi đã giao robot. Các quyết định này ảnh hưởng trực tiếp tới firmware, OTA và khả năng sửa từ xa.

## Checklist quyết định

- [ ] **Một MCU chuẩn:** ESP32-S3 duy nhất trong mỗi robot. Board S3 gánh camera, audio, màn hình, Wi-Fi, motor, ToF, pin.
- [ ] Nếu thử nghiệm dùng thêm ESP32-C3 phụ: ghi rõ C3 chỉ là bản dev. Bản giao người dùng phải về 1 MCU, **trừ khi** đã có quy trình S3 flash C3 qua UART + verify + rollback + test đứt cáp.
- [ ] **Bot = thân, Cloud = não:** ESP32 làm thu/phát, di chuyển, tránh vật cản, alarm/nhạc local. Cloud làm DeepSeek, STT/TTS, face, memory, search, lịch, kho firmware.
- [ ] **Không hardcode secret:** DeepSeek key chỉ ở Cloud `.env`. Mỗi robot một `device_uuid` + `device_token`, lưu NVS riêng, phát hành bằng quy trình sản xuất.
- [ ] **Server quyết định OTA:** GitHub/R2/VPS chỉ chứa file `.bin`. Backend gán bản firmware cho từng UUID. Bot không tự lấy `latest.json` chung cho mọi con.
- [ ] **Protocol thống nhất:** `device_uuid`, `device_token`, `fw`, `protocol`, message Hub→Bot là `speak`. Từ bỏ các tên lẫn lộn kiểu `device_id`/`reply`.
- [ ] **Chạy local khi phát triển, cloud khi bàn giao:** dev dùng Hub PC/IP LAN; bản tặng dùng domain Internet `wss://` + `https://`. Không bàn giao robot trỏ về `192.168.x.x` nhà dev.
- [ ] **Ngôn ngữ chính:** chốt VI mặc định; EN tùy chọn sau. Persona, prompt, nhãn UI ghi rõ ngôn ngữ này.
- [ ] **Bốn repo độc lập:** `project-plan` chỉ chứa tài liệu; `esp32-firmware`, `cloud-hub`, `iot-bot-web` sở hữu từng runtime. Cây thư mục, contract và vị trí secret tuân thủ [docs/12-project-structure.md](../docs/12-project-structure.md).

## Đầu ra

- Bảng quyết định đã chốt trong BOM/firmware config.
- Nếu còn phương án 2 MCU: thêm phụ lục quy trình flash/rollback MCU phụ trước khi mua số lượng.

## Gate qua bước 01

```text
[ ] Đã ghi rõ: 1 MCU chuẩn mang đi tặng
[ ] Đã ghi rõ: Cloud là nguồn sự thật của release/config/command
[ ] Không còn secret nào nằm trong source firmware
```
