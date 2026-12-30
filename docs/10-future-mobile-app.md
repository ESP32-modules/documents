# Tương lai — Mobile app (Android / iOS)

## Trạng thái

**Chưa làm.** Hiện tại ưu tiên: **bot + bảo trì + lên version (OTA / UUID admin).**

App ghi ở đây để không quên khi thiết kế firmware/cloud — tránh sau này phải đập đi làm lại.

## Ý định (đã nói)

- App **Android + iOS** để connect robot
- Trên app có **SmartConfig** (EspTouch / tương đương) để gửi Wi‑Fi cho bot
- App sau này có thể: xem trạng thái, enroll người, chat debug, trigger OTA (user-facing), đăng ký uuid với cloud của bạn

## Bây giờ (Phase bot + bảo trì) chỉ cần SoftAP / lab Wi‑Fi

| Bây giờ | Sau (app) |
|---------|-----------|
| SoftAP / captive portal / `secrets.h` | SmartConfig từ app |
| Admin web của bạn (uuid, OTA) | App user + vẫn giữ admin bạn |
| GitHub / cloud OTA | App hiện “có bản mới” / bấm cập nhật (tuỳ chọn) |

## Thiết kế firmware sẵn sàng cho app (làm nhẹ từ đầu)

Không code app, nhưng **giữ cửa**:

1. **Provisioning pluggable** — cùng chỗ lưu NVS `ssid/pass`; nguồn có thể SoftAP *hoặc* SmartConfig sau  
2. **Cùng cloud API** — bot đã `uuid` + heartbeat + lệnh OTA (xem [09-device-admin.md](09-device-admin.md)); app chỉ là client thứ hai gọi API đó  
3. **Không nhét logic “chỉ SoftAP” cứng** vào mọi chỗ — tách module `wifi_provision`  
4. SmartConfig trên ESP32: ESP-IDF có `esp_smartconfig` / EspTouch; app phía phone dùng SDK Espressif hoặc tự implement — **làm ở phase app**

## SmartConfig — lưu ý (để sau)

- Thuận: user không phải rời Wi‑Fi nhà  
- Hay lỗi với router 5 GHz only, AP isolation, một số điện thoại  
- Nên **app hỗ trợ cả SmartConfig + SoftAP fallback** (hoặc BLE) khi SmartConfig fail  
- iOS/Android quyền vị trí / local network cần xin đúng cách

## Phase gợi ý (sau Phase 6 bot)

- Phase 7: App MVP — đăng nhập / gắn uuid / xem online + pin  
- Phase 8: SmartConfig + SoftAP fallback trong app  
- Phase 9: Enroll mặt / chat phụ huynh trên app  

**Không bắt đầu Phase 7 trước khi OTA + uuid admin chạy ổn trên bot thật.**
