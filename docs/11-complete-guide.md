# Guide tổng — phần cứng, phần mềm, nạp máy đầu tiên, bàn giao và cập nhật theo UUID

> Tài liệu này là bản đồ triển khai đầu-cuối (end-to-end) cho toàn bộ dự án.
> Các doc chuyên sâu vẫn giữ nguyên vai trò:
> Wi-Fi: [02-wifi.md](02-wifi.md) · Chat/memory: [03-chat-memory.md](03-chat-memory.md) ·
> Face: [04-face-identity.md](04-face-identity.md) · AI: [05-ai-research.md](05-ai-research.md) ·
> Roadmap: [06-roadmap.md](06-roadmap.md) · Pin/an toàn/OTA: [07-power-safety-ota.md](07-power-safety-ota.md) ·
> DeepSeek: [08-deepseek-api.md](08-deepseek-api.md) · Quản trị UUID: [09-device-admin.md](09-device-admin.md)

## 0. Nguyên tắc xuyên suốt

```text
BOT = cơ thể
  ESP32-S3 + camera + mic + loa + màn hình + motor + cảm biến + pin
  Thu/phát dữ liệu, tránh vật cản local, phát nhạc/alarm đã được cấu hình

CLOUD HUB = bộ não + kho
  DeepSeek + STT/TTS + face recognition + memory + lịch/nhạc/search
  Devices DB + command queue + firmware releases + admin web

FIRMWARE = phần chạy trong bot
  Chỉ OTA khi cần sửa code trong ESP32 (Wi-Fi, audio, motor, cảm biến, giao thức...)
  Prompt, cấu hình, tính năng AI sửa trên Hub thì KHÔNG cần OTA
```

**Kiến trúc chuẩn để bàn giao cho người khác:** một ESP32-S3 duy nhất trong mỗi robot —
một firmware, một cơ chế OTA, một lần rollback.

```text
┌──────────────────────────────────────────────────────────────┐
│ Cloud Hub (VPS/Fly/Railway)                                  │
│ DeepSeek | Memory | Face | STT/TTS | Alarm/Music/Search     │
│ Devices DB | Release OTA | Command queue | Admin Web        │
└──────────────────────────▲───────────────────────────────────┘
                           │ Internet: WSS + HTTPS
                           │ uuid + device_token
┌──────────────────────────┴───────────────────────────────────┐
│ Robot ESP32-S3                                               │
│ Wi-Fi | Camera | Mic/Loa | Màn hình | Motor | ToF | Pin      │
│ Local: tránh vật cản, alarm hẹn giờ, nhạc đang tải dở         │
└──────────────────────────────────────────────────────────────┘
```

> **Cổng quyết định kiến trúc (phải chốt trước khi mua/in vỏ hàng loạt):**
> Nếu BOM thực tế dùng thêm ESP32-C3 làm MCU phụ điều khiển motor/cảm biến thì
> phải bổ sung cả quy trình ESP32-S3 ghi firmware cho C3 qua UART, kiểm tra checksum,
> rollback và test đứt cáp giữa chừng. Chưa làm được việc đó thì **đừng bàn giao**
> robot hai MCU — khi đã tặng, bạn không cầm USB để sửa từng con được.

---

## PHẦN A — PHẦN CỨNG: cần làm gì

### A0. Hình dáng dự kiến (form factor chốt để làm vỏ)

![Hình dáng dự kiến — robot bánh xích hồng/trắng, đầu vuông, màn hình mặt đen lớn](../assets/de47269f-4bad-4e31-897c-daa27da8b646.jpg)

Đặc điểm nhận diện từ hình tham chiếu: đầu hình hộp bo góc hai tông hồng/trắng,
hai tai mèo trang trí trên đỉnh, **màn hình mặt đen hình vuông bo góc chiếm gần hết
mặt trước đầu**, thân dưới chứa bánh xích trắng với guồng bánh hồng lộ hai bên.

Hệ quả bắt buộc khi vẽ khuôn/in vỏ — các vị trí này **phải chừa sẵn từ lúc làm vỏ**,
in xong mới khoan/cắt sẽ xấu và khó bịt kín:

| Vị trí trên form dự kiến | Phần cứng đặt ở đó | Lưu ý thiết kế |
|---|---|---|
| Giữa hai "mắt" trên màn hình (vị trí mũi) hoặc trán trên màn hình | Camera OV5640/OV2640 | Lens phải có cửa sổ kính lộ thiên riêng. **Không đặt camera sau kính màn hình** (mờ/tối, không nhận diện mặt được). Khoét lỗ tròn nhỏ + vòng gờ bảo vệ, hơi lõm vào thân như yêu cầu chống va chạm |
| Cằm dưới / bumper mềm phía dưới màn hình | VL53L0X (ToF) + bumper switch | ToF cần cửa sổ hồng ngoại trong suốt với tia 940nm, đặt thấp sát đất để thấy chân tường. Bumper là dải mềm TPU/EVA chạy ngang — đây cũng là vùng hấp thụ va chạm |
| Hai tai mèo trên đỉnh đầu | LED trạng thái (light-pipe xuyên nhựa) | Hai đầu tai phát sáng theo trạng thái: xanh=online, chớp chậm=setup AP, đỏ=mất Wi-Fi, xanh dương chạy=đang OTA. Tránh để đèn LED trần |
| Đỉnh đầu, gần tai/trán | Lỗ mic INMP441 | Ưu tiên mặt trên/trước cách xa motor bánh xích để giảm tiếng motor lọt vào. Khoét 3–5 lỗ nhỏ Ø1mm, sau lỗ có lưới chắn bụi |
| Hai bên hông đầu hoặc mặt sau | Khe thoát tiếng loa | Vỏ hộp kín làm loa bí tiếng — phải có khe thoát khí ở mặt sau/hông; cân nhắc khoang loa riêng hướng ra sau |
| Mặt đáy thân | Nắp pin vặn ốc, nút giữ 5 giây (lỗ pinhole), công tắc nguồn trượt, nhãn AP/UUID | Đáy là chỗ duy nhất còn trống để cứu hộ không phá form mặt trước. Nút pinhole bấm bằng kẹp giấy, lõm vào tránh trẻ bấm nhầm |
| Sau thân hoặc đáy (gần nắp pin) | Cổng USB-C sạc + flash khẩn cấp, lỗ giữ BOOT | Cắm sạc kiểu đồ chơi cắm dây vào sau lưng; BOOT có thể là test-pad ép bằng nhíp khi mở nắp đáy (chỉ dùng lúc robot còn ở nhà dev) |
| Khung màn hình | Bezel giữ TFT ST7789 240×240 | Màn vuông bo góc trong hình khớp tấm TFT IPS 1.54" 240×240; đo kích thước thật của tấm mua được và chừa khe ±0.5mm trước khi xuất file in |
| Quanh thân trên | Lỗ/pad tản nhiệt cho ESP32-S3-CAM và driver motor | ESP32-S3 + camera + Wi-Fi chạy liên tục trong hộp kín sẽ nóng; chừa khe thông gió kín đáo ở sau lưng, không khoét mặt trước |

Tỉ lệ tổng thể của hình (đầu gần bằng thân dưới) hợp với bố cục:
đầu chứa board chính + camera + màn hình + mic/loa, thân dưới chứa pin LiPo,
mạch sạc, driver + 2 motor N20 và bánh xích. Pin 104050 (10×40×50mm) nằm ngang đáy thân;
board ESP32-S3-CAM nằm sau màn hình — cần kiểm tra chiều dày cụm này (camera module +
đầu cáp FPC) không đội màn hình lồi ra khỏi bezel.

**Màu sắc:** hai tông hồng/trắng như hình là phương án "Trắng — nhẹ nhàng, dễ thương".
In 3D thì tách vỏ thành 2–3 chi tiết màu riêng (đầu trắng, tai/bumper/guồng bánh hồng)
thay vì đổi filament giữa chừng một chi tiết — viền nối sẽ ngay ngắn và thay thế
từng mảnh khi vỡ/doạ trầy riêng được.

### A1. Danh mục phần cứng theo cụm

| Cụm | Linh kiện tối thiểu | Việc phải làm |
|---|---|---|
| Tính toán + kết nối | ESP32-S3 có PSRAM, Flash đủ cho dual-OTA | Chốt mã board, kiểm tra chân cho camera/I2S/SPI/I2C/PWM |
| Camera | OV5640 (hoặc OV2640) | Test chụp JPEG ổn định, lấy nét/ánh sáng đủ cho detect mặt |
| Âm thanh | INMP441 + MAX98357A + loa ≥3W | Test thu/phát đồng thời, chống hú khi TTS đang phát |
| Hiển thị | TFT ST7789/GC9A01 | Đo kích thước thật trước khi xuất file in 3D |
| Di chuyển | TB6612FNG/DRV8833 + 2 motor giảm tốc + khung xích | Giới hạn PWM trong firmware, ramp khởi động tránh sụt áp |
| Cảm biến an toàn | VL53L0X phía trước + bumper switch | Hiệu chuẩn ngưỡng dừng/lùi/quay; mất tín hiệu phải dừng |
| Pin + sạc | LiPo/18650 1S **mới sản xuất** + mạch sạc USB-C có bảo vệ + boost đủ tải + MAX17048 | Ghi rõ mã mạch, đặt dòng sạc ≤0.5C, polyfuse ở nhánh motor |
| RTC | DS3231 (module đã xử lý đúng pin dự phòng) | Alarm chạy khi mất Wi-Fi/mất nguồn ngắn hạn |
| Tương tác cứu hộ | **Nút giữ 5 giây** + công tắc nguồn + LED trạng thái (đừng bỏ sót khi làm vỏ) | Kích hoạt SoftAP đổi Wi-Fi mà không cần tháo vỏ |
| Cơ khí | Vỏ PETG, bumper mềm TPU/EVA, camera/màn hình lõm vào khung | Va chạm nhẹ không vỡ; lỗ nút/USB-C/BOOT phải với tới từ ngoài |

### A2. Checklist phần cứng

- [ ] Đóng băng BOM: mã linh kiện cụ thể, nguồn mua, giá, trạng thái đã mua/chưa mua
- [ ] Nếu dùng VL53L0X ×2: bản có chân `XSHUT` để đổi địa chỉ I2C `0x29`
- [ ] Kiểm tra sơ đồ nguồn: tổng tải lúc 2 motor chạy + loa có vượt khả năng boost 5V không
- [ ] Tụ hóa lớn sát driver motor, tụ gốm 100nF ở 2 đầu motor chống nhiễu chổi than
- [ ] Điện trở kéo xuống cho các chân điều khiển motor để không chạy loạn lúc boot
- [ ] Pin: kiểm tra ngày sản xuất, đo dung lượng xả thực tế, không dùng cell tồn kho nhiều năm
- [ ] Nút cấu hình Wi-Fi + công tắc nguồn + LED lộ ra vỏ, bấm được bằng tay/kẹp giấy
- [ ] USB-C và chân BOOT (hoặc test pad) truy cập được để flash khẩn cấp khi bot ở nhà bạn
- [ ] Đo lại mọi kích thước thật (board, màn, pin, motor, loa) rồi mới in vỏ
- [ ] Dock sạc pogo-pin: **để Phase 2**. MVP sạc USB-C cho chắc; dock cần căn vị trí chính xác từng mm và dễ hỏng tiếp điểm

### A3. Test phần cứng tối thiểu trước khi đóng vỏ

```text
[ ] Cấp USB: boot ổn định 30 phút, không reset ngẫu nhiên
[ ] Camera: stream JPEG lên Hub đều, không vỡ hình
[ ] Mic + loa: thu 10 giây, phát lại rõ, không rú khi loa phát to
[ ] Motor: tiến/lùi/quay đúng hướng, dừng ngay khi bumper nhấn
[ ] ToF: đưa tay lại gần → giảm tốc → dừng → lùi → quay đầu
[ ] Pin: đọc % bằng MAX17048 đúng ±5%, pin yếu thì cắt motor
[ ] Sạc: cắm USB-C → báo đang sạc → đầy thì tự ngắt đúng chuẩn
[ ] RTC: cắt nguồn 1 giờ, bật lại giờ vẫn đúng ⇒ alarm không sai
[ ] Nút 5 giây: mở được SoftAP cấu hình Wi-Fi
```

---

## PHẦN B — PHẦN MỀM: cần làm gì

### B1. Cấu trúc repo đích

```text
firmware/    ESP-IDF: wifi_provision, ws_client, camera, audio,
             display, motion, battery, rtc/alarm, music_player, ota
backend/     FastAPI: deepseek, memory, face, stt/tts, music,
             search, alarm, ota_release, device_admin, commands
web/         Admin/PWA: đăng nhập của DEV, danh sách robot theo UUID,
             enroll mặt, chat debug, bấm cập nhật từng con
data/        enroll images, firmware cache, logs  (.gitignore)
docs/        toàn bộ plan này
.env         DEEPSEEK_API_KEY, JWT/admin secret  (.gitignore, không commit)
```

### B2. Firmware (trong bot) — chia module và tiêu chí xong

| Module | Làm gì | Xong khi |
|---|---|---|
| `wifi_provision` | SoftAP + captive portal khi: lần đầu / giữ nút 5s / kết nối fail 3 lần. Lưu NVS, có backup cấu hình cũ | Nhập sai mật khẩu mới thì tự khôi phục Wi-Fi cũ, không mất liên lạc |
| `ws_client` | Kết nối `wss://hub...` bằng uuid+token, heartbeat 30–60s, nhận lệnh, tự reconnect backoff | Rút Wi-Fi rồi cắm lại thì tự nối lại không cần reboot tay |
| `camera` | Chụp JPEG gửi 0.5–1 fps lên Hub khi cần nhận diện | Hub detect được mặt trong nhà, ảnh không bị vỡ |
| `audio` | Thu PCM mic gửi lên; nhận PCM nhạc/TTS phát ra loa I2S | Nói/nghe luân phiên, không hú, không cắt tiếng |
| `display` | Mắt/miệng theo `emotion`: happy/think/sad/sleep/update/offline | Cả 6 trạng thái đều vẽ được |
| `motion` | Đọc ToF + bumper: đi → giảm PWM → dừng → lùi → quay; khóa motor khi chat/sạc/OTA | Không bao giờ chạy mù khi mất cảm biến |
| `battery`/`rtc` | % pin, trạng thái sạc, ngưỡng cắt motor; alarm/timer hẹn giờ nhạc lưu NVS + DS3231 | Mất Wi-Fi alarm vẫn reo đúng giờ |
| `music_player` | Nhận stream MP3/AAC từ Hub, giải mã ra loa, fade-out theo hẹn giờ | Nghe 20 phút tự tắt dần đúng hẹn |
| `ota` | Hỏi Hub có bản dành cho uuid này không, tải `.bin` qua HTTPS, verify SHA256/chữ ký, ghi slot trống, xác nhận sau boot, rollback nếu fail | Xem mục PHẦN E |
| `device_identity` | Giữ `device_uuid` + `device_token` trong namespace NVS riêng, **không bao giờ xóa khi reset Wi-Fi** | Đổi Wi-Fi bao nhiêu lần uuid vẫn không đổi |

Bot **không chứa**: DeepSeek API key, database người dùng, model face.

### B3. Backend Hub/Cloud — chia module và tiêu chí xong

| Module | Làm gì | Xong khi |
|---|---|---|
| `deepseek` | Gọi Chat Completions, gắn persona + người nói + facts, hỗ trợ tool-calling (Phần G) | Chat text chạy end-to-end |
| `stt/tts` | Faster-Whisper và edge-tts/Piper | Voice chat tiếng Việt đi được 1 lượt |
| `face` | YuNet/InsightFace detect → embedding → so gallery → `active_person_id` | Chào đúng A / mẹ của A / X, không chào nhầm người lạ |
| `memory` | facts theo `person_id`, trích tối đa 3 fact sau mỗi phiên, hỗ trợ "forget me" | Nhắc lại được sở thích của từng người |
| `alarm/music/search` | Tool cho DeepSeek: đặt lịch, phát nhạc, tìm kiếm web | "Đặt báo thức 6h", "mở nhạc 20 phút rồi tắt" chạy thật |
| `devices` | Đăng ký robot, heartbeat, trạng thái online/pin/fw, hàng đợi lệnh theo uuid | Admin thấy đủ 10 con và phân biệt được từng con |
| `ota_release` | Quản lý bản firmware: upload `.bin`, SHA256, ghi chú, gán bản cho từng uuid/nhóm | Chỉ con được chọn mới nhận lệnh update |
| `admin_web` | Đăng nhập của riêng bạn, xem robot, bấm cập nhật 1 con / vài con / tất cả, xem log | Không ai lạ vào được trang quản trị |

### B4. Lưu trữ ở đâu, cái gì

| Tầng | Nơi lưu | Nội dung |
|---|---|---|
| 1. Trong ESP32 (Flash/NVS) | Ưu tiên sống còn | `wifi_ssid/pass`, `backend_url`, cấu hình cũ dự phòng; `device_uuid`, `device_token`; cấu hình bot (volume, ngôn ngữ, giới hạn tốc độ); alarm đã đặt |
| 1b. ESP32 partition | Firmware | `ota_0` đang chạy, `ota_1` dự phòng khi OTA, `otadata` |
| 2. Database Hub (SQLite MVP → Postgres khi lên cloud nhiều con) | Bộ nhớ + thiết bị | `devices`, `people`, `face_embeddings`, `facts`, `sessions/messages`, `alarms`, `commands`, `ota_releases`, `events` |
| 3. File Hub/Cloud | File lớn | `.bin` firmware từng version, ảnh enroll (chỉ khi đồng ý), log thiết bị |
| **Không lưu** | — | Frame camera liên tục, file ghi âm sau khi STT xong, ảnh mặt gốc nếu chưa được đồng ý. Xử lý xong xóa ngay |

Quy tắc an toàn: server lưu **hash của device_token**, không lưu token gốc. Token chỉ tồn tại trong NVS của từng robot và trong bản ghi khi bạn sinh ra nó lúc sản xuất.

### B5. Giao thức bot ↔ Hub phải thống nhất một kiểu

```text
Bot → Hub register   { uuid, token, fw, protocol }
Bot → Hub heartbeat  { uuid, fw, protocol, battery, charging, wifi_rssi,
                       uptime_s, reset_reason, heap_free, crash_count, last_error }
Bot → Hub frame      { type:"frame", jpeg_b64 }
Bot → Hub chat       { type:"chat_audio", pcm } hoặc { type:"chat", text }
Hub → Bot            { type:"speak", text, emotion }      ← một tên duy nhất, không dùng "reply"
Hub → Bot command    { type:"command", command_id,
                       action:"ota", version:"1.2.4", url, sha256, force:false }
Bot → Hub ack/result { command_id, status:"accepted|downloading|success|failed",
                       from_fw, to_fw, error_code, error_detail }
```

> Tên trường thống nhất toàn dự án: `device_uuid` + `device_token`, `fw` (firmware version),
> `protocol` (phiên bản giao thức), `speak` cho mọi câu bot nói ra. Đừng trộn `device_id`/`reply` nữa.

---

## PHẦN C — QUẢN LÝ PHIÊN BẢN (VERSIONING)

### C1. Quy tắc đặt số

```text
vMAJOR.MINOR.PATCH      ví dụ v1.2.4
PATCH  1.2.3 → 1.2.4    sửa bug, KHÔNG đổi giao thức với Hub
MINOR  1.2.x → 1.3.0    thêm tính năng, vẫn tương thích Hub cũ
MAJOR  1.x   → 2.0.0    đổi giao thức: nâng Hub trước, OTA từng con sau
```

Tách hai số độc lập: `firmware_version` (trong `.bin`) và `protocol_version`
(số giao thức bot↔Hub). Hub luôn biết con nào đang ở fw/protocol nào.

Mỗi lần build ra một bản, hồ sơ bản đó gồm đủ 4 thứ này, thiếu là chưa phát hành được:

```text
bot-v1.2.4.bin          file firmware OTA (app bin, ghi vào slot trống)
bot-v1.2.4.sha256       hoặc hash nằm trong bản ghi phát hành
version.json / release  { version, protocol_min, url, sha256, notes, min_battery }
changelog               sửa gì, rủi ro gì, có đổi giao thức không
```

Partition table bắt buộc có 2 slot OTA cùng cỡ (`ota_0`, `ota_1`) từ bản đầu tiên —
thêm sau rất khó vì phải đổi layout Flash trên các con đã tặng.

### C2. Ai quyết định con nào lên bản nào?

**Server, không phải con bot tự đọc một file `latest.json` chung.**

- Cách file chung: mọi con thấy bản mới đều tự lên — không canary được, hỏng là hỏng cả loạt.
- Cách theo UUID (chuẩn của dự án): bạn upload bản mới lên kho phát hành,
  rồi trên web quản trị chọn đúng uuid đích và gán bản đó cho con đó.
  Bot chỉ nhận lệnh khi lệnh ghi đúng uuid của mình.

GitHub Release / Cloudflare R2 / VPS chỉ là **nơi chứa file `.bin`**.
Còn việc "con nào được lên bản nào" do backend quản trị quyết định.

---

## PHẦN D — NẠP FIRMWARE CHO TỪNG CON LẦN ĐẦU (trước khi bàn giao)

Làm giống hệt cho từng con, lập một bảng theo dõi sản xuất (ngoài repo, file riêng của bạn).

### D1. Trước khi chạm vào board

- [ ] Build bản phát hành `vX.Y.Z` (dual-OTA partition, `protocol` đúng)
- [ ] Sinh **một cặp danh tính riêng cho con này**:
  `device_uuid` (UUIDv4) + `device_token` (ngẫu nhiên ≥32 byte)
- [ ] Ghi cặp này vào **bảng sản xuất của bạn** gắn nhãn thân thiện: "Robot của bé Nam = uuid A1B2…"
      (bảng này là tài sản riêng, để ngoài git)
- [ ] Chuẩn bị nhãn dán đáy máy: tên AP `IoT-Bot-XXXX`, mật khẩu AP, uuid rút gọn + QR

### D2. Nạp và ghi danh tính

```text
1. Cắm USB-C/USB của board
2. Flash bootloader + partition + app (hoặc bản merged) bằng esptool/idf.py
3. Ghi device_uuid + device_token vào NVS (đọc bằng tool flash riêng,
   TUYỆT ĐỐI không hardcode token vào source firmware)
4. Ghi/config backend_url cloud mặc định: wss://hub.yourbot.com/ws
   (địa chỉ Internet thật, KHÔNG dùng 192.168.x.x của nhà bạn)
5. Nạp xong rút ra, gắn pin/motor/cảm biến, đóng vỏ
```

### D3. Test trên bàn trước khi dán nhãn đóng gói

```text
[ ] Giữ nút 5s → mở AP → điện thoại (iOS và Android) vào được captive portal
[ ] Nhập Wi-Fi nhà bạn → bot kết nối → register lên Cloud bằng đúng uuid/token
[ ] Trên web quản trị thấy con này online, fw/protocol đúng
[ ] Chào mặt: đứng trước camera → bot chào đúng tên sau enroll thử 1 người
[ ] Chat voice 1 lượt qua DeepSeek
[ ] ToF/bumper: dừng-lùi-quay đúng, không đâm full tốc
[ ] Đặt alarm thử → reo đúng giờ (±1 phút sau khi mất Wi-Fi)
[ ] Thử OTA canary: gán bản test cho CHÍNH con này trên web → nó tự lên → heartbeat báo fw mới
[ ] Thử rollback: cố tình gán bản lỗi (bản dev tự crash) → bot tự về bản cũ và báo fail
```

### D4. Bàn giao cho người nhận

```text
[ ] Dán nhãn/QR đáy máy (AP name + mật khẩu AP + uuid)
[ ] Tờ hướng dẫn 1 trang: cách sạc, giữ nút 5s đổi Wi-Fi, đèn "đang update" là gì
[ ] Nói rõ quyền riêng tư: bạn (dev) có thể update firmware và xem trạng thái máy;
    không stream camera/mic lên trang quản trị; phụ huynh có quyền "ngắt quản trị từ xa"
[ ] Hẹn làm việc đầu tiên tại nhà người nhận (hoặc call video): kết nối Wi-Fi nhà họ,
    enroll mặt A / mẹ của A, đặt alarm thử, mở nhạc thử
```

### D5. Cấu hình ban đầu tại nhà người nhận

```text
1. Cắm sạc, bật nguồn
2. Giữ nút 5 giây → AP IoT-Bot-XXXX mở
3. Điện thoại người nhận: Wi-Fi → chọn IoT-Bot-XXXX → trang cấu hình tự mở (hoặc 192.168.4.1)
4. Chọn Wi-Fi nhà họ → nhập mật khẩu nhà họ → Lưu
5. Bot thử kết nối; sai mật khẩu thì tự khôi phục cấu hình cũ/quay về AP để nhập lại
6. Bot lên Cloud register/heartbeat → bạn thấy trên web quản trị uuid này chuyển online
7. Web quản trị: enroll mặt A / mẹ của A (quét vài góc), kiểm tra chào đúng
8. Đặt alarm + phát nhạc thử 1 lần
```

---

## PHẦN E — CẬP NHẬT FIRMWARE KHI ĐÃ TẶNG RỒI (trọng tâm)

### E0. Điều kiện tiên quyết (đã làm ở Phần D thì mới update-from-xa được)

```text
[ ] Bot có Internet + đã register uuid/token lên Cloud
[ ] Firmware có dual-OTA partition + rollback + tự xác nhận bản mới sau boot
[ ] Trên kho phát hành còn giữ ít nhất bản .bin của version trước (để rollback đích danh)
[ ] Web quản trị đăng nhập được và thấy trạng thái từng con
```

### E1. Tình huống điển hình của bạn: có 10 con, chỉ muốn update 1 con

Bạn build xong `v1.2.4`, chỉ muốn thử trên 1 con trước, 9 con còn lại giữ nguyên.

```text
Bước 1  Bạn build bot-v1.2.4.bin, tính SHA256
Bước 2  Upload .bin lên kho (GitHub Release / R2 / VPS) — tải qua HTTPS được
Bước 3  Tạo bản ghi phát hành trên Hub: version 1.2.4, url, sha256, notes,
        protocol_min, min_battery_percent: 30
        → Lúc này CHƯA con nào tự lên cả, vì chưa ai được gán bản này
Bước 4  Mở web quản trị → tìm robot đích theo nhãn/uuid (ví dụ A1B2...)
        → chọn "Cập nhật firmware" → chọn v1.2.4 → Xác nhận
        → Server tạo 1 lệnh OTA ghi đích danh uuid=A1B2... trong command queue
Bước 5  Bot A1B2 nhận lệnh { action:"ota", version:"1.2.4", url, sha256 }
        (qua WebSocket đang mở, hoặc khi heartbeat/poll kế tiếp nếu vừa mất mạng)
        9 con còn lại KHÔNG nhận lệnh này vì uuid không khớp
Bước 6  Bot kiểm tra điều kiện: pin ≥ 30%, không chat, không chạy motor,
        đang không sạc/OTA dở, fw hiện tại < 1.2.4 (hoặc force=true)
        → Đạt: báo ack "accepted" → tải .bin → verify SHA256
              → ghi vào slot trống → reboot
        → Thiếu điều kiện: báo "deferred: battery_low", server hẹn thử lại khi đủ pin
Bước 7  Bot lên bản mới → tự kiểm tra kết nối Hub + heartbeat trong 60 giây
        ├─ OK   → đánh dấu bản hợp lệ → báo ota_success, fw=1.2.4
        └─ Lỗi  → bootloader tự rollback về bản cũ → báo ota_rollback + mã lỗi
Bước 8  Bạn xem web quản trị theo từng con:
        A1B2... = 1.2.4 thành công · 9 con kia vẫn 1.2.3 (chưa hề đụng vào)
```

Mẹo nhìn tổng: cột trạng thái của từng lệnh là
`queued → sent → accepted → downloading → flashing → verifying → success / rolled_back / failed`.
Mỗi lệnh chỉ nằm trong hàng đợi của đúng một uuid.

### E2. Mở rộng dần ra cả đội (rollout theo đợt)

```text
Đợt 1 canary   1 con (con của bạn hoặc con tình nguyện) — theo dõi 24 giờ
Đợt 2         2–3 con — theo dõi log/heartbeat, vẫn giữ bản cũ của 7 con còn lại
Đợt 3         tất cả 10 con — gán 1.2.4 cho từng uuid còn lại (bấm chọn nhóm cũng được)
Rollback      nếu đợt nào lỗi hàng loạt: dừng gán tiếp, các con lỗi tự rollback;
              cần thiết thì gán lại đúng file .bin của version trước cho con đó
```

### E3. Bot tự cứu khi update lỗi

| Tình huống | Bot xử lý |
|---|---|
| Mới lên bản crash liên tục | Đếm số lần boot fail → tự rollback slot cũ |
| Treo cứng | Watchdog tự reset |
| Mất điện giữa lúc ghi flash | Slot đang chạy không bị đụng, boot lại bản cũ bình thường |
| Lỗi nặng không tự sửa | Safe Mode: khóa motor, mở AP cấu hình để cứu tại chỗ |
| Sai mật khẩu Wi-Fi mới nhập khi cấu hình | Khôi phục cấu hình Wi-Fi cũ, AP vẫn mở để nhập lại |

### E4. Muốn hủy một lệnh update đã gán

- Bot chưa tải: bạn bấm Hủy trên web → server đánh dấu lệnh `cancelled` → bot bỏ lệnh khi nhận được.
- Bot đang tải/cài: không hủy giữa chừng được — chờ nó cài xong hoặc rollback, rồi xử lý tiếp bằng lệnh mới.
- Muốn ép cài lại cùng một version: lệnh kèm `force:true` (bỏ qua kiểm tra "đã là version này").

### E5. Phân loại khi cần "fix lỗi": sửa ở đâu cho rẻ nhất

| Lỗi bạn gặp | Sửa ở đâu | Cần OTA? |
|---|---|---|
| Robot nói ngớ ngẩn, sai giọng/persona | System prompt trên Hub | Không |
| Hết quota DeepSeek, muốn đổi model | `.env`/cấu hình Hub | Không |
| Giảm âm lượng, tắt tự đi lại, giờ yên tĩnh | Đẩy config qua lệnh `set_config` | Không |
| Nhạc tìm không ra, alarm sai logic | Code Hub (music/alarm/search tool) | Không |
| Sai logic tránh vật cản, lỗi Wi-Fi/mic/loa trong bot | Bản PATCH mới → OTA canary 1 con (mục E1) | **Có** |
| Đổi giao thức bot↔Hub | Nâng Hub tương thích 2 chiều trước, OTA dần từng con | **Có** |

---

## PHẦN F — NGƯỜI NHẬN MUỐN ĐỔI WI-FI / ROBOT MẤT MẠNG

| Tình huống | Cách xử lý |
|---|---|
| Robot đang online, chỉ muốn đổi mạng | Bạn đẩy lệnh `set_wifi{ssid,password}` cho đúng uuid trên web quản trị |
| Robot đã mất mạng (đổi mật khẩu router, chuyển nhà) | Người nhận **giữ nút 5 giây tại chỗ** → AP mở → web cấu hình (Phần D5 bước 2–6) |
| Robot không lên mạng khi khởi động 3 lần liên tiếp | Tự mở AP — không cần đợi ai bấm nút |

**Giới hạn không tránh được:** robot tắt nguồn / mất hẳn Internet / hỏng phần cứng
thì không lệnh từ xa nào tới được. Lúc đó chỉ còn cứu tại chỗ bằng nút bấm và USB-C.

---

## PHẦN G — CHO ROBOT "THÔNG MINH" (AI làm ở Hub, bot chỉ thực thi)

### G1. Một câu nói đi qua hệ thống thế nào

```text
User nói → Bot thu PCM → Hub STT thành chữ
  → Hub gọi DeepSeek kèm danh sách tool của Hub:
       set_alarm / cancel_alarm / set_timer
       play_music / stop_music / set_volume
       web_search / get_weather
       move / stop
  → DeepSeek chọn:
       câu thường        → trả lời thẳng (kèm facts của người đang nói)
       cần tin mới nhất   → gọi web_search → đọc kết quả → trả lời gọn, nêu nguồn
       lệnh hành động     → gọi tool tương ứng → Hub lưu + gửi lệnh xuống bot
  → Hub TTS → Bot phát loa + hiện mặt cảm xúc; bot thực thi và ack lại Hub
```

Thêm tính năng mới (đọc truyện trước khi ngủ, nhắc lịch học, bật đèn nhà…)
= thêm một tool ở Hub. **Không phải OTA cả đội robot đã tặng.**

### G2. Báo thức / hẹn giờ

```text
"Đặt báo thức 6h sáng mai" → DeepSeek gọi set_alarm
→ Hub lưu DB alarms(uuid, time, label)  (nguồn sự thật trên cloud)
→ Đẩy xuống bot, bot lưu NVS + DS3231, xác nhận bằng giọng
Đến giờ → bot tự reo + hiện màn hình, kể cả khi mất Wi-Fi
```

### G3. Nhạc

```text
"Mở nhạc nhẹ 20 phút rồi tắt" → Hub tìm bài → transcode MP3/AAC 128kbps
→ stream HTTP xuống bot → bot giải mã ra loa, đếm hẹn giờ local
→ hết giờ fade-out tự động; user nói chen vào thì nhạc tạm pause
```

Chỉ phát nội dung bạn có quyền dùng (nhạc người dùng tự đưa, nhạc không bản quyền,
API nhạc có license) — đừng tự động rip YouTube hàng loạt.

---

## PHẦN H — CHECKLIST TỔNG "ĐỦ ĐIỀU KIỆN TẶNG"

```text
Phần cứng
[ ] BOM giá thật + ship + in vỏ đã chốt, không thiếu nút bấm/công tắc/LED
[ ] Pin mới, mạch sạc mã rõ ràng, dòng sạc đặt đúng 0.5C
[ ] Vỏ có lỗ cho nút 5s, USB-C, BOOT; đo kích thước thật trước khi in

Phần mềm trong bot
[ ] Dual-OTA + rollback + tự xác nhận sau boot đã test bằng bản lỗi cố tình
[ ] Factory reset xóa Wi-Fi nhưng GIỮ uuid/token
[ ] Motor khóa cứng khi chat/sạc/OTA; cảm biến mất tín hiệu thì dừng

Phần mềm trên Cloud
[ ] backend_url là địa chỉ Internet (wss/https), không phải IP LAN nhà bạn
[ ] Admin web có đăng nhập; command queue có lịch sử + trạng thái từng lệnh
[ ] DeepSeek key chỉ trên Hub (.env/secret của server), lịch sử chat trẻ không lộ ra admin

Vận hành
[ ] Mỗi con có uuid/token riêng + nhãn thân thiện trong bảng quản lý của bạn
[ ] Đã diễn tập update 1 con trong 10 con và rollback 1 con bằng bản lỗi
[ ] Đã diễn tập đổi Wi-Fi khi robot offline (giữ nút 5s)
[ ] Tờ hướng dẫn 1 trang cho phụ huynh đã in kèm hộp
```

---

## PHẦN I — VẬN HÀNH HẰNG NGÀY (SOP ngắn khi có sự cố)

```text
1. Mở web quản trị, tìm robot theo nhãn → xem online? fw? pin? lỗi gần nhất?
2. Lỗi trả lời AI / config          → sửa trên Hub, không OTA
3. Lỗi phần mềm trong bot           → build PATCH → upload → canary 1 con (E1) → ổn thì mở rộng (E2)
4. Robot offline hoàn toàn          → hướng dẫn phụ huynh giữ nút 5s đổi Wi-Fi (Phần F)
5. Robot crash lặp lại kể cả rollback → Safe Mode chờ cứu tại chỗ bằng USB;
                                        lấy log qua AP/web cấu hình nếu còn lên được
```

---

*Thứ tự code khuyến nghị vẫn theo [06-roadmap.md](06-roadmap.md):
Wi-Fi + hub (Phase 1) → DeepSeek chat/memory (2) → Face (3) → Voice (4) →
Di chuyển an toàn (5) → Pin/OTA/vỏ (6).
Riêng dual-OTA partition và danh tính uuid/token phải có từ bản firmware đầu tiên,
đừng đợi Phase 6 mới thêm — robot đã giao rồi thì không retrofit được.*
