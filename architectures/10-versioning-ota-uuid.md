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
- [ ] Mỗi release có: `.bin`, SHA256, notes, `min_battery_percent`, `protocol_min`.
- [ ] Kho lưu nhiều bản cũ để rollback đích danh theo UUID.
- [ ] Partition từ bản đầu: `ota_0` đang chạy, `ota_1` dự phòng, `otadata`.
- [ ] Nếu sau này bật Secure Boot/chữ ký số: ký trước khi upload, robot verify trước khi flash.

## Luồng update đúng 1 con trong 10 con

```text
1) Build bot-v1.2.4.bin → tự test trên bàn → tính SHA256
2) Phát hành trên GitHub Release: tag `v1.2.4` → GitHub Actions build
   `bot-v1.2.4.bin` + tính SHA256 + sinh `version.json`
   (version + browser_download_url HTTPS + sha256 + min_battery_percent)
   → GitHub là kho chứa file; Hub không chứa `.bin`
3) Tạo release record trên Hub: v1.2.4 + url GitHub + sha256 + notes
   → Chưa gán cho con nào, nên chưa con nào tự lên.
   `version.json` latest chỉ là manifest mặc định — lệnh theo UUID mới
   là quyền quyết định nâng cấp
4) Admin Web: tìm robot đích theo nhãn/UUID (vd A1B2...) → “Cập nhật firmware” → v1.2.4
5) Server tạo command { command_id, device_uuid=A1B2..., action:"ota",
                        version:"1.2.4", url, sha256, force:false }
6) Chỉ A1B2 nhận lệnh; 9 con còn lại không có lệnh này trong queue
7) Bot kiểm tra pin ≥ ngưỡng, không chat/không chạy motor/không OTA dở
   → Đủ: accepted → tải `.bin` từ URL GitHub Release (HTTPS, follow redirect)
   → verify SHA256 → ghi slot trống → reboot
   → Thiếu: deferred (vd battery_low), server thử lại sau
8) Boot mới tự kiểm tra Hub + heartbeat trong 60s
   ├─ OK   → mark valid → ota_success, Admin thấy A1B2=1.2.4
   └─ Lỗi  → rollback bản cũ → ota_rollback + error_code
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
- [ ] Sai SHA256/url → bot từ chối, không flash.
- [ ] Bản cố tình crash → tự rollback và báo lỗi.
- [ ] Mất điện lúc ghi slot trống → boot lại bản cũ.

## Gate qua bước 11

```text
[ ] Update đúng 1 con hoạt động end-to-end từ Admin Web
[ ] Rollback tự động đã diễn tập thành công
[ ] Mọi lệnh OTA có command_id và trạng thái truy được theo UUID
```
