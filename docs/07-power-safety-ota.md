# Pin sạc · tự hãm / tự lùi · OTA

## 1. Có thể sạc pin

### Phần cứng đề xuất

| Thành phần | Vai trò |
|------------|---------|
| Pin 18650 hoặc LiPo 1S (3.7 V) | Nguồn chính |
| Mạch sạc USB‑C (TP4056 + bảo vệ, hoặc module có BMS) | Sạc an toàn, chống quá dòng/quá xả |
| Boost 5 V / LDO 3.3 V | Cấp ESP32, motor driver, loa |
| Nút / jack sạc lộ ra thân robot | Cắm sạc như đồ chơi |

### Phần mềm

- Đọc điện áp pin (ADC chia áp) hoặc chip fuel gauge (MAX17048) nếu muốn % chính xác
- Màn hình / LED: đang sạc · đầy · yếu
- **Ngưỡng cắt motor** khi pin thấp (tránh hỏng pin và robot “chết” giữa đường)
- Khi đang cắm sạc: có thể khóa di chuyển (chỉ chat / OTA)

### An toàn

- Không sạc LiPo không có bảo vệ
- Tách nguồn motor và logic nếu nhiễu / sụt áp
- Cầu chì / polyfuse trên nhánh motor

---

## 2. Tự hãm — đâm vào rồi vỡ không sao

Mục tiêu: va chạm nhẹ **không làm vỡ** vỏ / camera / bánh.

### Cơ khí

- Thân / bumper trước **mềm** (TPU, cao su, lò xo)
- Camera và màn hình **lõm vào** trong khung, không nhô sát mép
- Tốc độ mặc định thấp trong nhà; “turbo” chỉ khi rõ đường trống

### Điều khiển (tự hãm)

```text
Đang chạy tiến
    │
    ├─ khoảng cách > an toàn     → tốc độ bình thường
    ├─ khoảng cách vùng cảnh báo → giảm PWM (hãm dần)
    ├─ khoảng cách vùng nguy hiểm → DỪNG ngay
    └─ bumper cứng bị nhấn         → DỪNG + lùi ngắn (failsafe)
```

- Dùng **hãm mềm** (giảm tốc), không chỉ phanh đột ngột rồi trượt đập mạnh
- Giới hạn PWM tối đa trong firmware (soft speed cap)
- Watchdog: mất đọc cảm biến → coi như nguy hiểm → dừng

---

## 3. Cảm biến tự lùi

### Cảm biến đề xuất

| Cảm biến | Ưu | Nhược |
|----------|-----|-------|
| **VL53L0X** (ToF) | Chính xác gần, nhỏ | Hơi đắt hơn HC-SR04 |
| **HC-SR04** (siêu âm) | Rẻ, dễ | Góc hẹp, nhiễu mềm/mỏng |
| **IR obstacle** | Rẻ | Phụ thuộc màu/ánh sáng |
| **Bumper switch** | Failsafe cuối | Chỉ khi đã chạm |

**MVP:** 1× ToF hoặc HC-SR04 **phía trước** + 1× bumper. Sau này thêm 2 bên nếu cần.

### Logic tự lùi (state machine)

```text
IDLE / CHAT
   │
DRIVE_FORWARD
   │ distance < D_stop
   ▼
STOP (0.2–0.5 s)
   ▼
REVERSE (0.5–1.5 s, tốc độ thấp)
   ▼
TURN_LEFT hoặc TURN_RIGHT (ngẫu nhiên hoặc theo cảm biến bên)
   ▼
DRIVE_FORWARD lại
```

- Trong lúc **trò chuyện / sạc / OTA**: không tự đi (tránh cắn dây, đụng chân)
- Có lệnh “dừng” bằng giọng / nút

---

## 4. Tự động nạp firmware mới (OTA)

### Cơ chế ESP32

1. Partition table **2 slot OTA** (`ota_0`, `ota_1`) + `otadata`
2. Bot định kỳ (hoặc sau boot) hỏi **máy chủ cập nhật**: `GET /firmware/latest`
3. Nếu `version` mới hơn bản đang chạy → tải `.bin` qua HTTPS/Wi‑Fi
4. Ghi vào slot không active → verify → `esp_ota_set_boot_partition` → reboot
5. Boot mới: báo “OK”; nếu crash liên tục → rollback về bản cũ (ESP-IDF hỗ trợ)

### Ai host file firmware?

| Giai đoạn | Host | Khi nào dùng |
|-----------|------|----------------|
| Dev trên bàn | Hub PC local | Bạn còn cắm USB / cùng Wi‑Fi |
| **Tặng con / mang đi nhà khác** | **Cloud OTA** (bắt buộc) | Bot ở nhà con — PC bạn không còn là hub |

Lab local **không đủ** sau khi tặng. Xem mục 5 bên dưới.

### Bảo mật tối thiểu

- Token thiết bị khi tải OTA
- Kiểm tra SHA256 của file trước khi flash
- Không OTA khi pin &lt; ngưỡng (tránh brick giữa chừng)
- Nút “bỏ qua OTA” / giữ boot để vào chế độ USB flash khẩn cấp

### Checklist firmware

- [ ] Partition OTA dual
- [ ] Version string trong binary
- [ ] Client tải + verify hash
- [ ] Rollback khi boot fail
- [ ] Báo UI mắt: “Updating…” trong lúc ghi flash

---

## 5. Tặng robot rồi — update firmware thế nào?

### Vấn đề

Sau khi tặng:

- Bot nằm nhà con, join **Wi‑Fi nhà con**
- PC/hub nhà bạn **không** còn trong mạng đó
- Không thể nhờ trẻ cắm USB + flash bằng tay mỗi lần

→ Bot phải **tự hỏi một máy chủ trên Internet** xem có bản mới không.

### Luồng thực tế (khuyến nghị)

```text
Bạn (developer)                Cloud                         Nhà con
───────────────                ─────                         ───────
Build firmware v1.2.3
Upload bot-v1.2.3.bin
+ version.json  ──────────►  https://ota.yourbot.com/
                             (hoặc GitHub Release /
                              Cloudflare R2 / S3)

                                              Bot mỗi ngày / mỗi boot:
                                              GET /firmware/latest.json
                                              {
                                                "version": "1.2.3",
                                                "url": "https://.../bot-v1.2.3.bin",
                                                "sha256": "abc..."
                                              }
                                              version bot < 1.2.3?
                                              → tải .bin → flash OTA → reboot
                                              → mắt: "Updating..."
```

**Bạn không cần đụng vào robot.** Chỉ cần Wi‑Fi nhà con còn Internet + pin đủ.

### `version.json` ví dụ

```json
{
  "version": "1.2.3",
  "url": "https://ota.example.com/firmware/bot-v1.2.3.bin",
  "sha256": "e3b0c44298fc1c149afbf4c8996fb924...",
  "min_battery_percent": 30,
  "notes": "Fix WiFi reconnect"
}
```

Firmware trong bot đã hardcode (hoặc cấu hình lúc setup):

- `OTA_BASE_URL=https://ota.example.com`
- `DEVICE_TOKEN=...` (mỗi robot một token, tránh người lạ tải lung tung)

### Ba cách host (chọn 1)

| Cách | Độ khó | Phí | Ghi chú |
|------|--------|-----|---------|
| **A. GitHub Release** ← nên dùng lúc đầu | Dễ | Free | Xem mục 5.1 bên dưới |
| **B. Cloudflare R2 / S3 + JSON** | Trung bình | Rẻ | Sạch, dễ kiểm soát |
| **C. VPS nhỏ chạy hub** | Nặng hơn | Thuê VPS | Vừa OTA vừa DeepSeek proxy cho nhà con |

### 5.1 OTA bằng GitHub Release — **được**

Có. Workflow gọn:

```text
Repo GitHub (vd. yourname/iot-bot-firmware)
    │
    └─ Releases → tag v1.2.3
           ├─ bot-v1.2.3.bin      (asset)
           └─ version.json        (asset)  ← hoặc latest.json luôn overwrite
```

**Bot hỏi gì?**

Cách đơn giản nhất (public release):

1. Bạn giữ file `version.json` ở một URL ổn định, ví dụ:
   - Release gắn tag `ota-manifest` chỉ chứa `version.json` (mỗi lần sửa thì re-upload asset), **hoặc**
   - Dùng GitHub API: `GET /repos/{owner}/{repo}/releases/latest`
2. Bot đọc `version` + `browser_download_url` của file `.bin` + `sha256`
3. Tải `.bin` bằng HTTPS → OTA

Ví dụ `version.json` trong Release:

```json
{
  "version": "1.2.3",
  "url": "https://github.com/OWNER/REPO/releases/download/v1.2.3/bot-v1.2.3.bin",
  "sha256": "...."
}
```

**Bạn mỗi lần ra bản mới:**

1. Build `.bin`
2. Tạo GitHub Release `v1.2.3`, đính kèm `.bin` + cập nhật `version.json`
3. Robot nhà con lần check sau sẽ thấy version cao hơn → tự cập nhật

**Lưu ý thực tế**

| Điểm | Chi tiết |
|------|----------|
| Public vs private | Public: bot tải thẳng, dễ nhất. Private: cần GitHub token trong firmware/hub — token lộ được thì rủi ro |
| HTTPS | ESP32 cần TLS (cert bundle) để tải GitHub |
| Rate limit | Ít robot = ổn. Nhiều máy poll API liên tục có thể bị limit → poll chậm (vd. 6–24h/lần) hoặc chỉ đọc `version.json` qua raw/release asset |
| DeepSeek | GitHub **chỉ** host firmware. Chat vẫn cần server/API key chỗ khác |
| Redirect | Link release asset có redirect; HTTP client OTA phải follow redirect |

**Kết luận:** GitHub Release = đủ cho OTA khi tặng 1–vài robot. Chat DeepSeek vẫn tách riêng (VPS/server hoặc gọi API qua chỗ bạn host key).

### Chat DeepSeek sau khi tặng (liên quan)

OTA ≠ chat. Sau khi tặng, **DeepSeek cũng không thể chỉ chạy trên PC nhà bạn.**

Cần một trong hai:

1. **Hub cloud / VPS** — bot nhà con → Internet → server bạn → DeepSeek (OTA + chat cùng chỗ)  
2. **App/hub nhẹ ở nhà con** — phức tạp hơn với người nhận quà  

**Khuyến nghị sản phẩm tặng được:** một **server nhỏ trên cloud** làm cả OTA + proxy DeepSeek + (tuỳ) memory. Face nặng có thể đơn giản hóa lúc đầu (chào theo giọng / app enroll).

### Trải nghiệm nhà con

1. Lần đầu: SoftAP / QR — nhập Wi‑Fi nhà con (+ có thể đăng ký device với server bạn)  
2. Hàng ngày: bot online → tự check OTA  
3. Có bản mới + pin ≥ 30% + đang cắm sạc (tuỳ chọn bắt buộc sạc): tự cập nhật  
4. Màn hình: mắt “đang cập nhật” 1–2 phút → reboot → “Xin chào” lại  
5. Lỗi: rollback bản cũ; bạn xem log trên server theo `device_id`

### Bạn làm gì mỗi lần ra version mới?

1. Sửa code → build `.bin`  
2. Upload lên cloud + sửa `version.json`  
3. Xong — robot nhà con tự lên trong vòng vài giờ (hoặc lần boot / sạc tiếp theo)  

Không ship USB, không đến nhà con (trừ khi brick nặng → hướng dẫn giữ nút Boot + cáp USB).

### Checklist “đủ điều kiện tặng”

- [ ] OTA URL trỏ **Internet**, không phải `192.168.x.x` nhà bạn  
- [ ] Bot check version định kỳ khi có Wi‑Fi  
- [ ] SHA256 + dual slot + rollback  
- [ ] Chặn OTA khi pin yếu  
- [ ] Server chat/DeepSeek cũng reachable từ nhà con (không phụ thuộc PC bạn bật)  
- [ ] Hướng dẫn 1 trang: nối Wi‑Fi, sạc, “đèn đang update”  
