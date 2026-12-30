# IoT Companion Bot — Project Plan

Robot companion (màn hình mặt, camera, mic, bánh xích): sạc pin, tránh va chạm, trò chuyện qua **DeepSeek**, Wi‑Fi, OTA.

![Concept](assets/iot-bot-concept.png)

## Yêu cầu đã chốt

| # | Yêu cầu | Doc |
|---|---------|-----|
| 1 | Có thể sạc pin | [docs/07-power-safety-ota.md](docs/07-power-safety-ota.md) |
| 2 | Tự hãm — đâm vào không vỡ | cùng file |
| 3 | Cảm biến tự lùi | cùng file |
| 4 | Trò chuyện | [docs/03-chat-memory.md](docs/03-chat-memory.md) |
| 5 | Kết nối Wi‑Fi | [docs/02-wifi.md](docs/02-wifi.md) |
| 6 | Tự động nạp firmware mới (OTA) | [docs/07-power-safety-ota.md](docs/07-power-safety-ota.md) |
| 7 | Connect API — **DeepSeek** | [docs/08-deepseek-api.md](docs/08-deepseek-api.md) |

Tổng hợp VN: **[docs/01-requirements.md](docs/01-requirements.md)** · Kiến trúc đầy đủ: **[PLAN.md](PLAN.md)**

## Stack đề xuất

- **Bot:** ESP32-S3 + camera + mic/loa + LCD + motor + cảm biến khoảng cách + pin/sạc
- **Hub (PC/Pi):** FastAPI — memory, face, OTA files; gọi **DeepSeek API**
- **Bot không giữ API key** — chỉ Wi‑Fi tới hub

## Docs khác

| Doc | Nội dung |
|-----|----------|
| [docs/04-face-identity.md](docs/04-face-identity.md) | Biết A / mẹ A / khách → học tên |
| [docs/05-ai-research.md](docs/05-ai-research.md) | So sánh AI (DeepSeek là mặc định chat) |
| [docs/06-roadmap.md](docs/06-roadmap.md) | Phase triển khai |

## Focus vs sau này

| **Bây giờ** | **Để sau** |
|-------------|------------|
| Bot + OTA + UUID bảo trì từ xa | App Android / iOS + **SmartConfig** |
| SoftAP / lab Wi‑Fi | UX connect trên app |

→ [docs/10-future-mobile-app.md](docs/10-future-mobile-app.md) · [docs/09-device-admin.md](docs/09-device-admin.md)

## Trạng thái repo

Chỉ plan. Code firmware / backend làm theo roadmap — **chưa làm app**.
