# 2 — Chat with user and save memory

## Goal

Talk with the bot like a small companion. It remembers useful facts across days and uses them in later hellos and answers.

## Two layers of memory

| Layer | Lifetime | Example | Storage |
|-------|----------|---------|---------|
| **Short-term** | Current conversation | Last 10–20 messages | RAM / Redis / session table |
| **Long-term** | Forever (until forgotten) | “Name is X”, “likes robots”, “A’s mother” | SQLite / Postgres + `facts` table |

Do **not** store full forever chat logs as “memory.” Extract short durable facts instead (privacy + prompt size).

## Chat pipeline

```text
Mic → [VAD] → audio clip
        → STT (Whisper / cloud / local)
        → Build prompt:
             system persona
           + who is speaking (from face ID)
           + long-term facts for that person
           + recent messages
        → LLM
        → Reply text
             ├─► TTS → speaker
             ├─► emotion tag → screen (happy / think / sad)
             └─► optional: extract facts → save if new
```

Text-only MVP: skip mic/TTS; use web UI or serial terminal first (faster to validate memory).

## Prompt shape (concept)

```text
You are a friendly desktop robot.
Current user: Mother of A (role: mother of A).
Known facts:
- Son is named A
- Prefers soft voice
Recent chat: ...
User: ...
```

Greeting when face recognized, before chat:

```text
Hello Mother of A! Last time you said you like soft voice.
```

## Fact extraction

After a conversation ends (goodbye / silence / person leaves camera):

1. Send transcript (or last N turns) to LLM with instruction:  
   “Extract up to 3 short durable facts. No temporary chatter.”
2. Filter junk (“hello”, “ok”, weather today)
3. Upsert into `facts(person_id, text, …)`
4. Support forget: user says “forget me” / “forget that I like X” → delete matching rows

## Identity-aware chat

Always attach `person_id` from face module (or “unknown” / “guest”):

- Unknown + talking → enroll flow may run in parallel (“Who are you?”)
- After name X saved → later chats use that profile
- Same face, different day → load facts for X

## Backend sketch

```text
POST /chat          { person_id?, text } → { reply, emotion }
WS  /device         audio frames / jpeg / events
DB  people, facts, sessions, messages
```

Stack suggestion for plan Phase 2:

- FastAPI + SQLite
- LLM: **DeepSeek API** (`deepseek-chat`) via hub — see [08-deepseek-api.md](08-deepseek-api.md)
- Fallback later: Ollama if offline
- Simple web page for typed chat until voice works

## Success tests

- [ ] Tell bot “I like blue” while enrolled as A → next session greeting mentions blue
- [ ] Facts are per-person (A’s facts not spoken to stranger)
- [ ] “Forget me” clears that person’s facts (and optionally face)
- [ ] Reply latency acceptable (&lt; ~3–5 s with local LLM or cloud)
