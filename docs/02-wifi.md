# 1 — How the bot connects to Wi‑Fi

## Goal

First time: user enters home Wi‑Fi once. After that: robot boots and joins automatically, then connects to the AI backend.

## Recommended flow (SoftAP captive portal)

```text
Power on
   │
   ├─ NVS has SSID/password? ──yes──► Station mode → join home Wi‑Fi
   │                                      │
   │                                      └─► Connect backend WebSocket
   │
   └─ no ──► SoftAP "IoT-Bot-XXXX" + captive portal
                 │
                 User phone joins SoftAP → opens setup page
                 │
                 Enter SSID + password (+ optional backend URL)
                 │
                 Save NVS → reboot → Station mode
```

### Why SoftAP first?

- Works with any phone (no special app required)
- Common on ESP32 (`WiFiManager`, ESP-IDF `wifi_provisioning`, or custom HTML page)
- Easy to demo and debug

### Alternatives

| Method | Pros | Cons |
|--------|------|------|
| SoftAP portal | Simple, universal | User must leave home Wi‑Fi briefly |
| BLE provisioning | Stay on home Wi‑Fi; nicer UX | Needs app or nRF Connect |
| SmartConfig / EspTouch | App one-tap | Flaky on some routers |
| Hardcoded in firmware | Fast for lab | Bad for real product |
| WPS button | Easy | Less secure / not always available |

**Plan hiện tại:** SoftAP (hoặc `secrets.h` lab) — đủ để làm bot + OTA.

**Tương lai (đã ghi nhận, chưa làm):** app Android/iOS dùng **SmartConfig** (+ SoftAP fallback). Xem [10-future-mobile-app.md](10-future-mobile-app.md). Firmware nên tách module provision để sau gắn SmartConfig không đập Wi‑Fi cũ.

## What to store in NVS

- `wifi_ssid`, `wifi_pass`
- `backend_url` (e.g. `ws://192.168.1.20:8080/ws`)
- `device_id` / `device_token` (auth so random devices cannot join)
- Optional: `locale`, `bot_name`

## After Wi‑Fi is up

1. NTP time sync (needed for TLS if using HTTPS/WSS)
2. Open WebSocket (or MQTT) to backend with device token
3. Heartbeat every N seconds; LED / eye animation = online / offline
4. If Wi‑Fi lost: reconnect with backoff; if credentials fail N times → re-enter setup mode (hold button 5s)

## Security baseline

- Do not log passwords
- Use device token for backend
- Prefer `wss://` when backend has TLS
- Factory-reset button clears NVS Wi‑Fi + optionally face enrollments

## Firmware checklist

- [ ] Station + SoftAP modes
- [ ] Captive portal HTML (SSID list scan + password)
- [ ] NVS read/write
- [ ] Reconnect + setup-hold button
- [ ] Status LED / screen: connecting / online / setup
- [ ] Connect to backend after IP obtained

## Lab shortcut

While developing on desk: `#define WIFI_SSID` / `#define WIFI_PASS` in `secrets.h` (gitignored). Switch to portal before sharing the bot.
