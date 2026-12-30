# Yêu cầu sản phẩm (đã chốt)

Nguồn: yêu cầu của bạn (VN). Đây là checklist cứng cho thiết kế.

| # | Yêu cầu | Cách làm (tóm tắt) | Doc chi tiết |
|---|---------|-------------------|--------------|
| 1 | **Có thể sạc pin** | Pin Li-ion/LiPo + mạch sạc (TP4056 / BMS) + USB‑C; ESP32 đọc mức pin (ADC / fuel gauge) | [07-power-safety-ota.md](07-power-safety-ota.md) |
| 2 | **Tự hãm — đâm vào không vỡ** | Giảm tốc khi gần vật cản; bumper mềm + dừng khẩn; không full-speed đâm tường | cùng file trên |
| 3 | **Cảm biến tự lùi** | HC-SR04 / VL53L0X / IR phía trước → phát hiện gần → **dừng → lùi → quay** | cùng file trên |
| 4 | **Trò chuyện** | Mic → STT → **DeepSeek API** → TTS → loa; nhớ fact theo người | [03-chat-memory.md](03-chat-memory.md) |
| 5 | **Kết nối Wi‑Fi** | SoftAP lần đầu → lưu NVS → tự join; rồi gọi API / backend | [02-wifi.md](02-wifi.md) |
| 6 | **Tự động nạp firmware mới (OTA)** | Dual OTA partition ESP32; backend báo bản mới → bot tải qua Wi‑Fi → flash → reboot | [07-power-safety-ota.md](07-power-safety-ota.md) |
| 7 | **Connect API — dùng DeepSeek** | HTTPS tới DeepSeek Chat API (OpenAI-compatible); key chỉ trên server/hub, **không** hardcode trên bot | [05-ai-research.md](05-ai-research.md) |

## Luồng tổng (sau khi có đủ 7 mục)

```text
Sạc USB-C → pin → ESP32-S3
     │
     ├─ Wi‑Fi ──► Hub/PC (hoặc gọi API qua hub)
     │                 ├─ DeepSeek (chat)
     │                 ├─ Memory DB
     │                 └─ OTA file .bin
     │
     ├─ Cảm biến trước ──► gần vật? → dừng / lùi / tránh
     ├─ Mic/loa ──► trò chuyện
     └─ Màn hình ──► mặt cảm xúc
```

## Ưu tiên làm

1. Wi‑Fi + gọi được DeepSeek (text)  
2. Trò chuyện + memory  
3. OTA  
4. Pin + sạc  
5. Cảm biến + tự lùi / tự hãm  
6. (Song song) nhận diện người A / mẹ A / khách  

Nhận diện khuôn mặt vẫn giữ từ plan trước; không thay 7 mục trên.

## Phạm vi hiện tại vs tương lai

| Bây giờ (focus) | Để sau |
|-----------------|--------|
| Bot (firmware) | App Android / iOS |
| Wi‑Fi SoftAP / lab | **SmartConfig trên app** |
| OTA + UUID quản trị từ xa | UI app cho phụ huynh |
| DeepSeek qua cloud/hub | Tính năng app nâng cao |

Chi tiết app sau: [10-future-mobile-app.md](10-future-mobile-app.md) · Bảo trì/UUID: [09-device-admin.md](09-device-admin.md)
