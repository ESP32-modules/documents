# Roadmap (theo 7 yêu cầu đã chốt)

## Focus hiện tại

**Bot + bảo trì + lên version** (OTA, UUID admin).  
App AOS/iOS + SmartConfig = **Phase 7+** — xem [10-future-mobile-app.md](10-future-mobile-app.md).

## Must-have map

| Yêu cầu | Phase chính |
|---------|-------------|
| 5 Wi‑Fi (SoftAP/lab) | 1 |
| 7 DeepSeek API | 2 |
| 4 Trò chuyện | 2 (text) → 4 (voice) |
| Nhận diện A / mẹ / khách | 3 |
| 3 Cảm biến tự lùi + 2 tự hãm | 5 |
| 1 Sạc pin | 6 |
| 6 OTA + UUID quản trị | 6 (prototype OTA sớm nếu được) |
| App + SmartConfig | **7+ (sau)** |

## Phase detail

### Phase 0 — Plan

- [x] Docs yêu cầu + kiến trúc
- [ ] Chốt tiếng (VI / EN / cả hai)
- [ ] Mua BOM MVP

### Phase 1 — Wi‑Fi + hub

- SoftAP hoặc `secrets.h` lab
- FastAPI `/health` + WebSocket echo
- LED/mắt: online / offline

### Phase 2 — DeepSeek chat + memory

- Hub `.env` với `DEEPSEEK_API_KEY`
- Chat text web → DeepSeek → reply
- SQLite facts theo `person_id`
- Bot gửi/nhận chat qua Wi‑Fi

### Phase 3 — Camera + identity

- Stream frame; enroll A, mẹ A
- Khách → “Bạn là ai?” → X
- Greeting event xuống bot

### Phase 4 — Voice

- Mic → STT → cùng pipeline DeepSeek
- TTS → loa
- Không cho motor chạy khi đang nghe/nói

### Phase 5 — Di chuyển an toàn

- Motor + PWM cap
- VL53L0X/HC-SR04: stop → reverse → turn
- Bumper soft + emergency stop
- State: không drive khi chat / sạc / OTA

### Phase 6 — Pin + OTA + vỏ

- USB‑C sạc, ADC pin, cắt motor khi yếu
- Dual OTA + `/firmware/latest` + SHA256 + rollback
- Vỏ concept: camera/màn hình lõm, bumper mềm

## BOM gợi ý

**MVP điện:** ESP32-S3, camera, mic, amp+loa, TFT, USB  
**An toàn đi:** TB6612/DRV8833, tank kit, VL53L0X hoặc HC-SR04, bumper switch  
**Pin:** 18650/LiPo + module sạc USB‑C có bảo vệ, chia áp  

## Repo khi code

```text
firmware/   ESP-IDF — wifi, ota, sensors, motors, audio, display
backend/    FastAPI — deepseek, memory, face, ota host
web/        enroll + chat debug
docs/       plans
```

### Phase 7+ — Mobile app (sau khi bot ổn)

- App Android / iOS: gắn uuid, xem online/pin
- SmartConfig + SoftAP fallback
- (Tuỳ) enroll / chat phụ huynh trên app

## Definition of done (v1 — chưa cần app)

Sạc được · gần tường thì lùi/hãm · chat DeepSeek · Wi‑Fi SoftAP · OTA + quản trị theo uuid · API key chỉ trên cloud/hub · (nên có) chào đúng người.
