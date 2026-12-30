# Kết nối API DeepSeek

## Quyết định

**LLM chat chính = DeepSeek API** (bạn đã chọn).

Bot **không** gọi DeepSeek trực tiếp với API key trong firmware (key dễ bị đọc từ flash). Luồng an toàn:

```text
Robot (ESP32) ──Wi‑Fi──► Hub/Backend (PC hoặc Pi)
                              │
                              │ Authorization: Bearer <DEEPSEEK_API_KEY>
                              ▼
                         DeepSeek Chat API
                         (OpenAI-compatible)
```

Key chỉ nằm trong `.env` trên hub (gitignored).

## Endpoint (tham khảo)

DeepSeek dùng API kiểu OpenAI:

- Base URL: `https://api.deepseek.com`
- Chat: `POST /chat/completions`
- Model thường dùng: `deepseek-chat` (và/hoặc model lý luận nếu cần)

Hub gửi:

```json
{
  "model": "deepseek-chat",
  "messages": [
    {"role": "system", "content": "Bạn là robot desktop thân thiện..."},
    {"role": "user", "content": "Xin chào"}
  ]
}
```

## Vai trò hub

1. Nhận text/audio đã STT từ bot (hoặc từ web debug)
2. Ghép: persona + tên người (A / mẹ A / X) + facts memory
3. Gọi DeepSeek
4. Trả lời → TTS → bot phát loa; cập nhật memory nếu có fact mới
5. (Tuỳ chọn) tool/function: “lùi lại”, “dừng”, “đi tới” — DeepSeek trả JSON lệnh → hub gửi motor command

## Hub biết người thế nào? (chào + bắt chuyện)

DeepSeek **không** nhận diện mặt. Hub biết “đang nói với ai” nhờ **`active_person_id`** — do module face set trước khi chat.

### Hai luồng song song trên hub

```text
  CAMERA (liên tục)                    MIC / CHAT (khi nói)
        │                                    │
        ▼                                    ▼
  JPEG từ bot ──► Face match          STT text từ bot
        │                                    │
        ▼                                    │
  so gallery → person_id                     │
  (A / mẹ A / X / unknown)                   │
        │                                    │
        ├─ ghi active_person_id ─────────────┤
        │  (+ thời điểm nhìn thấy)           │
        ▼                                    ▼
  nếu đổi người / mới thấy          build prompt:
  → event GREET                     persona + tên + facts
        │                           của active_person_id
        ▼                                    │
  TTS: "Xin chào A!"                         ▼
  (chưa cần DeepSeek)                  DeepSeek → TTS reply
```

### Bước cụ thể (giả sử đã enroll A)

1. **Enroll trước (1 lần):** web admin chụp mặt gắn nhãn `A` → hub lưu embedding + `people(id=1, name="A")`.
2. **Bot gửi frame** liên tục (hoặc mỗi 0.5–1 s) qua WebSocket: `{ "type": "frame", "jpeg": "..." }`.
3. **Hub face module:** detect → embedding → cosine với gallery.
   - Score ≥ ngưỡng **và** ổn định 2/3 frame → `active_person_id = 1` (A).
   - Score thấp → `active_person_id = null` (unknown).
4. **Chào (greet):** nếu `active_person_id` đổi từ trống/người khác → A, và chưa chào trong N phút:
   - Lấy facts của A từ DB.
   - Có thể **không cần DeepSeek**: template `"Xin chào {name}!"` (+ 1 fact).
   - Hoặc gọi DeepSeek 1 câu ngắn với system: `User hiện tại: A. Facts: ... Hãy chào ngắn.`
   - Hub gửi bot: `{ "type": "speak", "text": "Xin chào A!", "emotion": "happy" }`.
5. **Bắt chuyện:** user nói → STT → hub dùng **cùng** `active_person_id`:
   ```text
   system: Bạn là robot... Đang nói với A.
           Facts: thích màu xanh; ...
   user:   Hôm nay thế nào?
   ```
   → DeepSeek trả lời đã biết là A.
6. **Unknown:** face = unknown → TTS `"Bạn là ai?"` → user nói `"X"` → lưu embedding vừa thấy + name X → lần sau `person_id` = X.

### State hub giữ trong RAM (theo từng bot)

```text
DeviceSession:
  device_id
  active_person_id   # null | 1 (A) | 2 (mẹ A) | ...
  last_seen_at
  greeted_person_id  # tránh chào lại liên tục
  chat_session_id    # lịch sử ngắn
```

**Quy tắc:** mọi tin nhắn chat gắn `person_id = active_person_id` lúc đó. Không có mặt / mất mặt > 8–15 s → `active_person_id = null` (khách / không chắc).

### Message bot ↔ hub (ví dụ)

| Hướng | Ví dụ |
|-------|--------|
| Bot → hub | `{ "type": "frame", "jpeg_b64": "..." }` |
| Hub nội bộ | face → `active_person_id = 1` |
| Hub → bot | `{ "type": "speak", "text": "Xin chào A!" }` |
| Bot → hub | `{ "type": "chat_audio", "pcm": "..." }` hoặc `{ "type": "chat", "text": "..." }` |
| Hub → DeepSeek | messages có tên A + facts |
| Hub → bot | `{ "type": "speak", "text": "Chào A, hôm nay..." }` |

### Tóm tắt 1 câu

**Camera → face match → `active_person_id` → chào theo tên; cùng ID đó nhét vào prompt DeepSeek khi trò chuyện.**

Chi tiết enroll / threshold: [04-face-identity.md](04-face-identity.md)

## Bot cần gì để “connect API”?

Về mặt sản phẩm: **có Wi‑Fi + kết nối được hub** là đủ để dùng DeepSeek.

Firmware chỉ cần:

- Wi‑Fi OK
- WebSocket/HTTP tới `backend_url`
- Gửi `{ "type": "chat", "text": "..." }`
- Nhận `{ "type": "reply", "text": "...", "emotion": "happy" }`

Hub lo DeepSeek.

## Cấu hình hub (ví dụ)

```env
DEEPSEEK_API_KEY=sk-...
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

## Dự phòng

| Tình huống | Xử lý |
|------------|--------|
| Hết quota / DeepSeek down | Trả câu cố định: “Mạng AI bận, thử lại sau” + mặt buồn |
| Mất Wi‑Fi | Bot offline mode: không chat cloud; cảm biến lùi vẫn chạy local |
| Muốn đổi model sau | Chỉ sửa hub — firmware không đổi |

## Checklist

- [ ] Hub gọi thử DeepSeek bằng curl / script
- [ ] Chat text end-to-end: web → hub → DeepSeek → reply
- [ ] Bot Wi‑Fi → hub → cùng đường chat
- [ ] Key không có trong repo / firmware
- [ ] Timeout & retry có giới hạn
