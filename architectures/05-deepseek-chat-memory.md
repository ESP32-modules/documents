# 05 — DeepSeek chat + memory theo người

## Mục tiêu

Robot trò chuyện có cá nhân hóa: biết đang nói với ai, nhớ facts của đúng người đó, không bịa memory và không dùng key trong firmware.

## Bước 1 — Chat text end-to-end

```text
Web debug / Bot → Hub { person_id?, text }
Hub ghép: system persona + active_person_id + facts + recent messages
Hub → DeepSeek POST https://api.deepseek.com/chat/completions
Hub → Bot { type:"speak", text, emotion }
```

- [ ] Key chỉ ở Hub `.env`; model mặc định `deepseek-chat`.
- [ ] Timeout/retry có giới hạn; fallback câu cố định khi DeepSeek lỗi/hết quota.
- [ ] Emotion dùng tập nhỏ thống nhất: `happy`, `think`, `sad`, `sleep`, `update`, `offline`.

## Bước 2 — Memory hai tầng

| Tầng | Lưu | Hạn |
|---|---|---|
| Ngắn hạn | 10–20 tin gần nhất trong `sessions` | RAM/DB session |
| Dài hạn | `facts(person_id, text)` | Chỉ fact bền vững |

- [ ] Sau phiên chat: DeepSeek trích tối đa 3 facts; lọc chatter tạm thời.
- [ ] Facts theo `person_id`; `person_id=null` là khách, không gán facts người khác.
- [ ] Hỗ trợ “forget me” / “forget that”: xóa facts và tùy chọn embeddings.

## Bước 3 — Persona

```text
Bạn là robot desktop thân thiện, trả lời ngắn 1–3 câu khi nói.
Dùng tên người đang nói nếu đã biết. Không bịa memory.
Chưa biết tên thì hỏi một lần. Câu cần tin mới nhất thì gọi search (bước 06).
```

## Bước 4 — Test

- [ ] Nói “tôi thích màu xanh” với A → buổi sau chào lại nhắc đúng fact.
- [ ] B nói facts khác → A không nghe được facts của B.
- [ ] “forget me” xóa đúng người.
- [ ] DeepSeek down → bot nói fallback, không treo.

## Đầu ra

- Chat text web → Hub → DeepSeek → reply chạy thật.
- DB có `people`, `facts`, `sessions/messages`.

## Gate qua bước 06

```text
[ ] Key không có trong firmware/repo
[ ] Facts tách bạch theo người
[ ] Lỗi DeepSeek có fallback
```
