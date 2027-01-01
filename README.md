# IoT Companion Bot — Project Plan

Robot companion (màn hình mặt, camera, mic, bánh xích): sạc pin, tránh va chạm, trò chuyện qua **DeepSeek**, Wi‑Fi, OTA.

> **Thành viên mới bắt đầu tại [Project Dashboard](dashboard/index.html)** — tổng quan workflow, từng bước 00–11, phân công repo, bảo trì, OTA/rollback và runbook xử lý sự cố.

![Concept](assets/iot-bot-concept.jpg)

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
| [docs/11-complete-guide.md](docs/11-complete-guide.md) | **Guide tổng: phần cứng, phần mềm, nạp máy đầu tiên, bàn giao, OTA/app/update theo từng UUID** |
| [docs/12-project-structure.md](docs/12-project-structure.md) | **Cấu trúc 4 repo, cây thư mục từng source, ranh giới sở hữu, contract và secret** |
| [docs/13-workflow-sequence-storyboard.md](docs/13-workflow-sequence-storyboard.md) | **Sequence diagram theo từng actor + storyboard 14 cảnh để vẽ slide/demo/test** |
| [docs/14-local-storage-64gb.md](docs/14-local-storage-64gb.md) | **Local storage 64GB + offline/local-first: flash vs microSD, sync-queue, chính sách đầy thẻ, GitHub OTA** |

## Phạm vi repo này

Repo `ESP32-modules/project-plan` **chỉ chứa tài liệu**, không chứa source code sản phẩm:

- Requirements, kiến trúc và quyết định kỹ thuật.
- Giải thích luồng hoạt động: phần cứng, Wi-Fi, Cloud Hub, AI, face, OTA.
- Task breakdown theo từng bước trong [`architectures/`](architectures/README.md).
- Checklist, gate nghiệm thu và quy trình bàn giao/vận hành.

Mỗi phần triển khai có repo source riêng (đã tạo base + `PLAN.md` trong từng repo):

| Source repo | Phần sở hữu | Ghi chú |
|---|---|---|
| [`esp32-firmware`](https://github.com/ESP32-modules/esp32-firmware) | ESP-IDF firmware, SoftAP captive portal cục bộ, OTA client | Portal chạy trực tiếp từ ESP32, không phải repo web riêng |
| [`cloud-hub`](https://github.com/ESP32-modules/cloud-hub) | FastAPI backend, DeepSeek, memory, face, STT/TTS, lệnh và release theo UUID | Chạy trên PC khi dev hoặc VPS/cloud khi bàn giao |
| [`iot-bot-web`](https://github.com/ESP32-modules/iot-bot-web) | Admin Web của dev và PWA phụ huynh điều khiển robot bằng điện thoại | Local SoftAP portal vẫn nằm trong firmware |

Preview `iot-bot-web`: https://esp32-modules.github.io/iot-bot-web/

Repo này không lưu API key, `device_token`, file `.bin`, database production hay dữ liệu người dùng. Các repo source chỉ tham chiếu tài liệu tại đây; khi architecture thay đổi, phải sửa tài liệu trước rồi mới cập nhật code ở repo tương ứng.

## Trạng thái repo

Chỉ plan/docs/tasks. Code firmware, backend và web làm ở từng repo riêng theo roadmap/architecture.
