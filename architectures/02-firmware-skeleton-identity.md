# 02 — Firmware khung + danh tính thiết bị

## Mục tiêu

Dựng khung ESP-IDF chạy ổn định, có log, có cấu hình NVS và danh tính riêng cho từng robot. Bước này quyết định robot có nhận diện được từ xa và OTA theo UUID hay không.

## Bước 1 — Tạo project ESP-IDF

```text
firmware/
  main/
    app_main.c
    wifi_provision.*
    ws_client.*
    camera.*
    audio.*
    display.*
    motion.*
    battery.*
    rtc_alarm.*
    music_player.*
    ota.*
    device_identity.*
  partitions.csv
  sdkconfig.defaults
```

- [ ] Dùng ESP-IDF chính thức cho OTA/NVS/Wi-Fi provisioning.
- [ ] Partition table từ bản đầu tiên: `nvs`, `otadata`, `ota_0`, `ota_1`. Hai slot OTA đủ lớn cho app tương lai (flash 16MB: mỗi slot 6MB, factory 3MB dự phòng nạp USB).
- [ ] **microSD 64GB** là kho local (không phải nơi chứa firmware/token): audio cache, ảnh vòng đệm, nhạc, memory/faces đã đồng bộ, `sync-queue`, log. Mất thẻ → robot vẫn boot từ flash. Chi tiết: [docs/14](../docs/14-local-storage-64gb.md).
- [ ] Bật log theo module, watchdog, in `fw` + `protocol` lúc boot.

## Bước 2 — Thiết kế NVS

| Namespace | Key | Ghi chú |
|---|---|---|
| `wifi` | `wifi_ssid`, `wifi_pass`, `backend_url` | Có thêm bản backup cấu hình cũ |
| `device` | `device_uuid`, `device_token` | Chỉ ghi lúc sản xuất; reset Wi-Fi không xóa |
| `cfg` | `bot_name`, `locale`, `volume`, `speed_cap` | Có thể cập nhật từ Cloud sau |
| `alarm` | lịch đã đặt | Đồng bộ với Cloud, vẫn chạy khi offline |

Quy tắc:

- Token trong NVS là secret của thiết bị; **không commit token vào git**.
- Server lưu hash của token, không lưu token gốc trong DB.
- Factory reset Wi-Fi chỉ xóa namespace `wifi`, giữ `device`.

## Bước 3 — Sinh danh tính khi sản xuất

```text
uuid  = UUIDv4 mới cho từng robot
token = secret ngẫu nhiên dài ≥ 32 byte
```

- [ ] Ghi uuid/token vào NVS qua quy trình flash/NVS riêng.
- [ ] Lưu bảng sản xuất ngoài repo: nhãn thân thiện ↔ uuid ↔ ngày sản xuất ↔ fw đầu.
- [ ] Dán nhãn robot: tên AP + mật khẩu AP + uuid rút gọn/QR.
- [ ] Kiểm tra robot không dùng chung token với con khác.

## Bước 4 — Khung runtime

```text
boot → đọc NVS → log reset_reason/heap/fw/protocol
     → khởi tạo display/camera/audio/motion/battery
     → vào Wi-Fi flow (bước 03)
     → kết nối Cloud (bước 04)
```

- [ ] Lỗi khởi tạo từng module không làm sập toàn bộ; log rõ module lỗi.
- [ ] Có safe state: motor dừng khi khởi tạo cảm biến thất bại.
- [ ] Gửi heartbeat chứa `fw`, `protocol`, pin, uptime, reset reason, heap, crash count.

## Đầu ra

- Firmware chạy được trên bàn, boot sạch, có log.
- Một robot có uuid/token riêng và dữ liệu NVS đúng namespace.
- Partition dual-OTA đã có từ bản đầu.

## Gate qua bước 03

```text
[ ] Mỗi robot một uuid/token, không trùng
[ ] Xóa Wi-Fi không mất danh tính thiết bị
[ ] Firmware có 2 slot OTA
[ ] Boot lỗi từng module được log, motor ở trạng thái dừng
```
