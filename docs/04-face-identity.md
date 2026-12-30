# 3 — Know A, Mother of A, and strangers

## Goal behavior

| Situation | Bot says / does |
|-----------|-----------------|
| Sees **A** (enrolled) | “Hello A!” |
| Sees **Mother of A** (enrolled, role set) | “Hello Mother of A!” |
| Sees **unknown** face | “Who are you?” |
| User answers **“X”** | Save face + name X |
| Sees **X** next time | “Hello X!” |

Roles (mother, friend, …) are metadata on the person record — recognition is still “this face = this person_id”.

## Pipeline

```text
Camera JPEG/MJPEG
    → Face detect (YuNet / MTCNN / InsightFace detect / ESP-DL)
    → Crop face
    → Embedding vector (SFace / MobileFace / InsightFace)
    → Compare to gallery (cosine similarity)
    → if best_score ≥ threshold → known person_id
      else → UNKNOWN → enroll dialog
```

## Enrollment (“Who are you?” → X)

1. Face stays in view for N stable frames (avoid false enroll).
2. Bot asks name (TTS + screen).
3. User speaks or types name → STT / text → `"X"`.
4. Optional confirm: “Nice to meet you, X. I’ll remember you.”
5. Store:
   - `people(name="X", role=null)`
   - several embeddings from slightly different frames (better match later)
6. Next detection of same face → greet X.

### Pre-enroll family (A and Mother of A)

Admin path (web UI or phone):

1. Capture photos or live frames labeled **A**, **Mother of A**
2. Set `role` / display name (“Mother of A”)
3. Optional link: `mother_of → person_id(A)` for smarter chat later

## Where face AI runs

| Option | Where | Pros | Cons |
|--------|-------|------|------|
| **A. Server (recommended MVP)** | PC / Pi runs InsightFace or OpenCV | Accurate, easy to debug | Needs always-on PC or Pi |
| **B. On-device ESP-DL** | ESP32-S3 | Privacy, offline greet | Harder; limited gallery |
| **C. Hybrid** | Detect on device, recognize on server | Less bandwidth | More engineering |

**Plan MVP:** Option A — ESP32 sends frames; Python does detect + recognize (same pattern as jkzero87/esp32cam greeter and OmniBot).

## Thresholds & robustness

- Tune cosine threshold so strangers are rarely misnamed (prefer “unknown” over wrong name)
- Require **2 of last 3 frames** agree before greeting (reduces flicker)
- Enroll under normal room light; add 3–5 angles
- Re-ask name only if unknown; never overwrite A without confirm

## Data model

```text
people:
  id, display_name, role, linked_person_id, created_at

face_embeddings:
  id, person_id, vector (blob/json), created_at

events (optional):
  person_id, event_type (seen/enrolled/forgotten), at
```

Example rows:

| display_name | role |
|--------------|------|
| A | self / child |
| Mother of A | mother |
| X | (null until set) |

## Privacy

- Prefer storing embeddings, not raw face photos (or keep photos only if user opts in)
- Local DB by default; do not upload faces to public cloud without consent
- “Forget me” deletes embeddings + facts for that person

## Success tests

- [ ] A → “Hello A”
- [ ] Mother of A → “Hello Mother of A”
- [ ] New face → ask name → answer X → DB has X
- [ ] Reboot backend + bot → still greets X
- [ ] Unknown face never greeted as A (false positive check)
