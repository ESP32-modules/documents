# Roadmap (theo 7 yêu cầu đã chốt)

## Must-have map

| Yêu cầu | Phase chính |
|---------|-------------|
| 5 Wi‑Fi | 1 |
| 7 DeepSeek API | 2 |
| 4 Trò chuyện | 2 (text) → 4 (voice) |
| Nhận diện A / mẹ / khách | 3 |
| 3 Cảm biến tự lùi + 2 tự hãm | 5 |
| 1 Sạc pin | 6 |
| 6 OTA | 6 (có thể prototype sớm ở Phase 2 nếu partition sẵn) |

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

## Definition of done (v1)

Sạc được · gần tường thì lùi/hãm · chat DeepSeek · Wi‑Fi · OTA được · API key chỉ trên hub · (nên có) chào đúng người.
