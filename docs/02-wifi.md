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

### Phone side: where does the bot show up? App needed?

- When the bot screen shows setup/AP mode, the phone shows it **in Settings → Wi-Fi** as e.g. `IoT-Bot-A3F2`. User joins that AP; because it has no internet, iOS/Android auto-opens the captive portal.
- **No app, no shortcut required.** Manual fallback: open `http://192.168.4.1` in Safari/Chrome (shortcut optional).
- Fastest path: bot screen/label shows a **QR code** to `http://192.168.4.1` — scan with the camera, portal opens.
- AP password decision (step 00): short WPA2 password printed on label/screen by default, so strangers cannot reconfigure someone else's bot; portal auto-closes after ~10 min.

### Why SoftAP first?

- Works with any phone (no special app required)
- Common on ESP32 (`WiFiManager`, ESP-IDF `wifi_provisioning`, or custom HTML page)
- Easy to demo and debug

### Alternatives

| Method | Pros | Cons |
|--------|------|------|
| SoftAP portal | Simple, universal | User must leave home Wi‑Fi briefly |
| BLE provisioning | Stay on home Wi‑Fi; nicer UX | ESP32-S3 has **BLE only (no classic Bluetooth)**; needs app — iOS Safari has no Web Bluetooth |
| SmartConfig / EspTouch | App one-tap | Flaky on some routers |
| Hardcoded in firmware | Fast for lab | Bad for real product |
| WPS button | Easy | Less secure / not always available |

**Plan:** SoftAP for MVP → optional BLE later (like OmniBot dashboard).

BLE later flow: hold button → bot advertises BLE `IoT-Bot-XXXX` → phone app sends home SSID/password over BLE → bot saves to NVS → BLE off → joins home Wi-Fi → connects Hub. Bonus vs SoftAP: phone never leaves home Wi-Fi during setup.

**No Wi-Fi is not "bot unusable":** offline the bot still runs locally stored alarms (RTC), synced memory facts, preloaded sounds, motion safety and battery status. Only cloud-brain tasks (DeepSeek chat, STT/TTS, face) wait for network.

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
- [ ] Captive portal HTML (SSID list scan + password) + QR to `192.168.4.1` on setup screen
- [ ] (Later) BLE provisioning via `wifi_provisioning` — app required, iOS needs native/PWA install
- [ ] NVS read/write
- [ ] Reconnect + setup-hold button
- [ ] Status LED / screen: connecting / online / setup
- [ ] Connect to backend after IP obtained

## Lab shortcut

While developing on desk: `#define WIFI_SSID` / `#define WIFI_PASS` in `secrets.h` (gitignored). Switch to portal before sharing the bot.
