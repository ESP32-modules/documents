# 17 — Thiết kế hệ thống & cách quản lý repo (ESP32-modules)

> Org: <https://github.com/ESP32-modules>  
> Mục đích: một nguồn sự thật duy nhất cho việc **repo nào sở hữu phần nào**,
> release/version ra sao, và khi nào mới cần tách thêm repo (ví dụ plugin).

## 1. Mô hình tổng

```text
                         ┌────────────────────────────┐
                         │  project-plan  (docs/cta)  │
                         │  kiến trúc · task · ops    │
                         └─────────────┬──────────────┘
                                       │ chuẩn & gate
        ┌──────────────────────────────┼──────────────────────────────┐
        ▼                              ▼                              ▼
┌───────────────┐            ┌─────────────────┐            ┌────────────────┐
│ esp32-firmware│◄──HTTPS/WSS─►│   cloud-hub     │◄──HTTPS───►│  iot-bot-web   │
│ robot ESP32-S3│  heartbeat   │ FastAPI · "não" │  /api/v1    │ PWA tĩnh       │
│ cảm biến/OTA  │  lệnh/UUID   │ DeepSeek · DB   │  theo UUID  │ GitHub Pages   │
└───────────────┘            └─────────────────┘            └────────────────┘
        ▲
        │ (khi loader xong) tải gói plugin đã ký
┌──────────────────────────────────────────────┐
│ iot-bot-plugins  (CHỈ tạo khi plugin tải động) │
│ catalog.json · manifest · SHA256 · Releases    │
└──────────────────────────────────────────────┘
```

Nguyên tắc xuyên suốt:

1. **Web không gọi thẳng robot, không giữ secret.** Mọi lệnh đi qua Hub theo UUID.
2. **Hub là "não" + nguồn trạng thái mong muốn (desired state).** DeepSeek key,
   STT/TTS, face, memory chỉ nằm ở Hub.
3. **Firmware là "thân".** Cảm biến/cơ khí/màn hình/OTA-client nằm ở robot;
   danh tính (`device_uuid`, token) lưu NVS, sinh lúc nạp factory — không hardcode trong git.
4. **Mỗi robot một UUID riêng.** Nhiều robot chung một **workspace**;
   mỗi robot giữ **location_detail** riêng. Không dùng tên làm khóa.

## 2. Các repo lõi (đã có — giữ nguyên 4 repo)

| Repo | Sở hữu | Không sở hữu | Release |
|---|---|---|---|
| `project-plan` | Docs 01–17, kiến trúc, task 00–11, dashboard, runbook | Code chạy thật | Push `main` → GitHub Pages |
| `esp32-firmware` | ESP-IDF: Wi-Fi/SoftAP portal `192.168.4.1`, identity NVS, camera/mic/loa/màn hình, motion/ToF, pin/RTC, OTA client (dual partition, verify SHA256, rollback) | DeepSeek key, logic AI phía server | Tag `fw-vX.Y.Z` → GitHub Release kèm `.bin` + `version.json` |
| `cloud-hub` | FastAPI: DeepSeek/STT/TTS/face/memory, devices DB, heartbeat, command queue, release firmware theo UUID, **plugin catalog + desired state**, LAN bridge | Portal SoftAP, UI | Deploy server (Railway/Render/Oracle…), tag `hub-vX.Y.Z` |
| `iot-bot-web` | PWA tĩnh: chọn robot, quản lý plugin, điều khiển, bộ nhớ, lịch, OTA-gán-theo-UUID. Demo mode khi không có Hub | Secret, gọi thẳng robot, quét LAN | Push `main` → GitHub Pages, bump `sw.js` mỗi lần đổi static |

### Plugin hiện nay nằm ở đâu?

- Catalog thật: `cloud-hub/app/domains/plugins/catalog.py`
- Web demo: `iot-bot-web/js/lib/demo-data.js` (bản demo, phải khớp catalog Hub)
- Trạng thái cài/bật/config lưu **theo từng UUID** ở Hub
  (`/api/v1/devices/{uuid}/plugins/...`), robot đồng bộ ở heartbeat kế tiếp
- Firmware hiện mới **toggle feature module có sẵn** — chưa có loader tải code plugin

## 3. Khi nào tạo repo thứ 5: `iot-bot-plugins`?

**Chưa cần bây giờ.** Chỉ tách khi đạt cả 3 điều kiện của loader plugin động:

1. Firmware có loader: tải gói → verify chữ ký/SHA256 → nạp/chạy → rollback khi lỗi
2. Plugin đóng gói độc lập với firmware (ra bản mới không cần nạp lại firmware)
3. Có plugin của bên thứ ba / nhiều tác giả đóng góp

Cấu trúc đề xuất lúc đó (repo chứa **artifact đã build**, không chứa source C++):

```text
iot-bot-plugins/
├── catalog.json                 # sinh từ manifest, Hub đọc trực tiếp
└── plugins/
    └── voice-assistant/
        ├── manifest.json        # id, version, download_url, sha256,
        │                        # requires[], permissions[], settings_schema
        └── voice-assistant-0.5.0.pkg
```

Source của plugin vẫn nằm trong `esp32-firmware/components/plugins/<id>/`;
repo `iot-bot-plugins` chỉ phát hành qua GitHub Releases. Mỗi manifest bắt buộc có
`version`, `download_url`, `sha256`, danh sách phụ thuộc và quyền yêu cầu —
Hub chặn cài nếu thiếu phụ thuộc đang bật.

Repo phụ tùy chọn: `ESP32-modules/.github` — chỉ chứa profile org, issue/PR template
dùng chung. Chỉ tạo khi org có nhiều người đóng góp.

**Tiêu chí tách repo (áp dụng chung):** khác nhịp release, khác người sở hữu,
artifact lớn/phát hành riêng, hoặc ranh giới bảo mật riêng. Không tách chỉ vì "cho gọn".

## 4. Hợp đồng dữ liệu & phiên bản (versioning)

| Thứ | Nguồn sự thật | Quy tắc |
|---|---|---|
| API Hub | `cloud-hub/app/domains/*/schemas.py` (prefix `/api/v1`) | Đổi breaking → bump `/v2`, không sửa lén `/v1` |
| Plugin catalog | `cloud-hub/.../plugins/catalog.py` | Web demo-data chỉ là bản sao demo; CI kiểm tra khớp |
| Plugin manifest (sau này) | `iot-bot-plugins/catalog.json` | Hub chỉ đọc, không tự chế thêm field |
| Firmware version | Heartbeat gửi lên Hub | Hub giữ min firmware hỗ trợ; web hiển thị theo UUID |
| Desired vs actual | Hub lưu **desired**; robot báo **actual** khi heartbeat | UI phải phân biệt "đã gán" và "robot đã nhận" |

Ma trận tương thích cần ghi ở mỗi lần release: `firmware ≥ x` ↔ `hub ≥ y` ↔ `web ≥ z`.

## 5. Nhánh, tag, release

```text
main                # luôn xanh, merge bằng PR ngắn
feat/<việc>         # vd feat/plugin-toggle-ui
fix/<việc>
```

- Tag độc lập theo repo: `fw-v0.2.0`, `hub-v1.3.0`, `web-v1.1.0` — không tag chung 4 repo.
- OTA: chỉ gán cho **đúng UUID** cần update; robot tự tải từ GitHub Release ở
  heartbeat kế tiếp, tự kiểm tra và quay về bản cũ nếu boot lỗi.
- Web tĩnh: mỗi lần đổi file tĩnh phải bump `CACHE_VERSION` trong `sw.js`
  (và `?v=N` trên CSS) — nếu không điện thoại sẽ dính cache cũ.

## 6. CI tối thiểu cho từng repo

| Repo | Kiểm tra bắt buộc trước khi merge |
|---|---|
| `esp32-firmware` | Build ESP-IDF xanh; không commit secret/token |
| `cloud-hub` | `pytest` + `ruff` xanh (hiện 24 test) |
| `iot-bot-web` | `node --check` mọi JS; không trùng/thiếu DOM id; bump sw |
| `project-plan` | Link nội bộ không gãy; dashboard mở được |

## 7. Môi trường & secret

| Môi trường | Backend | Dữ liệu web |
|---|---|---|
| Demo (GitHub Pages) | Không | localStorage của trình duyệt |
| Local dev | `cloud-hub` chạy máy dev (`127.0.0.1:8000`) | Hub local qua form "Kết nối Hub" |
| Production | Cloud Hub trên server, DeepSeek key trong `.env` server | Hub thật theo URL đã cấu hình |

Secret chỉ được nằm ở: `.env` của cloud-hub trên server, và NVS của từng robot.
Tuyệt đối không đưa token/API key vào firmware, web hay git.

## 8. Quản lý công việc

- Task/gate chuẩn nằm ở `project-plan` (mục 00–11); issue code mở ở repo sở hữu phần việc đó.
- Dùng label thống nhất toàn org: `firmware`, `hub`, `web`, `docs`, `plugin:<id>`, `ota`, `wifi`.
- Một thay đổi xuyên repo (vd thêm plugin mới) đi theo thứ tự:
  1) thêm catalog ở `cloud-hub` → 2) module firmware → 3) UI/màn hình ở `iot-bot-web`
  → 4) đồng bộ `demo-data.js` → 5) cập nhật docs ở `project-plan`.
- Xong mỗi bước phải ghi rõ: robot nào (UUID) đã được gán, bản nào, đã đồng bộ chưa.

## 9. Quyết định đã chốt

- Giữ **4 repo lõi**, chưa tạo repo plugin riêng.
- Plugin = feature pack do Hub quản lý desired-state theo UUID; firmware toggle module có sẵn.
- Khi loader động hoàn thành mới tạo `iot-bot-plugins` cho artifact/manifest.
