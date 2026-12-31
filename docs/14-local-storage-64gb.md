# 14 — Local Storage 64GB + Offline / Local-First (chi tiết)

## Mục tiêu

Robot vẫn hữu ích khi mất Wi-Fi/mất điện/router tắt — và khi có mạng lại thì đồng bộ sạch, không mất việc đã xảy ra lúc offline. Thẻ microSD 64GB là "kho local" của robot; flash 16MB chỉ giữ những thứ sống còn.

> Sơ đồ trực quan: [ops.html — offline](../dashboard/ops.html#so-do-offline) · [đồng bộ](../dashboard/ops.html#so-do-sync) · [bảng chi tiết quota/flash/manifest](../dashboard/ops.html#chi-tiet-local)

## 1. Hai tầng lưu trữ — nguyên tắc vàng

| Tầng | Dung lượng thật | Giữ gì | Mất tầng này thì sao |
|---|---|---|---|
| **Flash nội bộ** (NVS + 2 slot OTA) | 16 MiB | `device_uuid`/`device_token`, Wi-Fi đã lưu, cấu hình boot tối thiểu, alarm mirror, firmware `ota_0`/`ota_1` | Danh tính + firmware — robot **không boot** |
| **microSD 64GB** (FAT32 qua SDMMC/SPI) | 64 GB quảng cáo = **59,6 GiB**; dùng được ~58 GiB sau FAT32 | Âm thanh cache, ảnh vòng đệm, nhạc người dùng, memory/faces đã đồng bộ, hàng chờ đồng bộ, log | Robot vẫn boot + chạy an toàn; chỉ mất phần offline phụ |

Quy tắc: **thứ nào thiếu là robot không dậy nổi → flash. Thứ dung lượng lớn/tự xoá được → SD.** Không bao giờ ghi token hay firmware đang chạy lên SD. Mọi quota bên dưới tính bằng GiB trên dung lượng dùng được ~58 GiB — **không lấy 64 GiB làm ngân sách** (sai lệch ~7%).

## 2. Flash 16 MiB — bản đồ partition (đã align 64 KiB cho app)

| Offset | Partition | Kích thước | Vai trò |
|---|---|---|---|
| `0x8000` | partition table | 4 KiB (ESP-IDF tự quản) | — |
| `0x9000` | `nvs` | **64 KiB** | `device` (uuid/token), `wifi`, `cfg`, `alarm` mirror, `sys` (counter chống trùng sync) |
| `0x19000` | `phy_init` | 4 KiB | RF cal |
| `0x1A000` | `otadata` | 8 KiB | Chọn slot OTA đang boot |
| `0x20000` | `factory` | **3 MiB** | Ảnh gốc nạp USB lần đầu/cứu hộ — **không** phải đích OTA thường |
| `0x320000` | `ota_0` | **6 MiB** | Slot A |
| `0x920000` | `ota_1` | **6 MiB** | Slot B |
| `0xF20000` | *(trống cuối flash)* | ~896 KiB | Dự trữ cho `coredump`/`nvs_keys` khi bật Secure Boot/flash encryption sau này |

Hệ quả bắt buộc:

- **File `.bin` phát hành phải ≤ 6 MiB** (trừ header/OTA metadata vài chục KiB) — CI fail nếu vượt, không "gần vừa" rồi tràn lúc flash.
- Hai slot OTA **bằng cỡ nhau** từ bản đầu. Đổi partition sau khi đã giao robot = không OTA qua được (partition table chỉ ghi cùng factory/USB) → chốt layout này trước lô tặng đầu tiên.
- NVS 64 KiB (không phải 24 KiB như bản nháp đầu): namespace `alarm` mirror tăng theo số lịch, cần chỗ cho wear-leveling của chính NVS.
- App đang chạy được đánh dấu hợp lệ bằng `esp_ota_mark_app_valid_cancel_rollback()` **sau** khi tự kiểm tra xong (Wi-Fi↔Hub, motor dừng được, cảm biến pin đọc được) — chưa mark mà crash-loop thì bootloader tự rollback.

## 3. Thẻ SD — định dạng và giới hạn thật

- **FAT32 trên ESP-IDF** (`esp_vfs_fat`): file tối đa < 4 GiB/file, hàng nghìn file/thư mục là ổn, nhưng cụm 32 KiB (mặc định cho thẻ lớn) làm hao phí mỗi file nhỏ ~16 KiB trung bình — 10.000 file nhỏ lãng phí ~160 MiB. Vì vậy dữ liệu dạng dòng (facts, sync, log) **gộp JSONL theo segment**, không tạo 1 file/sự kiện.
- Thẻ 64GB xuất xưởng hay ở exFAT (chuẩn SDXC > 32GB). ESP-IDF VFS FAT đọc/ghi exFAT không phải đường chính → robot **tự format FAT32 lần đầu** nếu thẻ trắng/exFAT/sai định dạng, có xác nhận trên màn hình (format = mất dữ liệu thẻ, chỉ xảy ra trước khi giao).
- Mua thẻ **A2/high-endurance**, tránh thẻ rẻ trôi nổi: robot ghi sync/log liên tục, thẻ thường mòn và corrupt sớm. Ghi chú ngày lắp thẻ vào bảng sản xuất để thay định kỳ.

## 4. Chia thư mục + quota cứng (tổng cap ≈ 45 GiB, chừa ~13 GiB trống)

| Thư mục | Nội dung | Quota | Tự xoá theo | Ước lượng thật |
|---|---|---|---|---|
| `audio/greetings/` | Câu chào theo tên (Hub sinh khi online) | chung 4 GiB | LRU theo lần phát | Mỗi câu MP3 ~5–15 giây ≈ 80–240 KB |
| `audio/alarms/` | Tiếng chuông đã chọn | chung 4 GiB | Không tự xoá khi đang gắn với alarm đang bật | — |
| `audio/tts-cache/` | TTS câu lặp lại, đặt tên bằng SHA256(text+voice) | chung 4 GiB | LRU; xoá sau 90 ngày không phát | 1 phút giọng nói MP3 48 kbps ≈ 360 KB → 4 GiB chứa ~11.000 phút |
| `camera-ring/` | JPEG tuần tự `000001.jpg…` + `index.jsonl` metadata | **16 GiB** | FIFO số thứ tự (xem retention mục 5) | Frame 640×480 ≈ 30–80 KB (lấy 50 KB): ~335.000 frame |
| `music/` | Nhạc người dùng nạp sẵn (file hợp lệ) | **24 GiB** | **Không tự xoá** — chỉ cảnh báo khi vượt quota lúc nạp | MP3 128 kbps: bài 3 phút ≈ 2,9 MB → 24 GiB ≈ 8.700 bài (~435 giờ) |
| `faces/` | Vector mặt đã đồng bộ: 512 số float32 = **2 KB/vector** | 50 MiB | Xoá theo lệnh `forget` từ Hub | 10 vector/người = 20 KB; 20 người = 400 KB. Cap 50 MiB đã dư ~100× |
| `memory/` | Facts theo `person_id`, file JSONL gộp | 256 MiB | Xoá theo `forget`; Hub là nguồn sự thật | ~100–200 B/fact → 256 MiB chứa > 1 triệu fact |
| `sync-queue/` | Sự kiện offline chờ ack (mục 7) | **512 MiB** | Chỉ xoá sau ack; telemetry cũ được gộp/rút gọn trước | Event 200 B–2 KB → 512 MiB chứa ~250k–2,5M event |
| `logs/` | Log xoay vòng theo ngày | 512 MiB, giữ 14 ngày | Xoá ngày cũ nhất | — |
| `ota-staging/` | Đúng 1 file `.bin` đang tải chờ verify | 1 file ≤ 6 MiB | Xoá ngay sau flash hoặc sau khi verify fail | Không tính vào quota lưu dài hạn |

**Giữ tối thiểu 4 GiB trống luôn luôn** (metadata FAT + phân mảnh): các ghi phụ (ảnh, TTS cache, nhạc nạp) bị từ chối khi trống < 4 GiB; ghi ưu tiên cao (sync-queue, alarm ack) vẫn được đến khi trống < 2 GiB.

## 5. Camera-ring retention — tính bằng số, không hứa suông

Ảnh chỉ được ghi khi AI/Hub yêu cầu hoặc robot chạy chế độ canh chừng — **không ghi 24/7 mặc định** (tốn pin, nóng thẻ, rủi ro riêng tư):

| Kịch bản | Tốc độ ghi giả định | 50 KB/frame | 16 GiB giữ được |
|---|---|---|---|
| Canh chừng có người (snapshot mỗi 10 giây khi thấy chuyển động) | ~8.640 frame/ngày | — | **~38 ngày** |
| Tiếp cận liên tục 1 fps | 3,6 triệu frame/ngày ≈ 173 MB/giờ | — | **~4 ngày** |
| Chỉ lưu frame có mặt người + frame tiền tố 2 giây trước | Tuỳ nhà, thường < 500 frame/ngày | — | **> 1 năm** (giới hạn bởi quota trước) |

Luật ghi: ghi vào `camera-ring/.tmp-<seq>` → fsync → rename thành `<seq>.jpg` + append 1 dòng index JSONL. Mất điện giữa chừng chỉ hỏng file `.tmp`, ring vẫn nguyên. Xoá FIFO xoá cả file ảnh lẫn dòng index tương ứng (index rebuild bằng quét thư mục khi boot nếu lệch).

## 6. Capability offline — ranh giới trung thực

| Tính năng | Offline | Ghi chú chi tiết |
|---|---|---|
| Báo thức/hẹn giờ | ✅ Đầy đủ | RTC DS3231 giữ giờ + alarm mirror trong **NVS** (không phụ thuộc SD). Tiếng chuông: file trong `audio/alarms/`, thiếu thẻ thì phát tone nhúng sẵn trong firmware |
| Né vật cản, khoá motor khi sạc/pin yếu | ✅ Đầy đủ | FSM ToF/bumper chạy 100% trên ESP32-S3, không chờ Hub |
| Pin/RTC | ✅ Đầy đủ | Biểu cảm `charging/low/full` vẽ local; số liệu gửi Hub sau (sync-queue) |
| Nghe nhạc đã tải, phát lại câu chào/TTS đã cache | ✅ Đầy đủ | Chỉ phát lại thứ đã có trên SD đợt online trước |
| Hỏi đáp mới, search tin mới | ❌ Chờ mạng | Không có LLM/STT local ở MVP. Nút bấm vẫn mở được playlist đã tải |
| Ra lệnh giọng nói mới | ❌ Chờ mạng | Không có STT offline → câu lệnh mới không hiểu được khi mất Wi-Fi. (Đường nâng cấp: wake-word + lệnh cố định trên ESP-DL — Phase 2, ghi rõ là **chưa có**) |
| Nhận diện khuôn mặt, chào đúng tên | ❌ Chờ mạng ở MVP | Face chạy trên Hub. Offline robot chỉ chào chung chung theo chuyển động/giọng nói — **không** khẳng định chào đúng tên khi offline. Cached greeting chỉ phát lại khi phiên online đã xác định được người |
| Enroll mặt mới, `forget` | ❌ Hàng chờ | Ghi yêu cầu vào sync-queue, xử lý khi online |
| Nhận lệnh OTA/config mới | ❌ Hàng chờ | Lệnh còn hiệu lực được Hub giữ và gửi lại khi robot online |

Màn hình hiện mặt `offline` khi mất mạng — robot không giả vờ online. Tự reconnect có backoff (5s → 10s → 30s → 60s → giữ 60s), có mạng lại thì đồng bộ NTP trước rồi mới heartbeat.

## 7. Sync-queue — chống mất, chống trùng, chống kẹt

Ghi append-only theo segment, không sửa file cũ:

```text
sync-queue/
├── seg-000001.jsonl     # segment đang ghi, tối đa 4 MiB/segment
├── seg-000002.jsonl     # đã seal (immutable), chờ ack
├── deadletter.jsonl     # record bị Hub từ chối 5 lần — cách ly, không chặn hàng
└── queue.state          # segment đã ack tới đâu (ghi sau mỗi ack)
```

Mỗi record một dòng JSONL, kèm CRC để phát hiện dòng ghi dở khi mất điện:

```json
{"v":1,"event_id":"<boot_id>-<seq>","type":"alarm_triggered","device_uuid":"A1B2…","ts_wall":1735689600,"ts_mono_ms":128704,"boot_id":"3f8a…","seq":4102,"payload":{"alarm_id":"al-9","outcome":"rang"},"crc32":"9a41c2e0"}
```

- **`event_id` = `boot_id` (random mỗi lần boot) + `seq` tăng dần.** `seq` nằm trong RAM, persist xuống NVS namespace `sys` mỗi 64 event và khi tắt máy — crash trước khi persist có thể lặp seq sau reboot, nhưng `boot_id` khác nên `event_id` vẫn duy nhất toàn cục.
- **`ts_wall` khi offline chỉ là giờ RTC** (lệch vài giây–vài phút càng tốt ở DS3231), `ts_mono_ms` + `boot_id` mới là thứ tự thật. Hub lưu thêm `received_at` của server.
- Ghi: event quan trọng (`alarm_triggered`, fact, lệnh người dùng) **fsync ngay**; telemetry (mẫu pin) gom trong RAM 60 giây rồi fsync một lần. Cuối file thiếu ký tự newline hoặc sai CRC32 → dòng cuối coi như ghi dở, boot sau bỏ qua + đếm `corrupt_lines` vào heartbeat.
- Gửi: batch tối đa 100 event hoặc 256 KB/lần, theo thứ tự cũ → mới **trong từng loại**; telemetry online lại thì gửi **bản gộp** (pin cao nhất/thấp nhất/tổng thời gian offline) thay vì 10.000 mẫu rời.
- Hub: bảng `device_events` có UNIQUE(`device_uuid`,`event_id`) → trùng thì trả ack mà không xử lý lại (idempotent). Robot chỉ xoá segment sau khi nhận ack, rồi mới persist `queue.state`.
- Record bị Hub từ chối (payload sai schema): thử tối đa 5 lần ở 5 phiên khác nhau → chuyển vào `deadletter.jsonl` + tăng `sync_dead_letter` trong heartbeat, **không để một record độc chặn cả hàng** (head-of-line blocking).
- Đầy 512 MiB: evict theo thứ tự (1) telemetry chưa gửi cũ nhất → gộp thành summary, (2) giữ nguyên alarm/fact/chưa ack, (3) nếu vẫn đầy thì ghi đè telemetry mới và báo `storage_full` — không bao giờ xoá sự kiện alarm/fact chưa ack.

Thứ tự đồng bộ khi online lại: nối Wi-Fi đã lưu → NTP → `heartbeat` (kèm `storage_used_bytes`, `storage_free_bytes`, `sync_queue_pending`, `sync_dead_letter`, `storage_status`) → đẩy sync-queue → nhận ack → kéo alarm/config/mệnh lệnh còn hiệu lực → OTA (nếu có) chạy **sau cùng**, chỉ khi Hub đã gán cho đúng UUID.

## 8. Đầy thẻ / mất thẻ / thẻ hỏng (FAT32 không có journal)

Thang xử lý giảm dần, không bao giờ treo máy:

1. **Trống < 20%:** ngừng ghi `camera-ring` mới, TTS cache dùng LRU khắt khe hơn.
2. **Trống < 4 GiB:** từ chối ghi phụ (ảnh mới, nạp nhạc mới báo rõ lý do trên portal/Admin); chỉ ghi sync/fact/alarm.
3. **Trống < 2 GiB hoặc ghi lỗi liên tục:** `storage_status=full|error` trong heartbeat; robot tạm dừng tính năng phụ, giữ alarm/motion/pin/điều hướng.
4. **Mất thẻ/boot không mount được:** vẫn boot từ flash, biểu cảm `error` ở module storage, heartbeat (khi online) báo `storage_status=missing`. Alarm mirror trong NVS vẫn reo, chuông fallback là tone nhúng firmware.
5. **Thẻ mới thay vào:** tự tạo cây thư mục + segment rỗng; Hub đồng bộ lại `faces`/`memory`/audio cache khi online. Dữ liệu trên thẻ cũ coi như mất — thẻ **không** chứa nguồn sự thật nào (Hub giữ facts/alarm gốc).

Power-loss giữa ghi file: lớp ghi luôn đi đường *ghi file tạm → fsync → rename → fsync thư mục*. Segment đã seal không bao giờ ghi đè. Đây là lý do FAT32 (không journal) vẫn dùng được cho robot chạy pin.

## 9. Phát hành firmware bằng GitHub + bảo mật OTA

GitHub Release là kho chứa `.bin`; Hub chỉ quyết định robot nào tải bản nào. Manifest mẫu (asset `version.json` trong Release):

```json
{
  "version": "1.2.4",
  "protocol_min": 3,
  "protocol_max": 3,
  "url": "https://github.com/ESP32-modules/esp32-firmware/releases/download/v1.2.4/bot-v1.2.4.bin",
  "sha256": "e3b0c44298fc1c149afbf4c8996fb924…",
  "size_bytes": 3145728,
  "min_battery_percent": 30,
  "channel": "stable"
}
```

**Điểm yếu phải nói thẳng: SHA256 trong `version.json` công khai chỉ chống hỏng file, không chống giả mạo** — kẻ tấn công thay cả `.bin` lẫn SHA256 thì robot thấy "khớp". Chống giả mạo theo 2 lớp:

| Lớp | Cơ chế | Khi nào |
|---|---|---|
| MVP (bắt buộc) | Robot **chỉ** OTA khi nhận lệnh qua WSS đã xác thực bằng `device_token` của chính nó; Hub gửi `{command_id, version, url, sha256, size_bytes}`. Robot tự tải manifest công khai làm tham khảo, nhưng không tự lên bản chỉ vì `latest` cao hơn | Từ bản đầu |
| Production (cứng) | Ký `.bin` bằng khoá riêng (ESP app signing / Secure Boot V2): bootloader tự verify chữ ký trước khi chạy **bất kể nguồn tải**. Bật Secure Boot V2 là cháy eFuse không đảo ngược được → chỉ bật sau khi test kỹ trên máy dev, giữ khoá ký ngoài repo | Trước khi giao số lượng lớn |

Các ràng buộc vận hành đi kèm:

- Poll manifest tối đa mỗi 6 giờ và chỉ khi Hub yêu cầu kiểm tra — **không** gọi GitHub API `releases/latest` mỗi lần boot (rate limit 60 req/giờ/IP vô danh, và robot không cần tự quyết).
- File `.bin` nằm trên **repo public** (firmware không phải secret). Repo private thì asset tải cần token — tuyệt đối không nhúng GitHub token vào firmware; khi đó tải qua URL Hub cấp theo phiên thay thế.
- Kiểm tra trước khi flash: pin ≥ `min_battery_percent`, không đang chat/không motor/không sạc (tuỳ cấu hình), `size_bytes` khớp và ≤ 6 MiB, SHA256 khớp sau tải, ghi slot trống → reboot → tự kiểm tra ≤ 60 giây → mark valid. Lỗi → `ota_rollback` + giữ bản cũ cho lần thử kế.

## 10. Kiểm chứng (bổ sung cho gate từng bước)

- [ ] Tắt Wi-Fi → alarm vẫn reo đúng giờ từ NVS mirror, có tiếng dù tháo thẻ SD (tone fallback)
- [ ] Rút điện giữa lúc đang ghi segment → boot lại: dòng ghi dở bị bỏ qua qua CRC32, không hỏng/phình segment
- [ ] Offline tạo ≥ 3 loại event (alarm, pin, fact) → online: Hub nhận đủ, gửi lại lần 2 không tạo bản ghi đôi (UNIQUE `event_id`)
- [ ] Gửi 1 record sai schema cố ý → sau 5 lần vào `deadletter.jsonl`, các record sau vẫn được xử lý
- [ ] Đổ đầy thẻ giả lập tới quota camera-ring → ảnh cũ nhất bị xoá trước, sync-queue nguyên vẹn, heartbeat báo đúng % trống
- [ ] Tháo thẻ SD → robot vẫn boot, alarm/motion chạy, biểu cảm lỗi storage, heartbeat báo `missing`
- [ ] Thẻ mới trống/exFAT → robot format FAT32 có cảnh báo, tự tạo cây thư mục, đồng bộ lại khi online
- [ ] `.bin` thử vượt 6 MiB → CI/build chặn trước khi phát hành; sai SHA256 → robot từ chối flash và báo `ota_rejected`
