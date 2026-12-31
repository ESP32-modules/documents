# Kiến trúc triển khai theo từng headline

Thư mục này chia toàn bộ dự án thành các bước độc lập. Làm theo đúng thứ tự:
vững bước trước rồi mới sang bước sau. Mỗi file đều có **mục tiêu → việc cần làm → đầu ra → tiêu chí qua bước**.

> **Đồ họa tổng quan:** mở [Project Dashboard](../dashboard/index.html) để xem cùng nội dung dưới dạng web tĩnh — workflow, tiến độ 00–11, repo/phân công, bảo trì, OTA/rollback và xử lý sự cố.

## Thứ tự thực hiện

| Bước | Headline | Câu hỏi phải trả lời xong | Gate chuyển bước |
|---|---|---|---|
| 00 | [Quyết định kiến trúc](00-decisions.md) | Một MCU hay hai MCU? Ai là nguồn sự thật cho firmware/config? | Chốt 1 MCU làm chuẩn bàn giao |
| 01 | [Phần cứng, nguồn, vỏ](01-hardware-power-shell.md) | Board, cảm biến, pin, motor, vỏ, nút cứu hộ đặt ở đâu? | Bench test từng cụm đạt |
| 02 | [Firmware khung + danh tính thiết bị](02-firmware-skeleton-identity.md) | ESP32 boot, log, NVS, UUID/token thế nào? | Một con có danh tính riêng và lên cloud |
| 03 | [Wi-Fi SoftAP + web cấu hình](03-wifi-softap-portal.md) | Điện thoại iOS/Android tìm robot và đổi Wi-Fi ra sao? | Đổi Wi-Fi sai vẫn cứu được; đúng thì online |
| 04 | [Cloud Hub + giao thức bot↔Hub](04-cloud-hub-protocol.md) | Heartbeat, lệnh, ack, trạng thái robot chạy thế nào? | Admin thấy robot online/pin/fw |
| 05 | [DeepSeek chat + memory](05-deepseek-chat-memory.md) | Bot nhớ ai, trả lời ai, né bịa thông tin thế nào? | Chat đúng người, đúng facts |
| 06 | [Giọng nói, nhạc, báo thức](06-voice-music-alarm.md) | Mic/TTS, tìm nhạc/search, đặt lịch chạy ở đâu? | Hỏi khó thì search; báo thức reo offline |
| 07 | [Nhận diện khuôn mặt](07-face-recognition.md) | Camera gửi gì lên Hub? Chào A/mẹ A/X thế nào? | Không chào nhầm người lạ |
| 08 | [Di chuyển + an toàn](08-motion-safety.md) | Khi nào đi, dừng, lùi, quay? Khi nào khóa motor? | Không đâm full-speed; mất cảm biến thì dừng |
| 09 | [Pin, sạc, RTC](09-battery-rtc-charging.md) | Đọc pin, cắt motor, sạc an toàn, giữ giờ thế nào? | Pin yếu không chết máy; alarm không sai giờ |
| 10 | [Versioning + OTA theo UUID](10-versioning-ota-uuid.md) | Có 10 con, chỉ update 1 con từ Admin Web ra sao? | Canary 1 con OK; rollback khi bản lỗi |
| 11 | [Bàn giao + vận hành đội robot](11-handover-fleet-ops.md) | Giao nhà mới, đổi Wi-Fi, xử lý sự cố từ xa thế nào? | Sang nhà mới tự cấu hình được |

## Nguyên tắc đọc file

- Mục **Làm ngay** là việc phải triển khai thật ở repo source tương ứng, không phải ý tưởng.
- Mục **Đầu ra** là artifact phải tồn tại sau bước (code ở repo riêng, checklist/test log hoặc quyết định được ghi tại repo plan này).
- Mục **Gate** là điều kiện bắt buộc. Chưa đạt gate thì quay lại sửa, không cộng dồn nợ kỹ thuật.
- Khi một gate thay đổi quyết định cũ, cập nhật lại file đó + `docs/11-complete-guide.md` trước, rồi mới sửa code ở repo tương ứng.

## Ranh giới repository

Repo `project-plan` chỉ chứa document, giải thích kiến trúc, task breakdown, checklist và tiêu chí nghiệm thu. Không đặt source firmware, backend, frontend, secret, database production hay file release tại đây.

| Bước | Repo sở hữu đầu ra code dự kiến |
|---|---|
| 02, 03, nghiệp vụ cục bộ và OTA client của 08–10 | `esp32-firmware` |
| 04–07, phần Cloud của 09–10 | `cloud-hub` |
| Admin Web và PWA điều khiển từ xa ở 04, 10, 11 | `iot-bot-web` |
| 00–01 và toàn bộ gate/quy trình | `project-plan` |

Tên repo trên là quy ước triển khai dự kiến. Sau khi tạo repo thật, bổ sung URL chính thức của từng repo vào bảng này và `README.md` ở gốc. Trang SoftAP được ESP32 phục vụ cục bộ thuộc `esp32-firmware`; trang Admin/PWA trên Internet thuộc `iot-bot-web` và gọi API của `cloud-hub`.

Cây thư mục chuẩn, contract dùng chung, vị trí secret/artifact và change flow nằm ở [docs/12-project-structure.md](../docs/12-project-structure.md).

Sequence diagram (provisioning, face/chat, motion, offline, OTA theo UUID, thay server) và storyboard 14 cảnh nằm ở [docs/13-workflow-sequence-storyboard.md](../docs/13-workflow-sequence-storyboard.md).

Kiến trúc lưu trữ local 64GB (flash 16MB vs microSD), offline/local-first và sync-queue nằm ở [docs/14-local-storage-64gb.md](../docs/14-local-storage-64gb.md).

## Bản đồ tài liệu gốc

- Tổng guide: [docs/11-complete-guide.md](../docs/11-complete-guide.md)
- Yêu cầu: [docs/01-requirements.md](../docs/01-requirements.md)
- Wi-Fi: [docs/02-wifi.md](../docs/02-wifi.md)
- Chat/memory: [docs/03-chat-memory.md](../docs/03-chat-memory.md)
- Face: [docs/04-face-identity.md](../docs/04-face-identity.md)
- AI research: [docs/05-ai-research.md](../docs/05-ai-research.md)
- Roadmap: [docs/06-roadmap.md](../docs/06-roadmap.md)
- Pin/an toàn/OTA: [docs/07-power-safety-ota.md](../docs/07-power-safety-ota.md)
- DeepSeek: [docs/08-deepseek-api.md](../docs/08-deepseek-api.md)
- Quản trị UUID: [docs/09-device-admin.md](../docs/09-device-admin.md)
