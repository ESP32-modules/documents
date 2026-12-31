# 14 — Local Storage 64GB + Offline / Local-First

## Mục tiêu

Robot vẫn hữu ích khi mất Wi-Fi/mất điện/router tắt — và khi có mạng lại thì đồng bộ sạch, không mất việc đã xảy ra lúc offline. Thẻ microSD 64GB là "kho local" của robot; flash 16MB chỉ giữ những thứ sống còn.

> Sơ đồ vận hành trực quan: [ops.html — Mất Wi-Fi vẫn sống bằng local](../dashboard/ops.html#so-do-offline) · [đồng bộ khi có mạng lại](../dashboard/ops.html#so-do-sync) · [thẻ 64GB](../dashboard/ops.html#so-do-storage)

## Hai tầng lưu trữ — nguyên tắc vàng

| Tầng | Dung lượng | Giữ gì | Mất tầng này thì sao |
|---|---|---|---|
| **Flash nội bộ** (NVS + 2 slot OTA) | 16MB | `device_uuid`/`device_token`, Wi-Fi đã lưu, cấu hình boot, alarm tối thiểu, firmware `ota_0`/`ota_1` | Danh tính + firmware — robot **không boot** |
| **microSD 64GB** (FAT32/exFAT qua SDMMC/SPI) | 64GB | Âm thanh cache, ảnh vòng đệm, nhạc người dùng, memory/faces đã đồng bộ, hàng chờ đồng bộ, log | Robot vẫn boot + chạy an toàn; chỉ mất phần offline phụ |

Quy tắc: **thứ nào thiếu là robot không dậy nổi → flash. Thứ dung lượng lớn/tụ xoá được → SD.** Không bao giờ ghi firmware hay token lên SD.

## Chia thư mục trên thẻ SD

```text
/sdcard/
├── audio/            # cache TTS/câu chào/tiếng báo — phát offline không cần Hub
│   ├── greetings/    # câu chào theo tên (sinh khi online, phát lại khi offline)
│   ├── alarms/       # tiếng chuông báo thức đã chọn
│   └── tts-cache/    # câu trả lời lặp lại (theo hash nội dung text)
├── music/            # nhạc/media hợp lệ người dùng nạp sẵn (giới hạn theo dung lượng)
├── camera-ring/      # JPEG tuần tự kiểu vòng đệm — đầy thì xoá ảnh cũ nhất
├── memory/           # facts đã đồng bộ theo từng person_id (bản sao offline của Hub)
├── faces/            # vector khuôn mặt đã đồng bộ (model 512 số ≈ 2KB/người)
├── sync-queue/       # ★ sự kiện offline chờ gửi: alarm_triggered, pin, fact mới...
├── logs/             # log xoay vòng theo ngày/dung lượng
└── ota-staging/      # file .bin đã tải chờ verify SHA256 (xoá ngay sau khi flash xong)
```

## Ngân sách dung lượng (mục tiêu, không chia cứng)

| Hạng mục | Mục tiêu | Ghi chú |
|---|---|---|
| Âm thanh cache (greetings/alarms/tts) | ~16 GB | TTS cache theo hash; câu hiếm dùng lại thì Hub xoá |
| Ảnh camera vòng đệm | ~16 GB | Tự xoá cũ nhất; ưu tiên ảnh có mặt người |
| Nhạc/media người dùng | ~8 GB | Chỉ file hợp lệ; nạp qua Admin/SoftAP portal |
| Memory + faces + sync-queue | ~2 GB | Vector mặt rất nhỏ; facts là text ngắn |
| Log + OTA staging | ~1 GB | Log xoay vòng; staging xoá sau flash |
| **Trống dự phòng** | **~21 GB** | Không khoá cứng theo thư mục — bot tự cân theo dung lượng thật |

## Ba cấp độ khi thẻ sắp đầy (không bao giờ treo)

1. **>80% đầy:** ngừng ghi ảnh vòng đệm mới, chỉ ghi memory/sync-queue/log tối thiểu.
2. **>90% đầy:** xoá ảnh cũ nhất + TTS cache ít dùng nhất trước (ảnh/tài nguyên giải trí đi trước).
3. **100% đầy:** bỏ qua ghi media tạm; sync-queue và alarm vẫn ghi được vì ưu tiên cao nhất — nếu vẫn không ghi được nữa thì đánh dấu `storage_full` trong heartbeat lần online tới.

**Không bao giờ** xoá để lấp đầy: identity/token (ở flash), alarm đang chờ reo, sự kiện chưa ack trong sync-queue.

## Offline chạy được / phải chờ mạng — ranh giới trung thực

| Chạy local (không chờ mạng) | Phải chờ mạng |
|---|---|
| Báo thức/hẹn giờ bằng RTC DS3231 + bản sao NVS | Chat DeepSeek, search tin mới |
| Né vật cản ToF/bumper: dừng → lùi → quay (FSM trên ESP32-S3) | STT/TTS mới, nhận diện khuôn mặt trên Hub |
| Phát nhạc/câu chào/tiếng báo đã cache trên SD | Nhận lệnh OTA/config mới từ Hub |
| Pin/sạc, khoá motor khi sạc, cắt motor khi pin yếu | Tải firmware mới |
| Chào người quen bằng facts đã đồng bộ | Enroll mặt mới |

Màn hình luôn hiện mặt `offline` khi mất mạng — robot không giả vờ online. Tự reconnect có backoff; có mạng lại thì đồng bộ NTP trước rồi mới heartbeat.

## Đồng bộ khi có mạng lại (sync-queue)

```text
1) Nối Wi-Fi đã lưu (NVS) → đồng bộ NTP → heartbeat {storage_used, queue_pending}
2) Robot đẩy sync-queue theo thứ tự cũ → mới; mỗi sự kiện có event_id duy nhất
3) Hub nhận theo event_id — trùng thì bỏ qua (không tạo alarm/fact đôi)
4) Hub gửi lại lệnh còn hiệu lực + alarm/config mới nhất → robot ghi đè bản local
5) Sự kiện đã ack → xoá khỏi sync-queue; OTA (nếu có) chỉ chạy sau bước này
```

Chi tiết giao thức: [architectures/04 — Cloud Hub + giao thức](../architectures/04-cloud-hub-protocol.md).

## Mất thẻ / thẻ hỏng giữa chừng

- Robot vẫn boot từ flash, hiện `error` ở module storage, các module còn lại chạy bình thường (mất nhạc cache + ảnh vòng đệm, giữ nguyên alarm/motion/pin).
- Heartbeat báo `storage: missing|full|error` để Admin biết mà thay thẻ.
- Thay thẻ mới: robot tự tạo lại cấu trúc thư mục, Hub đồng bộ lại memory/faces/audio cache khi online.

## Phát hành firmware mới bằng GitHub (tóm tắt)

GitHub Release là kho chứa `.bin`; Hub chỉ quyết định robot nào tải bản nào — xem [architectures/10](../architectures/10-versioning-ota-uuid.md) và mục 5.1 trong [07-power-safety-ota.md](07-power-safety-ota.md).

```text
tag v1.2.4 → GitHub Actions build bot-v1.2.4.bin + SHA256 + version.json
→ Admin chọn đúng 1 UUID → Hub tạo lệnh OTA {url GitHub, sha256, command_id}
→ Robot tải từ GitHub, verify SHA256, ghi slot rảnh, boot thử → rollback nếu lỗi
```

`version.json` latest chỉ là manifest mặc định để tham khảo; **lệnh theo UUID mới là quyền quyết định nâng cấp**.

## Kiểm chứng

- [ ] Tắt Wi-Fi → alarm vẫn reo đúng giờ (RTC+NVS), màn hình hiện offline
- [ ] Trong lúc offline làm vài việc (alarm reo, pin tụt) → bật lại Wi-Fi → Hub nhận đủ, không trùng
- [ ] Tháo thẻ SD → robot vẫn boot, alarm/motion chạy, báo lỗi storage
- [ ] Đổ đầy thẻ giả lập → ảnh cũ bị xoá trước, sync-queue không mất
- [ ] Thẻ mới trống → robot tự tạo cấu trúc thư mục, đồng bộ lại khi online
