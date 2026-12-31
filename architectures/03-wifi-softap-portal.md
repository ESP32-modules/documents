# 03 — Wi-Fi SoftAP + captive portal trên điện thoại

## Mục tiêu

Điện thoại iOS/Android tự tìm thấy robot khi robot mở AP, vào web cấu hình và đổi sang Wi-Fi nhà mới mà không cần app hay Bluetooth.

## Khi nào robot mở AP?

```text
Boot
 ├─ Chưa có Wi-Fi trong NVS              → SoftAP
 ├─ Giữ nút 5 giây                       → SoftAP
 ├─ Kết nối Wi-Fi cũ fail 3 lần          → SoftAP
 └─ Kết nối thành công                   → STA + Cloud
```

## Bước 1 — Robot phát SoftAP

- [ ] Tên AP duy nhất kiểu `IoT-Bot-XXXX`, mật khẩu WPA2 để trên nhãn.
- [ ] IP mặc định `192.168.4.1`.
- [ ] LED/màn hình báo `setup`: mắt/LED chớp chậm.
- [ ] AP chỉ mở khi cần cấu hình; đóng sau khi cấu hình thành công.

## Điện thoại nhìn thấy robot ở đâu? Có cần app/shortcut không?

**Có — hiện ngay trong danh sách Wi-Fi của điện thoại, không cần app.**

```text
Màn hình robot hiện mặt "setup" + tên AP (vd IoT-Bot-A3F2)
→ Người dùng mở Cài đặt → Wi-Fi → chọn IoT-Bot-A3F2 và nối vào
→ Mạng này không có Internet nên iOS/Android tự bật trang captive portal
→ Nhập Wi-Fi nhà mới + mật khẩu → Lưu và kết nối
→ Robot tắt AP, vào Wi-Fi nhà, tự lên Cloud Hub
```

- **Không cần cài app, không cần shortcut.** Nút "Add to Home Screen" của
  Safari/Chrome chỉ tạo lối tắt tới `http://192.168.4.1` khi đang nối AP —
  để dự phòng lúc trang tự mở bị lỗi, hướng dẫn in sẵn 1 dòng này là đủ.
- **Cách nhanh nhất:** màn hình robot (và nhãn máy) hiện **mã QR** trỏ thẳng
  `http://192.168.4.1` — quét bằng camera là mở trang cấu hình, không phải gõ IP.
- AP để **mở (không mật khẩu)** trong lúc cấu hình hay đặt mật khẩu WPA2 in
  trên nhãn? Chốt ở bước 00: mặc định **mật khẩu AP ngắn in trên nhãn/màn hình**
  để người lạ không chen vào cấu hình robot của nhà người khác; đánh đổi là
  người dùng phải nhập thêm 1 mật khẩu AP. Portal chỉ sống tối đa ~10 phút
  rồi tự tắt nếu không có ai nối.

## Còn Bluetooth thì sao? (khi chưa có Wi-Fi)

ESP32-S3 chỉ có **Bluetooth 5.0 dạng BLE (không có Bluetooth cổ điển)**.
BLE không tự thay Wi-Fi được — nó chỉ là một ống dẫn khác để chuyển mật khẩu
Wi-Fi vào robot:

| Kênh cấu hình | Cần app? | Điện thoại có sẵn? | Ghi chú |
|---|---|---|---|
| SoftAP + captive portal (chọn chính) | Không | Mọi iPhone/Android | Phải rời Wi-Fi nhà trong lúc cấu hình |
| BLE provisioning (Espressif `wifi_provisioning`) | **Có** | Android Chrome có Web Bluetooth; iOS Safari **không** có | iPhone bắt buộc app native/PWA cài đặt riêng — để làm sau, không làm MVP |
| USB serial (phòng lab) | Không | Máy tính | Chỉ dùng dev, không phát cho người dùng cuối |

Luồng BLE nếu làm ở giai đoạn sau: giữ nút → robot bật BLE quảng bá
`IoT-Bot-XXXX` → app điện thoại nối BLE, gửi SSID/mật khẩu nhà → robot lưu
NVS → tắt BLE/AP → vào Wi-Fi nhà → lên Cloud Hub như bình thường. Điểm cộng
duy nhất: điện thoại **không phải rời Wi-Fi nhà** trong lúc cấu hình.

Lưu ý quan trọng: **không có Wi-Fi nhà ≠ không dùng được robot.** Khi chưa
nối được Hub, robot vẫn chạy các việc cục bộ đã lưu trong máy: báo thức bằng
RTC, bộ nhớ/fact đã đồng bộ, âm thanh đã tải sẵn, an toàn chuyển động và
trạng thái pin. Chỉ các việc cần não ngoài (chat DeepSeek, STT/TTS, face)
mới phải chờ có mạng.

## Bước 2 — Điện thoại tìm robot thế nào?

```text
Người dùng vào Cài đặt → Wi-Fi → chọn IoT-Bot-XXXX
→ Robot cấp IP cho điện thoại
→ iOS/Android gửi request kiểm tra Internet (captive.apple.com / generate_204)
→ DNS nội bộ của robot trả mọi domain về 192.168.4.1
→ HTTP request được redirect về http://192.168.4.1/
→ Safari/Chrome tự mở trang cấu hình
```

- [ ] Làm wildcard DNS → `192.168.4.1`.
- [ ] Redirect captive-detect của iOS/Android về trang cấu hình.
- [ ] Nếu trang không tự mở: hướng dẫn mở tay `http://192.168.4.1` bằng Safari/Chrome.
- [ ] Trang dùng HTTP local, không ép HTTPS tự ký gây lỗi cảnh báo.

## Bước 3 — Web cấu hình tối thiểu

```text
Chọn Wi-Fi nhà mới: [danh sách robot quét được]
Mật khẩu:           [..............]
Tên robot:          [tuỳ chọn]
Ngôn ngữ:           [Tiếng Việt | English]
                    [ Lưu và kết nối ]
```

- [ ] Chỉ nhận POST từ AP local; không log mật khẩu.
- [ ] Validate SSID/password rỗng trước khi lưu.
- [ ] Có thể cấu hình `backend_url` mặc định ở bản nhà; người dùng thường không phải sửa.

## Bước 4 — Thử Wi-Fi mới mà không tự khóa mình

```text
Nhận cấu hình mới
→ Lưu cũ vào backup
→ Lưu mới vào pending
→ Chạy AP+STA: giữ AP cho điện thoại, đồng thời thử Wi-Fi mới
   ├─ OK + lên được Cloud → pending thành chính thức, tắt AP, báo thành công
   └─ Fail → khôi phục backup, giữ AP, báo lỗi để nhập lại
```

## Bước 5 — Sau khi online

- [ ] NTP sync trước TLS/WSS.
- [ ] Reconnect backoff; fail liên tục 3 lần quay lại SoftAP.
- [ ] Đổi Wi-Fi từ xa bằng lệnh `set_wifi` chỉ dùng khi robot đang online (bước 04).

## Đầu ra

- Video/test log iPhone + Android vào portal.
- Các case: đúng mật khẩu, sai mật khẩu, Wi-Fi không có trong danh sách, mất mạng giữa chừng.

## Gate qua bước 04

```text
[ ] Màn hình setup hiện tên AP + QR tới 192.168.4.1; không cần app/shortcut
[ ] iOS và Android đều thấy AP IoT-Bot-XXXX trong mục Wi-Fi
[ ] Trang cấu hình tự mở hoặc vào được bằng 192.168.4.1
[ ] Sai mật khẩu mới: robot vẫn ở AP, nhập lại được
[ ] Đúng mật khẩu mới: robot tắt AP và online Cloud
```
