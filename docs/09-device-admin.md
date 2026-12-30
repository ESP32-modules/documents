# Quản trị từ xa theo UUID (sau khi tặng)

## Trả lời ngắn

**Được.** Mỗi robot có `device_uuid` (hoặc `device_id`) đăng ký trên server của bạn. Hễ bot còn Wi‑Fi + Internet và vẫn “phone home”, bạn sửa / cập nhật / xem trạng thái từ xa được — **không cần ngồi cùng mạng nhà con**.

GitHub Release = đẩy firmware chung.  
**Server quản trị + UUID** = bạn chọn đúng con robot nào để sửa.

---

## Mô hình

```text
Nhà con                         Cloud của bạn                    Bạn
────────                         ──────────────                    ───
Robot uuid=A1B2...
  │ heartbeat mỗi 30–60s
  │ { uuid, fw, battery, wifi, ip_public? }
  └──────────────────────────►  devices DB
                                commands queue
                                OTA target per uuid
                                                                  Admin web
                                                                  “Robot A1B2: ép OTA v1.2.3”
                                                                  “Đổi persona”
                                                                  “Restart”
                                       │
Robot poll / WebSocket ◄───────────────┘
  nhận lệnh → thực hiện → báo kết quả
```

---

## UUID lấy từ đâu?

| Cách | Ghi chú |
|------|---------|
| Sinh khi flash lần đầu, lưu NVS | Ổn định cả đời máy |
| Dán QR / in trên đáy robot | Bạn / phụ huynh map “robot của bé Nam = uuid …” |
| MAC Wi‑Fi | Có nhưng kém đẹp; vẫn nên có uuid riêng |

Kèm **device_token** (secret) — chỉ uuid thôi chưa đủ; tránh người khác giả mạo robot.

Lúc setup Wi‑Fi nhà con, bot gọi:

```http
POST /api/devices/register
{ "uuid": "...", "token": "...", "fw": "1.2.0" }
```

→ xuất hiện trên dashboard quản trị của bạn.

---

## Bạn làm được gì từ xa?

| Việc | Cách |
|------|------|
| Xem online / pin / bản firmware | Heartbeat |
| Đẩy OTA **một** robot hoặc cả fleets | Lệnh `ota` + url/version theo uuid |
| Đổi cấu hình | persona, volume max, quiet hours, ngôn ngữ |
| Restart / vào safe mode | Lệnh `reboot`, `stop_motors` |
| Xem log lỗi gần nhất | Bot upload log khi online |
| Thu hồi / khóa máy (mất/trộm) | `disable_chat` hoặc từ chối API |
| Sửa prompt DeepSeek phía server | Không cần OTA — đổi trên cloud |

**Không làm được nếu:** nhà con cắt Wi‑Fi / hết Internet / bot tắt nguồn / brick nặng trước khi kịp OTA.

---

## OTA GitHub vs OTA theo UUID

| | GitHub Release (chung) | Admin theo UUID |
|--|------------------------|-----------------|
| Ai nhận | Mọi robot poll cùng manifest | Chỉ robot bạn chọn (hoặc nhóm) |
| Dùng khi | Bản ổn định cho tất cả | Beta thử 1 máy; hotfix 1 máy lỗi |
| Kết hợp | Manifest mặc định = latest GitHub | Dashboard ghi đè: uuid X → bắt buộc v1.2.4 |

Thực tế tốt: **GitHub host file `.bin`**, server bạn chỉ nói với từng uuid: “mày hãy tải đúng URL này”.

---

## Sửa từ xa — ví dụ cụ thể

1. Bé báo robot nói lung tung.  
2. Bạn mở admin → uuid `A1B2` đang online, fw `1.2.0`.  
3. Sửa system prompt trên server (không cần OTA) → chat ổn ngay.  
4. Nếu cần fix firmware: upload `1.2.1` lên GitHub → gắn lệnh OTA cho đúng uuid đó.  
5. Bot lần poll tiếp theo tải → flash → báo `ota_ok`.

---

## Cần gì để có cái này?

Không đủ chỉ GitHub. Cần thêm **một backend nhỏ** (VPS / Fly.io / Railway…):

- DB: `devices(uuid, token, fw, last_seen, battery, meta)`
- API heartbeat + pull commands
- Admin web đơn giản (login của bạn)
- (Tuỳ) proxy DeepSeek theo uuid + memory theo robot

Chi phí: thường vài USD/tháng cho vài robot tặng.

---

## Riêng tư & tin tưởng (tặng trẻ)

Bạn quản trị được = cũng **có quyền mạnh** trên máy ở nhà người khác. Nên:

- Nói rõ với phụ huynh: bạn có thể cập nhật firmware / xem trạng thái thiết bị  
- **Không** stream camera/mic lên admin trừ khi họ đồng ý rõ  
- Có nút / lệnh **“ngắt quản trị từ xa”** (opt-out) nếu cần  
- Log chỉ thiết bị (pin, fw, lỗi), không lưu hội thoại trẻ lên dashboard trừ khi product cố ý làm vậy

---

## Checklist

- [ ] Mỗi robot: `uuid` + `token` trong NVS  
- [ ] Register + heartbeat lên cloud  
- [ ] Queue lệnh theo uuid (ota, reboot, config)  
- [ ] Admin chỉ bạn đăng nhập được  
- [ ] GitHub host `.bin`; cloud quyết định robot nào nâng cấp  
- [ ] Hoạt động khi bot ở mạng nhà con (Internet), không cần LAN nhà bạn  
