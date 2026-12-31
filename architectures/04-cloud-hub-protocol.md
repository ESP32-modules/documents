# 04 — Cloud Hub + giao thức bot ↔ Hub

## Mục tiêu

Dựng trục liên lạc duy nhất giữa robot và Cloud: robot `phone home`, Cloud biết trạng thái từng con, Admin Web gửi lệnh đúng UUID.

## Bước 1 — Backend lõi

- [ ] FastAPI + WebSocket `wss://.../ws`, health endpoint, auth bằng `device_uuid` + `device_token`.
- [ ] SQLite cho MVP; schema thiết kế sẵn để chuyển Postgres khi lên nhiều robot.
- [ ] `.env` chứa `DEEPSEEK_API_KEY`, admin secret. Không commit.
- [ ] Dev chạy local; bản bàn giao chạy VPS/Fly/Railway với domain + TLS thật.

## Bước 2 — Giao thức thống nhất

```text
Bot → Hub   register { device_uuid, token, fw, protocol }
Bot → Hub   heartbeat { device_uuid, fw, protocol, battery, charging,
                        wifi_rssi, uptime, reset_reason, heap_free, crash_count,
                        storage_total_bytes, storage_used_bytes, storage_free_bytes,
                        storage_status: ok|full|missing|error,
                        sync_queue_pending, sync_dead_letter, storage_corrupt_lines }
Bot → Hub   sync_batch { device_uuid, events: [ { event_id, type, ts_wall,
                        ts_mono_ms, boot_id, seq, payload, crc32 } ] }  // tối đa 100 event hoặc 256 KB/lần
Hub → Bot   sync_ack { command_id?, acked_event_ids[], rejected_event_ids[] }
Hub → Bot   speak { type:"speak", text, emotion }
Hub → Bot   command { command_id, action, ...payload }
Bot → Hub   result { command_id, status, error_code, error_detail }
```

- [ ] Một tên duy nhất cho mọi câu robot nói: `speak`.
- [ ] Mọi lệnh OTA/config/restart đều có `command_id` để đối soát trạng thái.
- [ ] Bot chỉ thực thi lệnh có đúng `device_uuid` của mình.

## Bước 3 — Devices DB + command queue

| Bảng | Nội dung |
|---|---|
| `devices` | uuid, token_hash, label, fw, protocol, battery, charging, last_seen, status |
| `commands` | command_id, uuid đích, action, payload, status, attempts, created/result |
| `events` | online/offline, ota_*, crash, enroll, lỗi gần nhất |
| `device_events` | event_id (UNIQUE theo device_uuid), type, ts_wall, received_at, payload, dead_letter |

Trạng thái lệnh dùng chung toàn dự án:

```text
queued → sent → accepted → running → success
                         ↘ failed / rolled_back / cancelled / deferred
```

## Bước 4 — Admin Web tối thiểu

- [ ] Đăng nhập riêng cho dev bằng secret/JWT.
- [ ] Danh sách robot: nhãn + uuid rút gọn + online + fw/protocol + pin + last seen.
- [ ] Bấm vào một con: xem log gần, gửi `reboot`, `stop_motors`, `set_config`, `set_wifi`, tạo lệnh OTA.
- [ ] Không hiển thị nội dung hội thoại trẻ em trên dashboard mặc định.

## Bước 5 — Heartbeat & reconnect

- [ ] Heartbeat 30–60 giây.
- [ ] Offline lâu bất thường thì Admin đánh dấu offline, không xóa device.
- [ ] Bot reconnect backoff; lệnh trong hàng đợi chỉ gửi khi bot online trở lại.
- [ ] **Offline → online:** nối Wi-Fi đã lưu → đồng bộ NTP (đặt lại `ts_wall` cho RTC sau khi đã gửi `ts_mono_ms`/`boot_id` làm thứ tự thật) → heartbeat (kèm dung lượng/trống thẻ, số sự kiện chờ + dead-letter) → đẩy `sync-queue` theo batch ≤100 event/256 KB, telemetry cũ được gộp thành summary → Hub khử trùng bằng UNIQUE(`device_uuid`,`event_id`) và trả `sync_ack` → robot xoá segment đã ack + persist `queue.state` → kéo alarm/config/lệnh còn hiệu lực → OTA sau cùng. Record bị từ chối 5 lần ở 5 phiên → `deadletter.jsonl`, không chặn hàng (head-of-line). Chi tiết schema/CRC/power-loss: [docs/14 mục 7](../docs/14-local-storage-64gb.md), sơ đồ [ops.html#so-do-sync](../dashboard/ops.html#so-do-sync).
- [ ] Heartbeat mang `storage_status`; Admin cảnh báo khi `full|missing|error` hoặc trống < 4 GiB để thay thẻ trước khi mất dữ liệu ghi phụ.

## Đầu ra

- Local Hub và Cloud endpoint cùng chạy một codebase.
- Một robot thật xuất hiện đúng trên Admin Web.

## Gate qua bước 05

```text
[ ] Admin phân biệt đúng từng UUID
[ ] Gửi reboot/set_config tới 1 con không ảnh hưởng 9 con còn lại
[ ] Mọi lệnh có command_id và trạng thái truy được
```
