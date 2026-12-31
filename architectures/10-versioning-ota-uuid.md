# 10 — Versioning + OTA theo từng UUID

## Mục tiêu

Khi đã có 10 robot ở nhiều nhà, bạn upload một bản firmware mới và chỉ bấm update cho **đúng 1 con**. Các con còn lại giữ nguyên cho tới khi bạn mở rộng đợt cập nhật.

## Quy tắc version

```text
vMAJOR.MINOR.PATCH      ví dụ v1.2.4
PATCH  sửa bug, không đổi protocol
MINOR  thêm tính năng, tương thích ngược với Hub
MAJOR  đổi protocol: nâng Hub trước, OTA từng con sau
```

- [ ] `firmware_version` và `protocol_version` độc lập.
- [ ] Mỗi release có: `.bin`, SHA256, `size_bytes`, notes, `min_battery_percent`, `protocol_min`, `protocol_max`, `channel`. File `.bin` **≤ 6 MiB** (cỡ slot OTA) — CI chặn vượt cỡ trước khi tạo Release.
- [ ] Kho lưu nhiều bản cũ để rollback đích danh theo UUID.
- [ ] Partition từ bản đầu: `factory` 3 MiB @`0x20000`, `ota_0`/`ota_1` 6 MiB mỗi slot, `otadata`; layout đầy đủ ở [docs/14 mục 2](../docs/14-local-storage-64gb.md). Hai slot bằng cỡ nhau, không đổi sau khi giao robot.
- [ ] **Bảo mật theo 2 lớp:** (1) MVP — robot chỉ flash khi nhận lệnh qua kênh đã xác thực bằng `device_token` của chính nó (WSS), Hub gửi kèm version/url/sha256/size; SHA256 trong `version.json` công khai chỉ chống hỏng file, **không** chống giả mạo. (2) Production — ký số firmware + Secure Boot V2 để bootloader verify chữ ký trước khi chạy bất kể nguồn tải. Bật Secure Boot V2 cháy eFuse không đảo ngược được: chỉ bật sau khi test kỹ, khoá ký nằm ngoài repo.

## Luồng update đúng 1 con trong 10 con

```text
1) Build bot-v1.2.4.bin → tự test trên bàn → tính SHA256
2) Phát hành trên GitHub Release: tag `v1.2.4` → GitHub Actions build
   `bot-v1.2.4.bin` (fail nếu > 6 MiB) + tính SHA256 + sinh `version.json`:
   { version, protocol_min, protocol_max, url, sha256, size_bytes,
     min_battery_percent, channel } — mẫu đầy đủ ở [docs/14 mục 9](../docs/14-local-storage-64gb.md)
   → GitHub là kho chứa file; Hub không chứa `.bin`.
   Robot poll manifest tối đa mỗi 6 giờ, không gọi GitHub API mỗi lần boot
3) Tạo release record trên Hub: v1.2.4 + url GitHub + sha256 + notes
   → Chưa gán cho con nào, nên chưa con nào tự lên.
   `version.json` latest chỉ là manifest mặc định — lệnh theo UUID mới
   là quyền quyết định nâng cấp
4) Admin Web: tìm robot đích theo nhãn/UUID (vd A1B2...) → “Cập nhật firmware” → v1.2.4
5) Server tạo command { command_id, device_uuid=A1B2..., action:"ota",
                        version:"1.2.4", url, sha256, size_bytes, force:false }
   (chỉ qua WSS đã xác thực device_token; manifest public không tự kích hoạt flash)
6) Chỉ A1B2 nhận lệnh; 9 con còn lại không có lệnh này trong queue
7) Bot kiểm tra pin ≥ min_battery_percent, không chat/không chạy motor/
   không đang OTA dở, file đích ≤ 6 MiB
   → Đủ: accepted → tải `.bin` từ URL GitHub Release (HTTPS, follow redirect)
   → verify size_bytes + SHA256 → ghi slot trống → reboot
   → Thiếu/sai: deferred (battery_low) hoặc ota_rejected (sha/size), không flash
8) Boot mới tự kiểm tra trong 60s (Wi-Fi↔Hub, motor dừng được, pin đọc được)
   ├─ OK   → esp_ota_mark_app_valid_cancel_rollback() → ota_success
   └─ Lỗi/chưa mark mà crash-loop → bootloader rollback bản cũ → ota_rollback
```

## Rollout mở rộng

```text
Canary: 1 con → theo dõi heartbeat/log/crash 24h
Đợt 2:  2–3 con
Đợt 3:  toàn bộ đội, vẫn gán theo từng UUID/nhóm đã chọn
```

## Hủy/ép cập nhật

- Bot chưa nhận lệnh: Admin hủy command queued.
- Bot đang tải/cài: không hủy giữa chừng; để hoàn tất hoặc rollback rồi xử lý bằng command mới.
- Cài lại cùng version: dùng `force:true`.

## Khi nào không cần OTA?

| Sửa prompt, model, quota | Chỉ sửa Hub |
| Sửa volume, ngôn ngữ, giờ yên tĩnh, speed cap | Đẩy `set_config` |
| Sửa tìm kiếm, nhạc, alarm logic trên Cloud | Chỉ sửa Hub |
| Sửa Wi-Fi/audio/motor/camera/protocol trong bot | OTA canary 1 con trước |

## Test bắt buộc

- [ ] Gán v-test cho 1 UUID, 9 UUID còn lại không đổi version.
- [ ] Pin thấp → lệnh deferred, không flash.
- [ ] Sai SHA256/size/url → bot từ chối (`ota_rejected`), không flash; tự tải `latest` cao hơn mà không có lệnh Hub đã xác thực → không flash.
- [ ] File `.bin` > 6 MiB → CI chặn ở bước build, không tạo Release.
- [ ] Bản cố tình crash → tự rollback và báo lỗi.
- [ ] Mất điện lúc ghi slot trống → boot lại bản cũ.

## Gate qua bước 11

```text
[ ] Update đúng 1 con hoạt động end-to-end từ Admin Web
[ ] Rollback tự động đã diễn tập thành công
[ ] Mọi lệnh OTA có command_id và trạng thái truy được theo UUID
```
