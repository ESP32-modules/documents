# 4 — AI research (what to use and why)

## Principle

ESP32 cannot run a strong chat LLM. Split work:

- **On robot:** capture, play sound, show face, motors, Wi‑Fi
- **On PC/server/cloud:** STT, LLM, TTS, face recognition, memory

This matches real open projects: [PuffCoder/ai-companion](https://github.com/PuffCoder/ai-companion), [OmniBot](https://github.com/nazirlouis/OmniBot), [pet_companion](https://github.com/xkk6663/pet_companion), [esp32cam greeter](https://github.com/jkzero87/esp32cam), [Yuki](https://github.com/baryhuang/yuki-desktop-robot).

## Capability matrix

| Capability | Local (home PC / Pi) | Cloud API | On ESP32 |
|------------|----------------------|-----------|----------|
| Chat LLM | Ollama (Qwen, Llama) | Gemini, OpenAI, DeepSeek | ❌ (too small) |
| STT | Whisper.cpp / Faster-Whisper | Whisper API, Google | Weak / tiny models only |
| TTS | Piper, Edge-TTS | OpenAI TTS, Google | Beep / canned phrases only |
| Face detect | YuNet, InsightFace | Rarely needed | ESP-DL possible |
| Face recognize | SFace, InsightFace, MobileFace | AWS Rekognition etc. | ESP-DL possible, limited |
| Wake word | OpenWakeWord on server | — | esp-sr on S3 |
| Memory | SQLite + embeddings optional | hosted DB | NVS for tiny facts only |

## Recommended paths

### Path L — Local-first (best for learning + privacy)

```text
ESP32 ──Wi‑Fi──► PC (FastAPI)
                   ├─ Face: InsightFace or OpenCV Zoo (YuNet + SFace)
                   ├─ LLM: Ollama
                   ├─ STT: Faster-Whisper
                   ├─ TTS: Piper or edge-tts
                   └─ DB: SQLite
```

- Cost: electricity + your time  
- Needs: decent PC (GPU nice for big LLM, not required for 3B–7B)  
- Good fit for your “know A / mother / stranger” MVP  

### Path C — Cloud brain via DeepSeek (**đã chọn cho project này**)

```text
ESP32 ──Wi‑Fi──► hub (Pi or PC) ──► DeepSeek Chat API
                   Face + memory stay on hub
```

- Chat chất lượng tốt, không cần GPU local  
- Có phí API; key chỉ trên hub — xem [08-deepseek-api.md](08-deepseek-api.md)  
- Face embeddings vẫn local trên hub  

### Path E — Edge-heavy (hard mode)

```text
ESP32-S3: face detect/recognize (ESP-DL) + NVS names
Cloud: DeepSeek only when online for chat
```

- Offline greeting works  
- Much harder firmware; leave for Phase 5+  

**Plan default: Path C (DeepSeek).** Ollama (Path L) chỉ là dự phòng nếu mất mạng / hết quota.

## Model picks (practical)

| Job | Starter (project này) | Dự phòng / upgrade |
|-----|----------------------|---------------------|
| LLM chat | **DeepSeek `deepseek-chat`** | Ollama Qwen/Llama; Gemini |
| STT | Faster-Whisper `base` / `small` | Whisper API |
| TTS | edge-tts hoặc Piper | OpenAI TTS |
| Face | InsightFace hoặc OpenCV YuNet+SFace | MobileFace on Pi |

## Multilingual note

If users speak Vietnamese + English:

- DeepSeek handles Vietnamese well for chat
- Whisper handles Vietnamese STT reasonably
- Store `display_name` as user said it (“Mẹ của A” vs “Mother of A”)

## Persona / “soul”

Keep a short system prompt file (`SOUL.md` style):

- Friendly desktop robot
- Short spoken replies (1–3 sentences)
- Use person’s name when known
- Ask name once when unknown
- Do not invent memories

## What not to do early

- Don’t run LLM on ESP32
- Don’t stream raw video to a public cloud by default
- Don’t build motors + wake word before face+chat+memory work
- Don’t train a custom face CNN from scratch — use embeddings + gallery

## References (study list)

1. ESP32-CAM local greeter + memory — https://github.com/jkzero87/esp32cam  
2. Dual-brain ESP32-S3 + vision co-processor — https://github.com/PuffCoder/ai-companion  
3. Hub + InsightFace + Gemini Live — OmniBot (nazirlouis)  
4. On-device ESP-DL face + cloud LLM — https://github.com/xkk6663/pet_companion  
5. Expressive ESP32-S3 robot + replaceable LLM — https://github.com/baryhuang/yuki-desktop-robot  

## Decision for this project

| Choice | Decision |
|--------|----------|
| Brain location | Hub PC/Pi + cloud DeepSeek |
| Face | Server-side embeddings on hub |
| LLM | **DeepSeek API** (primary) |
| Voice | Phase 4 (text chat first) |
| On-device face | Later optional |
| API key | Hub `.env` only — never on ESP32 |
