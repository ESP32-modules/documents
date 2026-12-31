# 12 — Cấu trúc dự án (Project Structure)

> Tài liệu chuẩn để mọi thành viên biết: **repo nào chứa gì, thư mục nào sở hữu tính năng nào, dữ liệu/secret nằm ở đâu, và thay đổi phải đi qua cổng nào.** Khi bắt đầu một repo mới, dựng đúng cây thư mục dưới đây; không tự thêm tầng mới khi chưa sửa tài liệu này.

## 1. Nguyên tắc cấu trúc

1. **Một repo, một quyền sở hữu rõ ràng.** Repo plan chỉ chứa tri thức; mỗi repo code có một runtime duy nhất.
2. **Không monorepo.** Firmware, backend và frontend phát hành/rollback độc lập nên nằm ở repo riêng.
3. **Contract dùng chung chỉ mô tả, không nhân bản tùy tiện.** Schema tin nhắn, trạng thái lệnh và release metadata được định nghĩa tại `cloud-hub`; firmware và web dùng đúng phiên bản đã chốt.
4. **Secret không đi vào source.** DeepSeek key chỉ ở Cloud runtime; `device_token` chỉ ở NVS từng robot và bảng sản xuất ngoài git.
5. **Thay đổi kiến trúc đi trước code.** Sửa tài liệu này trước, rồi sửa code ở repo sở hữu.

## 2. Bản đồ 4 repository

| Repository | Runtime / đầu ra | Sở hữu | Release độc lập |
|---|---|---|---|
| `project-plan` | Tài liệu tĩnh + dashboard HTML | Requirements, ADR/quyết định, workflow, task 00–11, checklist, SOP | Không deploy sản phẩm |
| [`esp32-firmware`](https://github.com/ESP32-modules/esp32-firmware) | ESP-IDF firmware cho ESP32-S3 | Wi-Fi/SoftAP portal, camera/audio/display, motion, battery/RTC, OTA client, danh tính thiết bị | File `.bin` theo Git tag |
| [`cloud-hub`](https://github.com/ESP32-modules/cloud-hub) | FastAPI backend chạy dev PC hoặc VPS/cloud | DeepSeek, STT/TTS, face, memory, alarm/music/search, devices DB, command queue, release registry | Docker image / server release |
| [`iot-bot-web`](https://github.com/ESP32-modules/iot-bot-web) | Admin Web + PWA phụ huynh | Quản lý robot, enroll/debug, gửi cấu hình và OTA theo UUID | Static web release |

```text
project-plan (docs/tasks/dashboard)
       │  mô tả contract, gate, quy trình
       ▼
esp32-firmware ──WSS/HTTPS──► cloud-hub ──REST/WS──► iot-bot-web
       ▲                         │  DeepSeek, STT/TTS, DB, queue
       └──── OTA command ────────┘
```

### Ranh giới không được phá

| Việc | Sở hữu đúng | Không đặt ở |
|---|---|---|
| SoftAP captive portal tại `192.168.4.1` | `esp32-firmware` | `iot-bot-web` |
| DeepSeek API key và prompt runtime | `cloud-hub` | Firmware/web/git |
| `device_uuid`, `device_token` gốc | NVS của từng robot | Source, dashboard, static web |
| Quyết định robot nào nhận firmware nào | `cloud-hub` release/command service | File JSON dùng chung không qua kiểm soát |
| File `.bin` phát hành | Release storage của `esp32-firmware` hoặc object storage | Repo `project-plan` |
| Admin/PWA điều khiển từ xa | `iot-bot-web` gọi `cloud-hub` | ESP32 firmware |

## 3. Cây thư mục chuẩn từng repo

### 3.1 `project-plan` — repo hiện tại, chỉ tài liệu

```text
project-plan/
├─ README.md                  # Điểm vào cho thành viên mới
├─ PLAN.md                    # Master plan, vision và success criteria
├─ dashboard/
│  └─ index.html              # Dashboard tài liệu tĩnh (không gọi API robot)
├─ architectures/             # Task breakdown 00–11, mỗi bước một file
│  ├─ README.md
│  ├─ 00-decisions.md
│  ├─ 01-hardware-power-shell.md
│  ├─ 02-firmware-skeleton-identity.md
│  ├─ 03-wifi-softap-portal.md
│  ├─ 04-cloud-hub-protocol.md
│  ├─ 05-deepseek-chat-memory.md
│  ├─ 06-voice-music-alarm.md
│  ├─ 07-face-recognition.md
│  ├─ 08-motion-safety.md
│  ├─ 09-battery-rtc-charging.md
│  ├─ 10-versioning-ota-uuid.md
│  └─ 11-handover-fleet-ops.md
├─ docs/                      # Tài liệu chuyên sâu theo chủ đề
│  ├─ 01-requirements.md
│  ├─ 02-wifi.md
│  ├─ 03-chat-memory.md
│  ├─ 04-face-identity.md
│  ├─ 05-ai-research.md
│  ├─ 06-roadmap.md
│  ├─ 07-power-safety-ota.md
│  ├─ 08-deepseek-api.md
│  ├─ 09-device-admin.md
│  ├─ 11-complete-guide.md
│  └─ 12-project-structure.md  # Tài liệu này
├─ assets/                    # Ảnh concept/BOM tham chiếu thuộc phạm vi nhỏ
└─ .gitignore
```

Không đặt `firmware/`, `backend/`, `web/`, file `.bin`, `.env`, database hay secret tại repo này.

### 3.2 `esp32-firmware` — ESP-IDF trên ESP32-S3

```text
esp32-firmware/
├─ CMakeLists.txt
├─ sdkconfig.defaults
├─ partitions.csv             # nvs, otadata, ota_0, ota_1
├─ main/
│  ├─ app_main.c               # Boot, thứ tự khởi tạo, vòng đời task
│  ├─ app_config.h             # URL logic/config biên dịch dùng chung, không secret
│  ├─ device_identity.c/.h     # Đọc UUID/token từ NVS, không ghi log token
│  ├─ wifi_provision.c/.h      # SoftAP AP+STA, DNS/HTTP captive portal, lưu/khôi phục Wi-Fi
│  ├─ ws_client.c/.h           # WSS register/heartbeat/command/ack
│  ├─ ota_client.c/.h          # Kiểm tra manifest, tải, verify, ghi slot trống, rollback logic
│  ├─ camera.c/.h
│  ├─ audio_in.c/.h            # Mic/VAD/pcm gửi Hub
│  ├─ audio_out.c/.h           # PCM/TTS/nhạc ra loa, ducking khi thu
│  ├─ display.c/.h             # Emotion/sleep/setup/update/offline
│  ├─ motion.c/.h              # State machine ToF/bumper, khóa motor theo ngữ cảnh
│  ├─ battery.c/.h             # MAX17048, ngưỡng cắt motor/hoãn OTA
│  ├─ rtc_alarm.c/.h           # DS3231/NVS alarm và timer nhạc
│  └─ Kconfig.projbuild
├─ components/                 # Chỉ tách component khi dùng lại/test riêng
│  ├─ board/                   # Pin map, khởi tạo phần cứng theo revision board
│  └─ portal_web/              # HTTP handlers của captive portal
├─ www/                        # Trang cấu hình nhỏ nhúng vào firmware (≤ nhu cầu local)
│  ├─ index.html
│  ├─ app.js
│  └─ style.css
├─ tools/                      # Script dev/sản xuất không chứa token mẫu thật
│  ├─ provision_device.py      # Ghi UUID/token vào NVS một robot
│  └─ flash_release.sh/.ps1
├─ tests/
│  ├─ host/                    # Unit test logic không cần phần cứng nếu có
│  └─ bench/                   # Checklist test bàn: camera/audio/motion/pin/RTC
└─ .github/workflows/build.yml # Build theo tag → Release .bin + SHA256 + manifest
```

Quy tắc firmware:

- `app_config.h` chỉ chứa URL logic ổn định như `https://ota.yourdomain.com/version.json`; không chứa IP VPS tạm thời hay token.
- `device_token` không bao giờ hardcode trong source; script sản xuất ghi vào NVS theo từng robot.
- Nhiều board revision thì đổi pin map trong `components/board/`, không rải `GPIO_NUM_x` khắp module nghiệp vụ.
- File trong `www/` phải nhỏ, không framework nặng, không gọi Internet; chỉ phục vụ khi điện thoại nối SoftAP.

### 3.3 `cloud-hub` — FastAPI backend

```text
cloud-hub/
├─ pyproject.toml
├─ Dockerfile
├─ docker-compose.yml          # Dev/prod có env riêng; prod không commit .env thật
├─ .env.example                # Chỉ tên biến + mô tả, giá trị giả
├─ app/
│  ├─ main.py                  # App factory, router, WebSocket gateway
│  ├─ core/
│  │  ├─ config.py             # Đọc env: DB, DeepSeek, JWT/admin, storage
│  │  ├─ security.py           # Hash token, admin auth, rate limit
│  │  └─ logging.py
│  ├─ api/
│  │  ├─ devices.py            # Register/heartbeat/list/detail
│  │  ├─ commands.py           # Tạo/hủy lệnh, trạng thái lệnh
│  │  ├─ chat.py               # Text chat/debug và phiên
│  │  ├─ faces.py              # Enroll/query/forget theo person_id
│  │  ├─ alarms.py
│  │  ├─ music.py
│  │  └─ releases.py           # Danh sách/gán firmware release theo UUID
│  ├─ ws/
│  │  ├─ device_gateway.py     # Kết nối robot, heartbeat, command/result
│  │  └─ protocol.py           # Schema tin nhắn bot↔Hub (nguồn contract)
│  ├─ services/
│  │  ├─ deepseek_client.py    # Chat completions + tool-calling
│  │  ├─ memory_service.py     # Facts ngắn/dài hạn, forget
│  │  ├─ face_service.py       # Detect/embedding/gallery matching
│  │  ├─ speech_service.py     # STT/TTS adapters
│  │  ├─ assistant_tools.py    # Search/alarm/music/move tool registry
│  │  ├─ device_service.py     # Trạng thái online/pin/fw/protocol
│  │  └─ ota_service.py        # Release registry, gán UUID, command lifecycle
│  ├─ db/
│  │  ├─ models.py             # devices, people, embeddings, facts, alarms, commands, releases, events
│  │  ├─ session.py
│  │  └─ repositories.py       # Truy vấn theo quy tắc nghiệp vụ
│  └─ schemas.py               # Request/response dùng chung với web nếu cần
├─ migrations/                 # Alembic khi chuyển từ SQLite dev sang Postgres prod
├─ tests/
│  ├─ unit/
│  ├─ integration/
│  └─ fixtures/
├─ deploy/
│  ├─ Caddyfile.example
│  └─ backup.md                # Quy trình backup/restore/server replacement
└─ README.md                   # Cách chạy local, env, test, deploy
```

Quy tắc backend:

- Runtime không chứa firmware; file `.bin` chỉ được tham chiếu bằng URL/SHA256 của release storage.
- `app/ws/protocol.py` là nơi chốt schema. Đổi schema phải tăng `protocol`, ghi migration tương thích và test firmware trước khi OTA hàng loạt.
- DB production và thư mục enroll/log/audio tạm nằm ngoài git; backup định kỳ ra object storage/server khác.
- `.env.example` không bao giờ chứa key thật hay token thật.

### 3.4 `iot-bot-web` — Admin Web + PWA phụ huynh

```text
iot-bot-web/
├─ package.json
├─ vite.config.ts              # Hoặc cấu hình tương đương, chốt một framework
├─ index.html
├─ public/
│  ├─ manifest.webmanifest     # Cài như PWA trên iOS/Android
│  └─ icons/
├─ src/
│  ├─ main.tsx                 # Entry duy nhất, phân tuyến theo vai trò
│  ├─ app/
│  │  ├─ router.tsx
│  │  └─ session.ts            # Phiên admin/phụ huynh tách bạch
│  ├─ lib/
│  │  ├─ api-client.ts         # Gọi cloud-hub REST, không gọi ESP32 trực tiếp
│  │  └─ realtime.ts           # Trạng thái robot nếu dùng WebSocket phía user
│  ├─ admin/
│  │  ├─ DeviceListPage.tsx    # Danh sách theo UUID, pin, fw, online
│  │  ├─ DeviceDetailPage.tsx  # Log, lệnh, cấu hình, OTA theo UUID
│  │  └─ ReleasePage.tsx       # Chọn release và canary target
│  ├─ parent/
│  │  ├─ RobotHomePage.tsx     # Trạng thái, báo thức, nhạc, cấu hình
│  │  └─ WifiSetupGuide.tsx    # Hướng dẫn vào SoftAP bằng điện thoại
│  └─ shared/
│     ├─ components/
│     └─ types.ts              # Type suy từ contract của cloud-hub
└─ tests/
   ├─ unit/
   └─ e2e/
```

Quy tắc web:

- Web không chứa DeepSeek key, `device_token` của robot hay logic quyết định OTA. Mọi quyền do backend kiểm tra lại.
- Trang SoftAP tại `192.168.4.1` **không thuộc repo này**; web chỉ hướng dẫn người dùng kết nối vào AP của firmware.
- Admin và parent dùng chung codebase nhưng tách route/guard; tài khoản phụ huynh không được thấy token, log nội bộ hay lệnh OTA toàn đội.

## 4. Contract dùng chung

Ba repo code giao tiếp qua hai contract. Đổi contract phải sửa cả ba phía và test theo gate.

| Contract | Nơi định nghĩa chuẩn | Người dùng | Thay đổi bắt buộc |
|---|---|---|---|
| Bot ↔ Hub qua WSS/HTTPS | `cloud-hub/app/ws/protocol.py` | `esp32-firmware`, `cloud-hub` | Tăng `protocol`; tương thích ngược trong giai đoạn rollout |
| Web ↔ Hub qua REST/WS | `cloud-hub/app/schemas.py` + OpenAPI | `iot-bot-web`, `cloud-hub` | Version API hoặc giữ backward-compatible |
| Release metadata | `cloud-hub` release service + manifest OTA tĩnh | Firmware OTA client, Admin Web | Có `version`, `url`, `sha256`, `min_battery_percent`, `protocol_min` |

Tên trường thống nhất toàn hệ thống:

```text
device_uuid, device_token (chỉ robot giữ bản gốc), fw, protocol,
battery, charging, command_id, action, status, error_code, error_detail
```

Hub→Bot dùng `speak` cho mọi câu robot nói ra. Trạng thái lệnh dùng chung:

```text
queued → sent → accepted → running → success
                         ↘ deferred / failed / rolled_back / cancelled
```

## 5. Vòng đời thay đổi (change flow)

```text
1. Mở task trong project-plan
   - Nêu repo sở hữu, architecture 00–11 liên quan và gate kiểm chứng.
2. Nếu đổi contract/quyết định:
   - Sửa tài liệu trong project-plan trước.
3. Sửa code đúng repo sở hữu.
   - Firmware: build + bench test.
   - Hub: unit/integration test + migration/backup.
   - Web: unit/e2e test + kiểm tra quyền.
4. Phát hành theo kênh riêng:
   - Firmware: tag + Release .bin.
   - Hub: Docker/server release.
   - Web: static release.
5. Triển khai có kiểm soát:
   - Backend tương thích trước.
   - Firmware canary đúng 1 UUID, theo dõi heartbeat/log.
   - Mở rộng dần hoặc rollback theo bước 10–11.
6. Cập nhật dashboard/tài liệu nếu trạng thái, quy trình hay gate thay đổi.
```

## 6. Secret, dữ liệu và artifact: đặt ở đâu

| Loại | Đặt đúng | Tuyệt đối không đặt |
|---|---|---|
| DeepSeek API key | `.env`/secret của Cloud runtime | Firmware, web, project-plan, git history |
| `device_token` gốc | NVS từng robot + bảng sản xuất ngoài git | Source, dashboard, static JS |
| Token phía server | Lưu hash trong DB của `cloud-hub` | File cấu hình public |
| File `.bin` phát hành | GitHub Release/R2/object storage được Hub tham chiếu | Repo `project-plan` |
| Memory/face/alarms/log production | DB/filesystem của Cloud runtime + backup ngoài server | Repo bất kỳ |
| Ảnh robot/BOM tham chiếu | `project-plan/assets/` khi cần cho tài liệu | Thay thế thư mục code |

## 7. Thứ tự tạo repo và đặt tên

```text
1. project-plan       Đã có: ESP32-modules/project-plan
2. esp32-firmware     Đã có: ESP32-modules/esp32-firmware (base + PLAN.md); GitHub Actions tạo Release .bin
3. cloud-hub          Đã có: ESP32-modules/cloud-hub (base + PLAN.md); là nguồn contract
4. iot-bot-web        Đã có: ESP32-modules/iot-bot-web (base + PLAN.md)
```

Tên trên là quy ước cuối cùng của dự án. URL chính thức đã được ghi vào `README.md`, `docs/12-project-structure.md` và dashboard. Không đổi tên repo sở hữu mà không sửa tài liệu này.

## 8. Gate đồng bộ cấu trúc

```text
[ ] Mỗi tính năng thuộc đúng một repo sở hữu
[ ] Không có secret, .bin hay DB production trong project-plan
[ ] Firmware không chứa DeepSeek key; web không chứa device_token gốc
[ ] Contract protocol/API được định nghĩa ở cloud-hub và có version
[x] URL repo thật đã được ghi vào README/architecture/dashboard
[ ] Quy trình release/rollback của từng repo được ghi trong README của repo đó
```

## Liên kết liên quan

- Tổng quan thành viên: [Project Dashboard](../dashboard/index.html)
- Kiến trúc từng bước: [../architectures/README.md](../architectures/README.md)
- Quyết định nền tảng: [../architectures/00-decisions.md](../architectures/00-decisions.md)
- Guide triển khai: [11-complete-guide.md](11-complete-guide.md)
- OTA/versioning: [../architectures/10-versioning-ota-uuid.md](../architectures/10-versioning-ota-uuid.md)
