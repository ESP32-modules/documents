# IoT Companion Bot — Master Plan

## 1. Product vision

Robot bánh xích nhỏ (xem `assets/iot-bot-concept.jpg`) có thể:

1. **Sạc pin** (USB‑C + Li-ion/LiPo)
2. **Tự hãm** — giảm tốc / dừng, va chạm nhẹ không vỡ
3. **Cảm biến tự lùi** khi gần vật cản
4. **Trò chuyện** (giọng / chữ) + nhớ người dùng
5. **Kết nối Wi‑Fi**
6. **OTA** — tự tải và nạp firmware mới
7. **Gọi API** — chat qua **DeepSeek** (key trên hub)

Thêm (plan trước): nhận diện A / mẹ A / khách → học tên X; mặt cảm xúc trên màn hình.

```text
┌─────────────────────────────────────────────────────────┐
│  HUB (PC / Pi)                                          │
│  DeepSeek API · Memory · Face · OTA .bin · STT/TTS      │
└──────────────────────────▲──────────────────────────────┘
                           │ Wi‑Fi (WebSocket / HTTPS)
┌──────────────────────────┴──────────────────────────────┐
│  ROBOT: ESP32-S3 + cam + mic + loa + LCD + motor        │
│         + cảm biến khoảng cách + bumper + pin/sạc       │
│  Local: tránh vật cản / lùi · OTA client · audio/video  │
└─────────────────────────────────────────────────────────┘
```

**Quy tắc:** Bot = thân (cảm biến, motor, Wi‑Fi). Hub = não (DeepSeek, memory, face, host OTA). API key **không** nhét vào firmware.

Chi tiết yêu cầu VN: [docs/01-requirements.md](docs/01-requirements.md) · **Guide triển khai tổng hợp (phần cứng, phần mềm, nạp máy, bàn giao, cập nhật theo UUID): [docs/11-complete-guide.md](docs/11-complete-guide.md)**

---

## 2. Bảy yêu cầu → cách làm

### 2.1 Sạc pin

Pin 1S + mạch sạc USB‑C (TP4056/BMS) + đo % pin; pin yếu thì cắt motor. Chi tiết: [docs/07-power-safety-ota.md](docs/07-power-safety-ota.md)

### 2.2 Tự hãm / đâm không vỡ

Bumper mềm + camera/màn hình lõm vào khung + giảm PWM khi gần vật + dừng khẩn khi quá gần / đụng switch. Cùng file trên.

### 2.3 Cảm biến tự lùi

ToF (VL53L0X) hoặc HC-SR04 phía trước: gần → **STOP → REVERSE → TURN → đi tiếp**. Không tự đi khi đang chat / sạc / OTA.

### 2.4 Trò chuyện

Mic → STT → hub ghép memory → **DeepSeek** → TTS → loa. Memory theo người: [docs/03-chat-memory.md](docs/03-chat-memory.md)

### 2.5 Wi‑Fi

SoftAP lần đầu → lưu NVS → lần sau tự join → kết nối hub. [docs/02-wifi.md](docs/02-wifi.md)

### 2.6 OTA firmware mới

Dual OTA partition; hub host `version.json` + `.bin`; bot tải, verify SHA256, flash, rollback nếu boot lỗi. [docs/07-power-safety-ota.md](docs/07-power-safety-ota.md)

### 2.7 DeepSeek API

Hub gọi `https://api.deepseek.com` (chat completions); bot chỉ nói chuyện với hub. [docs/08-deepseek-api.md](docs/08-deepseek-api.md)

### Nhận diện người (giữ từ trước)

| Face | Hành vi |
|------|---------|
| A | “Xin chào A!” |
| Mẹ của A | “Xin chào mẹ của A!” |
| Lạ | “Bạn là ai?” → X → lần sau biết X |

[docs/04-face-identity.md](docs/04-face-identity.md)

---

## 3. Hardware (mục tiêu sản phẩm)

| Part | Role |
|------|------|
| ESP32-S3 (8–16 MB flash, OTA dual) | MCU chính |
| Camera OV2640/5640 | Mặt / nhận diện |
| INMP441 + amp + loa | Trò chuyện |
| TFT (ST7789…) | Mắt / miệng |
| Driver motor + khung bánh xích | Di chuyển |
| VL53L0X hoặc HC-SR04 + bumper | Tự lùi / tự hãm |
| 18650/LiPo + USB‑C sạc + chia áp ADC | Pin & sạc |

**MVP bàn làm việc:** USB cấp nguồn trước; pin + cảm biến + motor gắn sớm theo roadmap (không để cuối mãi).

---

## 4. Software architecture

Project được chia thành 4 repository độc lập. Cây thư mục và ranh giới sở hữu chuẩn nằm ở [docs/12-project-structure.md](docs/12-project-structure.md).

```text
project-plan/     Docs, dashboard, task 00–11, checklist/gate (repo này)
esp32-firmware/   ESP-IDF: Wi-Fi/SoftAP portal, camera/audio/display,
                  motion, battery/RTC, OTA client, device identity
cloud-hub/        FastAPI: DeepSeek, STT/TTS, face, memory, assistant tools,
                  devices DB, command queue, release theo UUID
iot-bot-web/      Admin Web + PWA phụ huynh; không chứa SoftAP portal của ESP32
```

`project-plan` không còn dùng các thư mục `firmware/`, `backend/`, `web/` làm nơi chứa code; đó là cấu trúc nội bộ của từng repo riêng.

### Chat path

```text
User voice → bot → hub STT → DeepSeek(messages + facts) → TTS → bot
```

### Avoid path (on-device, no cloud)

```text
distance / bumper → stop → reverse → turn
```

---

## 5. Phased build

| Phase | Outcome |
|-------|---------|
| **0** | Plan (repo này) |
| **1** | Wi‑Fi + hub heartbeat |
| **2** | Chat text qua hub → **DeepSeek** + memory |
| **3** | Camera + chào A / mẹ A / học X |
| **4** | Voice STT/TTS |
| **5** | Cảm biến tự lùi + tự hãm + motor |
| **6** | Pin sạc + OTA + vỏ |

Chi tiết: [docs/06-roadmap.md](docs/06-roadmap.md)

---

## 6. Risks

| Risk | Mitigation |
|------|------------|
| ESP32 yếu cho LLM | DeepSeek trên cloud qua hub |
| Hết quota / DeepSeek lỗi | Câu trả lời fallback + mặt buồn |
| OTA giữa chừng mất điện | Chặn OTA khi pin thấp; dual slot + rollback |
| Đâm vỡ | Tốc độ thấp + cảm biến + bumper mềm |
| Key lộ | Chỉ `.env` trên hub |

**Đã chốt:** LLM = DeepSeek. Còn mở: tiếng Việt / Anh / cả hai; hub = PC hay Pi.

---

## 7. Success criteria (v1)

- [ ] Sạc được qua USB‑C, bot chạy pin
- [ ] Gần tường → dừng / lùi, không full-speed đâm vỡ
- [ ] Trò chuyện được (ít nhất text) qua DeepSeek
- [ ] Wi‑Fi setup + tự reconnect
- [ ] OTA lên bản firmware mới thành công (+ rollback nếu cần)
- [ ] Hub gọi DeepSeek bằng API key; bot không chứa key
- [ ] (Bonus cùng v1) Hello A / mẹ A / học tên khách
