# 07 — Nhận diện khuôn mặt: A / mẹ của A / khách lạ X

## Mục tiêu

Robot chào đúng người quen, hỏi tên người lạ một lần rồi nhớ. Nhận diện chạy trên Hub; ESP32 chỉ chụp và gửi ảnh.

## Bước 1 — Pipeline hằng ngày

```text
Bot camera JPEG 0.5–1 fps → Hub
→ Detect (YuNet/InsightFace) → quality check (to, rõ, sáng)
→ Crop + embedding (SFace/MobileFace/InsightFace)
→ Cosine với gallery → ứng viên tốt nhất
→ Vote 2/3 hoặc 3/5 frame → active_person_id (hoặc null)
```

- [ ] Bỏ frame mờ/tối/nghiêng nhiều.
- [ ] Ưu tiên mặt to/gần/giữa khung khi có nhiều mặt.
- [ ] `active_person_id` hết hiệu lực sau 8–15 giây không thấy mặt.
- [ ] Khóa `person_id` tại thời điểm bắt đầu câu thoại; không đổi người giữa câu.

## Bước 2 — Ngưỡng và chống nhầm

- [ ] Bắt đầu hiệu chỉnh: SFace cosine ~0.36; InsightFace ~0.35–0.45 tùy model.
- [ ] Điểm thứ hai quá sát điểm nhất → ambiguous → coi như unknown.
- [ ] Nguyên tắc: **thà unknown còn hơn chào nhầm tên**.
- [ ] Cooldown chào: cùng một người không chào lặp lại liên tục.

## Bước 3 — Enroll

```text
Admin pre-enroll: chụp A, mẹ của A ở 3–5 góc → lưu nhiều embeddings + role/linked_person_id
Người lạ: mặt ổn định 2–3s → robot hỏi “Bạn là ai?” → user trả lời X
→ lưu 5–10 embeddings đạt chất lượng → lần sau chào “Xin chào X!”
```

- [ ] Không tự học thêm embedding khi chỉ “đoán đúng”; chỉ cập nhật khi user/admin xác nhận.
- [ ] Mặc định lưu vector, không lưu ảnh gốc nếu chưa đồng ý.
- [ ] “forget me” xóa embeddings + facts của người đó.

## Bước 4 — Gắn vào chat

```text
active_person_id → greeting theo tên (không cần DeepSeek)
                 → prompt DeepSeek kèm tên + facts của đúng người đó
```

## Bước 5 — Test

- [ ] A → “Xin chào A!”; mẹ của A → “Xin chào mẹ của A!”
- [ ] Người lạ → hỏi tên → trả lời X → reboot Hub/bot vẫn nhớ X
- [ ] Người lạ không bao giờ bị chào thành A trong bộ test
- [ ] Tối/nghiêng/2 người: đa số unknown, không chào sai

## Đầu ra

- Bảng `people`, `face_embeddings`, `events`.
- Ngưỡng/model đã ghi lại kèm kết quả test.

## Gate qua bước 08

```text
[ ] Nhận đúng A/mẹ của A/X ổn định trong phòng sáng
[ ] Không có false-positive chào nhầm trong test
[ ] Xóa người theo yêu cầu hoạt động
```
