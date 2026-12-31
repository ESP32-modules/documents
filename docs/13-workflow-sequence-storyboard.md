# 13 — Workflow Sequence & Storyboard

> Tài liệu hình ảnh cho thành viên: nhìn theo **mũi tên, actor và từng khung cảnh** là hiểu hệ thống chạy thế nào, lỗi xảy ra ở đâu và ai xử lý. Mermaid sẽ tự render trên GitHub khi mở file Markdown.

## Cách đọc tài liệu này

- **Actor ở trên cùng**: người dùng, điện thoại, robot ESP32, Cloud Hub, DeepSeek, Admin Web, kho firmware.
- **Mũi tên liền**: hành động bình thường.
- **Ghi chú `Note over`**: điều kiện, dữ liệu hoặc điểm rẽ nhánh.
- **Storyboard**: cùng một luồng được chia thành cảnh 1, 2, 3... để vẽ slide/video/demo sau này. Mỗi cảnh có hình mô tả, hành động, dữ liệu đi qua và điểm dừng/kiểm tra.

---

## S1 — Lần đầu đến nhà mới: SoftAP → đổi Wi-Fi → lên Cloud

```mermaid
sequenceDiagram
    autonumber
    participant U as Người dùng
    participant P as Điện thoại iOS/Android
    participant B as Robot ESP32-S3
    participant H as Cloud Hub

    rect rgba(37,99,235,0.08)
    Note over B: Chưa có Wi-Fi hợp lệ<br/>hoặc giữ nút cấu hình 5 giây
    B-->>U: LED/màn hình báo SETUP
    B->>B: Mở SoftAP IoT-Bot-XXXX<br/>IP 192.168.4.1
    end

    U->>P: Mở Cài đặt Wi-Fi và chọn IoT-Bot-XXXX
    P->>B: Kết nối AP, nhận IP nội bộ
    B-->>P: DNS wildcard → 192.168.4.1
    P->>B: GET request kiểm tra Internet
    B-->>P: Redirect captive portal
    P-->>U: Tự mở trang cấu hình robot

    U->>P: Chọn Wi-Fi nhà mới + nhập mật khẩu bấm Lưu
    P->>B: POST cấu hình mới
    B->>B: Backup Wi-Fi cũ, lưu cấu hình mới dạng pending
    B->>B: AP+STA thử kết nối Wi-Fi mới

    alt Kết nối Wi-Fi mới thành công
        B->>B: Lưu cấu hình chính thức
        B->>H: NTP + WSS register bằng UUID/token
        H-->>B: Heartbeat OK / cấu hình hiện tại
        B-->>P: Báo đã kết nối
        B->>B: Tắt SoftAP, vào chế độ thường
    else Sai mật khẩu hoặc không lên được Cloud
        B->>B: Khôi phục Wi-Fi cũ nếu có
        B-->>P: Báo lỗi, giữ SoftAP mở
        U->>P: Nhập lại Wi-Fi đúng
    end
```

**Điểm không được làm sai:** chỉ lưu Wi-Fi chính thức sau khi robot nối được Wi-Fi mới *và* register được Cloud. Sai mật khẩu không được làm mất AP cứu hộ.

---

## S2 — Nhận diện người quen/người lạ và chào

```mermaid
sequenceDiagram
    autonumber
    participant U as Người dùng trước camera
    participant B as Robot ESP32-S3
    participant H as Cloud Hub Face
    participant A as Admin/Enroll

    loop Mỗi 0.5-1 giây khi cần nhận diện
        B->>H: Gửi JPEG frame qua WSS
        H->>H: Detect mặt + quality check
        alt Không thấy mặt đủ chất lượng
            H-->>B: Bỏ frame
        else Có mặt
            H->>H: Crop + embedding + cosine với gallery
            H->>H: Vote 2/3 hoặc 3/5 frame
        end
    end

    alt Khớp A hoặc mẹ của A
        H->>H: active_person_id = person đã khớp
        H-->>B: speak: Xin chào + tên
        B-->>U: Phát loa + hiện mặt happy
    else Không khớp: người lạ
        H-->>B: speak: Bạn là ai?
        U-->>B: Trả lời tên X
        B->>H: Gửi audio/text tên X
        H->>H: Lưu 5-10 embeddings + people(X)
        H-->>B: speak: Chào X, mình nhớ rồi
    end

    Note over H,B: Mất mặt 8-15 giây thì xóa active_person_id.<br/>Không đổi người giữa một câu thoại.
    A->>H: Pre-enroll A và mẹ của A ở nhiều góc độ
```

---

## S3 — Trò chuyện thoại + câu khó phải search

```mermaid
sequenceDiagram
    autonumber
    participant U as Người dùng
    participant B as Robot ESP32-S3
    participant H as Cloud Hub
    participant S as STT/TTS/Search
    participant D as DeepSeek

    U->>B: Nói câu hỏi/lệnh
    B->>B: VAD phát hiện hết câu, khóa motor
    B->>H: Gửi PCM audio + person_id hiện tại
    H->>S: Chuyển giọng nói thành chữ
    S-->>H: Text của người dùng
    H->>H: Ghép persona + facts + lịch sử ngắn
    H->>D: Chat completions + danh sách tool

    alt Câu hỏi thường
        D-->>H: Câu trả lời + emotion
    else Cần tin mới nhất
        D-->>H: Gọi web_search(query)
        H->>S: Tìm kiếm Internet
        S-->>H: Kết quả + nguồn
        H->>D: Gửi kết quả để tổng hợp
        D-->>H: Câu trả lời có nguồn
    else Lệnh hành động
        D-->>H: Gọi tool alarm/music/move/volume
        H->>H: Lưu trạng thái/lịch vào DB
        H-->>B: Command tương ứng cho robot
        B-->>H: ACK đã thực thi
        D-->>H: Câu xác nhận cho người dùng
    end

    H->>S: TTS câu trả lời
    S-->>H: Audio trả lời
    H-->>B: speak/TTS + emotion
    B-->>U: Phát loa + hiện biểu cảm
    H->>H: Cuối phiên trích tối đa 3 facts bền vững
```

---

## S4 — Di chuyển an toàn và tự lùi

```mermaid
sequenceDiagram
    autonumber
    participant U as Người dùng / Admin
    participant B as Robot ESP32-S3
    participant T as VL53L0X + Bumper
    participant H as Cloud Hub

    U->>B: Lệnh đi (giọng/nút/Admin)
    B->>B: Kiểm tra ngữ cảnh chat/sạc/OTA/safe mode
    alt Bị khóa motor
        B-->>U: Báo không đi được lúc này
    else Được phép đi
        B->>T: Đọc khoảng cách liên tục
        T-->>B: Khoảng cách/tof timeout

        alt Xa an toàn
            B->>B: DRIVE_FORWARD với tốc độ đã giới hạn
        else Vào vùng cảnh báo
            B->>B: Giảm PWM dần
        else Quá gần
            B->>B: STOP → REVERSE ngắn → TURN
        else Bumper bị nhấn
            B->>B: DỪNG KHẨN + lùi ngắn
        else Cảm biến mất/timeout
            B->>B: STOP và báo lỗi cảm biến
        end
    end

    B-->>H: Heartbeat/log trạng thái khi online
    U->>B: Lệnh dừng ở bất kỳ lúc nào
    B->>B: Dừng motor ngay
```

---

## S5 — Mất điện/mất Wi-Fi rồi có điện trở lại

```mermaid
sequenceDiagram
    autonumber
    participant W as Router/Wi-Fi nhà
    participant B as Robot ESP32-S3
    participant H as Cloud Hub
    participant U as Người dùng

    W--xB: Mất điện/router tắt
    B->>B: Phát hiện STA mất
    B->>B: Offline mode: biểu cảm idle/offline
    B->>B: Vẫn né vật cản bằng ToF/bumper
    B->>B: Chạy alarm đã lưu trong NVS/RTC
    B->>B: Phát nhạc đã tải sẵn nếu có
    Note over B: Không gọi DeepSeek/face Cloud/STT mới/OTA khi offline

    opt Người dùng cần đổi Wi-Fi tại chỗ
        U->>B: Giữ nút cấu hình 5 giây
        B->>B: Mở SoftAP IoT-Bot-XXXX
        U->>B: Vào 192.168.4.1 sửa Wi-Fi
    end

    W-->>B: Có điện/router phát lại
    B->>B: Tự nối Wi-Fi đã lưu, đồng bộ NTP
    B->>H: Kết nối WSS + heartbeat
    H-->>B: Cấu hình/lệnh tồn đọng nếu có
    B->>B: Đồng bộ alarm/config, hết offline
    Note over B,H: Chỉ OTA nếu server đã gán bản cho đúng UUID này
```

---

## S6 — OTA đúng 1 UUID trong 10 robot + rollback

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Developer
    participant G as GitHub Actions/Release
    participant Adm as Admin Web
    participant H as Cloud Hub
    participant B as Robot đích theo UUID
    participant O as 9 robot còn lại

    Dev->>G: Push code / tạo tag v1.2.4
    G->>G: Build bot-v1.2.4.bin
    G->>G: Tính SHA256 + tạo version.json
    Dev->>Adm: Chọn release v1.2.4
    Adm->>H: Tạo lệnh OTA cho đúng device_uuid đích
    H->>H: Lưu command queued theo UUID

    H->>B: command ota {version,url,sha256,command_id}
    Note over O: Không nhận lệnh vì UUID không khớp
    B->>B: Kiểm tra pin, không chat, không chạy motor
    alt Chưa đủ điều kiện
        B-->>H: deferred: battery_low hoặc busy
        H->>H: Hẹn gửi lại khi đủ điều kiện
    else Đủ điều kiện
        B-->>H: accepted
        B->>G: Tải .bin HTTPS từ URL release
        G-->>B: File firmware
        B->>B: Verify SHA256, ghi slot OTA trống
        B->>B: Reboot vào firmware mới
        B->>B: Tự kiểm tra Wi-Fi/Cloud/camera/motor
        alt Kiểm tra đạt
            B->>B: Đánh dấu bản mới hợp lệ
            B-->>H: ota_success + fw mới
        else Crash/boot fail lặp lại
            B->>B: Bootloader rollback slot cũ
            B-->>H: ota_rollback + error_code
        end
    end

    Adm-->>Dev: Xem trạng thái queued→success/rolled_back theo UUID
```

---

## S7 — Server/VPS bị thu hồi → dựng server mới, robot tự tìm lại

```mermaid
sequenceDiagram
    autonumber
    participant B as Robot
    participant DNS as DNS hub.yourdomain.com
    participant Old as VPS cũ
    participant New as VPS mới
    participant Adm as Admin/Dev

    B->>Old: WSS heartbeat/command
    Old--xB: VPS bị thu hồi hoặc không phản hồi
    B->>B: Offline/cache cấu hình, thử reconnect có backoff
    B-->>B: Vẫn dùng domain cũ, không dùng IP cứng

    Adm->>New: Dựng backend từ Git/Docker
    Adm->>New: Restore DB/config backup ngoài VPS cũ
    Adm->>DNS: Đổi A/AAAA sang IP VPS mới
    DNS-->>B: hub.yourdomain.com trỏ IP mới
    B->>New: WSS register lại bằng UUID/token cũ
    New-->>B: Heartbeat/config/lệnh tồn nếu còn hiệu lực
    B->>B: Online lại, không cần OTA nếu domain giữ nguyên

    opt Domain cũ mất hoàn toàn
        Note over B,Adm: Cần kênh OTA manifest độc lập<br/>hoặc cấu hình lại bằng SoftAP tại nhà người dùng
    end
```

> **Server mới này đặt ở đâu cho rẻ?** Xem [15-free-server-cloudhub.md](15-free-server-cloudhub.md): Render Free để demo ngay, Railway Free trong hạn credit, Oracle Always Free + Cloudflare Tunnel để chạy $0 bền vững — kèm giới hạn thật của từng gói (ngủ sau 15 phút, mất dữ liệu in-memory khi restart, “Out of host capacity”). Hub đã đọc được `PORT` và có CORS cho web remote nên deploy lên các nền tảng trên gần như không phải sửa code.

---

## Storyboard — từng cảnh để vẽ slide/demo

| Cảnh | Hình/đạo cụ | Hành động | Dữ liệu/bằng chứng cần chụp | Điểm kiểm tra |
|---:|---|---|---|---|
| 1 | Robot trong hộp, nhãn đáy máy | Mở hộp, cắm sạc, bật nguồn | Ảnh nhãn AP/UUID, LED setup | Robot có nút 5 giây và nguồn rõ ràng |
| 2 | Điện thoại cạnh robot | Mở Wi-Fi, chọn `IoT-Bot-XXXX` | Ảnh danh sách Wi-Fi có SSID robot | Robot ở vùng phủ 2.4GHz, AP nhìn thấy được |
| 3 | Trang cấu hình trên Safari/Chrome | Chọn Wi-Fi nhà mới, nhập mật khẩu | Ảnh captive portal tự mở hoặc `192.168.4.1` | Sai mật khẩu vẫn ở lại AP để nhập lại |
| 4 | Robot trước mặt người nhà | Camera quét mặt, Hub vote nhiều frame | Log `active_person_id` đã ẩn token | Chào đúng A/mẹ của A, người lạ thì hỏi tên |
| 5 | Người dùng nói chuyện | STT → DeepSeek → TTS | Transcript + emotion + câu trả lời | Không có API key trong robot |
| 6 | Câu hỏi cần tin mới | DeepSeek gọi search | Kết quả search + nguồn dẫn | Robot nói rõ nguồn, không bịa |
| 7 | Robot ở hành lang | Tiến gần tường/chân ghế | Video dừng → lùi → quay | Không đâm full-speed; mất cảm biến thì dừng |
| 8 | Đồng hồ/báo thức | Đặt alarm, tắt Wi-Fi | Alarm reo offline bằng RTC/NVS | Không phụ thuộc Cloud lúc reo |
| 9 | Admin Web trên laptop | Chọn 1 UUID, bấm update vX.Y.Z | Command queue và trạng thái theo UUID | 9 robot còn lại giữ nguyên version |
| 10 | Robot đang update | Màn hình Updating, tải .bin, verify SHA256 | `% tải`, pin ≥ ngưỡng, slot ghi | Pin/đang chat thì hoãn, không flash dở |
| 11 | Robot khởi động lại | Tự kiểm tra, báo success hoặc rollback | Heartbeat fw mới hoặc `ota_rollback` | Boot fail phải về bản cũ |
| 12 | Router tắt | Robot hiện offline, vẫn né vật/sạc/alarm | Ảnh trạng thái offline và log mất STA | Không treo, không chạy mù |
| 13 | Router có điện lại | Robot tự nối lại Cloud | Heartbeat online trở lại | Không cần người dùng cấu hình lại |
| 14 | VPS cũ chết, VPS mới lên | Đổi DNS, robot reconnect domain cũ | DNS record + heartbeat sau cutover | Không cần OTA nếu giữ domain/backup |

## Checklist dùng storyboard khi quay demo/test

- [ ] Mỗi cảnh quay có timestamp và UUID (đã che token/secret).
- [ ] Cảnh 3 quay cả iPhone và Android, gồm trường hợp sai mật khẩu.
- [ ] Cảnh 9–11 quay cùng một UUID từ lúc bấm Admin đến khi heartbeat báo `ota_success` hoặc `ota_rollback`.
- [ ] Cảnh 7 quay khi che cảm biến để chứng minh robot dừng thay vì chạy mù.
- [ ] Không quay màn hình chứa DeepSeek key, `device_token`, dữ liệu người dùng hoặc nội dung chat riêng tư khi chưa được phép.

## Liên kết

- Kiến trúc từng bước: [../architectures/README.md](../architectures/README.md)
- Cấu trúc repo: [12-project-structure.md](12-project-structure.md)
- Guide tổng: [11-complete-guide.md](11-complete-guide.md)
- Server miễn phí cho Cloud Hub: [15-free-server-cloudhub.md](15-free-server-cloudhub.md)
- Dashboard: [../dashboard/index.html](../dashboard/index.html)
