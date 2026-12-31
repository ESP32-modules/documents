# 08 — Di chuyển + an toàn

## Mục tiêu

Robot chỉ di chuyển khi an toàn, tự dừng/lùi/quay trước vật cản và **không bao giờ chạy mù** khi cảm biến hoặc ngữ cảnh không cho phép.

## State máy tối thiểu

```text
IDLE / CHAT / CHARGING / OTA  → khóa motor
DRIVE_FORWARD
  ├─ xa an toàn       → tốc độ thường (đã cap trong firmware)
  ├─ vùng cảnh báo    → giảm PWM dần
  ├─ quá gần          → STOP → REVERSE ngắn → TURN → DRIVE
  ├─ bumper bị nhấn   → STOP khẩn + lùi ngắn
  └─ cảm biến mất/timeout → STOP (coi như nguy hiểm)
```

## Bước 1 — Phần cứng an toàn

- [ ] VL53L0X phía trước; bumper switch là failsafe cuối.
- [ ] Motor có PWM khởi động mềm, giới hạn tốc độ nhà trong firmware.
- [ ] Vỏ/bumper trước mềm; camera/màn hình lõm sau mép vỏ.
- [ ] Có cầu chì/polyfuse nhánh motor và nguồn logic đủ ổn định.

## Bước 2 — Firmware motion

- [ ] Đọc ToF theo chu kỳ cố định; đo và ghi ngưỡng thật trên robot.
- [ ] Watchdog cho cảm biến: timeout, giá trị bất thường, I2C kẹt → dừng.
- [ ] Khóa cứng motor khi `CHAT`, `CHARGING`, `OTA`, `SAFE_MODE`, boot lỗi module.
- [ ] Lệnh dừng bằng giọng/nút/Admin dừng được mọi trạng thái di chuyển.
- [ ] Nếu có 2 ToF: đổi địa chỉ bằng `XSHUT` khi khởi động; mất một bên thì giảm tốc/dừng tùy cấu hình an toàn.

## Bước 3 — Test đóng hộp an toàn

| Test | Đạt khi |
|---|---|
| Đặt tường/chân ghế trước mặt | Giảm tốc rồi dừng, không đập mạnh |
| Che cảm biến | Dừng, không chạy tiếp |
| Nhấn bumper | Dừng ngay |
| Vừa sạc vừa ra lệnh đi | Motor không quay |
| Vừa chat vừa có lệnh đi | Ưu tiên dừng/không drive |

## Đầu ra

- Ngưỡng `D_warn`, `D_stop`, thời gian reverse/turn được ghi thành cấu hình.
- Log test từng tình huống.

## Gate qua bước 09

```text
[ ] Không full-speed đâm vật cản trong mọi test
[ ] Mất cảm biến = dừng
[ ] Chat/sạc/OTA = motor khóa
```
