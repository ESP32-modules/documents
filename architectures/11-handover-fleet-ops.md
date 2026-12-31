# 11 — Bàn giao, đổi Wi-Fi tại nhà mới và vận hành đội robot

## Mục tiêu

Robot tới nhà người nhận vẫn tự cấu hình Wi-Fi, enroll người dùng và được bạn quản lý từ xa khi có sự cố — không cần bạn mang laptop tới cắm USB mỗi lần.

## Bước 1 — Đóng gói từng con

- [ ] Mỗi robot có `device_uuid` + `device_token` riêng, đã ghi vào bảng sản xuất ngoài repo.
- [ ] Nhãn đáy máy: `IoT-Bot-XXXX`, mật khẩu AP, UUID rút gọn/QR.
- [ ] Tờ hướng dẫn 1 trang: sạc, giữ nút 5 giây đổi Wi-Fi, đèn đang update, mở `http://192.168.4.1` khi trang không tự mở.
- [ ] Nói rõ quyền quản trị từ xa và cách phụ huynh tắt quản trị/chat nếu cần.

## Bước 2 — Cấu hình lần đầu tại nhà mới

```text
Cắm sạc + bật nguồn
→ Giữ nút 5s (hoặc robot tự mở AP khi chưa có Wi-Fi)
→ Điện thoại vào Cài đặt Wi-Fi, chọn IoT-Bot-XXXX
→ iOS/Android mở captive portal; không mở thì vào http://192.168.4.1
→ Chọn Wi-Fi nhà mới → nhập mật khẩu → Lưu
→ Robot thử AP+STA; đúng thì online Cloud, sai thì giữ AP để nhập lại
→ Admin thấy UUID online → enroll A/mẹ của A → test chào/alarm/nhạc
```

## Bước 3 — Đổi Wi-Fi về sau

| Tình huống | Cách làm |
|---|---|
| Robot đang online | Admin đẩy `set_wifi` cho đúng UUID |
| Robot đã mất mạng | Người nhận giữ nút 5s tại chỗ → SoftAP → web cấu hình |
| Robot tự mất kết nối lặp lại | Sau 3 lần fail tự mở AP |

## Bước 4 — SOP sự cố từ xa

1. Mở Admin Web, tìm robot theo nhãn/UUID: online? fw/protocol? pin? lỗi gần nhất?
2. Lỗi trả lời/config → sửa trên Hub hoặc đẩy `set_config`, không OTA.
3. Lỗi firmware trong bot → build PATCH, upload, canary đúng 1 con theo quy trình bước 10.
4. Robot offline hoàn toàn → hướng dẫn phụ huynh giữ nút 5s để đổi Wi-Fi/online lại.
5. Crash lặp lại dù rollback → Safe Mode khóa motor; cứu tại chỗ bằng USB-C/BOOT khi cần.

## Bước 5 — Giới hạn phải nói thật

Robot không có điện, mất Internet kéo dài, hỏng phần cứng hoặc brick nặng trước OTA thì **không lệnh Cloud nào tới được**. Đường cứu hộ cuối luôn là nút cấu hình Wi-Fi + USB-C/BOOT tại chỗ.

## Checklist đủ điều kiện tặng cả đội

```text
Phần cứng
[ ] Nút 5s, USB-C/BOOT dùng được từ ngoài; pin mới và dòng sạc đúng
[ ] Không thiếu công tắc nguồn/LED trạng thái vì đã chốt vỏ

Phần mềm
[ ] Dual-OTA + rollback diễn tập xong trên ít nhất 1 con
[ ] Danh tính UUID/token riêng từng con, server chỉ lưu token_hash
[ ] Cloud dùng domain Internet wss/https, không trỏ IP LAN nhà dev

Vận hành
[ ] Đã diễn tập: update 1/10 con, rollback 1 con, đổi Wi-Fi offline 1 con
[ ] Đã test iPhone + Android vào captive portal
[ ] Phụ huynh có hướng dẫn 1 trang và quyền tắt quản trị nếu muốn
```

## Gate hoàn thành dự án

```text
[ ] 1 robot chạy trọn: Wi-Fi → Cloud → chat → face → motion → pin → OTA/rollback
[ ] Quy trình nhân bản sang con thứ 2..10 chỉ là lặp lại bước sản xuất + bàn giao
[ ] Admin điều khiển được từng UUID mà không ảnh hưởng các con còn lại
```
