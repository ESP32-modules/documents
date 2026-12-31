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
[ ] iOS và Android đều thấy AP IoT-Bot-XXXX
[ ] Trang cấu hình tự mở hoặc vào được bằng 192.168.4.1
[ ] Sai mật khẩu mới: robot vẫn ở AP, nhập lại được
[ ] Đúng mật khẩu mới: robot tắt AP và online Cloud
```
