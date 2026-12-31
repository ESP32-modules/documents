# 15 — Server miễn phí cho Cloud Hub

> Mục tiêu: chạy `cloud-hub` (FastAPI + Uvicorn, repo `ESP32-modules/cloud-hub`) với chi phí $0 để demo/test, robot gọi qua HTTPS/WSS công khai. Tài liệu này nối tiếp luồng **S7** trong [13-workflow-sequence-storyboard.md](13-workflow-sequence-storyboard.md): khi VPS cũ chết, dựng lại Hub trên server mới và robot tự tìm lại qua domain — server miễn phí là “VPS mới” rẻ nhất cho giai đoạn demo.

## Cloud Hub cần gì từ server?

| Yêu cầu | Lý do |
|---|---|
| Chạy liên tục (hoặc đánh thức nhanh) | Robot gửi heartbeat + nhận lệnh; treo là robot offline |
| HTTPS công khai + WebSocket | Firmware dùng WSS; web remote trên GitHub Pages chỉ gọi được `https://` |
| Đọc biến môi trường `PORT` | Render/Railway/Fly cấp cổng động — Hub **đã hỗ trợ**: `PORT` thắng `HUB_PORT` (xem `app/core/config.py`, test `tests/test_deploy_free.py`) |
| CORS cho `https://esp32-modules.github.io` | Web remote khác origin với Hub — Hub **đã có** `CORSMiddleware` (origin mặc định + ghi đè bằng `CORS_ALLOW_ORIGINS`) |
| Không cần ổ đĩa bền ở bản MVP | Devices/memory/schedules hiện in-memory — **restart là mất dữ liệu**, xem mục “Giới hạn dữ liệu” bên dưới |
| Health check `/health` | Dùng cho Render/Railway healthcheck và external ping giữ ấm |

## So sánh server miễn phí (kiểm chứng tháng 12/2026)

| Lựa chọn | Miễn phí thật? | Luôn bật? | WebSocket | Hợp với cloud-hub hiện tại | Lưu ý bắt buộc đọc |
|---|---|---|---|---|---|
| **Render Free** ⭐ khởi điểm nên dùng | 750 instance-hours/workspace/tháng | Không — ngủ sau 15 phút không có traffic, dậy ~1 phút | Có, không giới hạn thời lượng | Rất hợp: deploy từ GitHub, Dockerfile/`render.yaml` đã có sẵn, TLS tự cấp | File local mất mỗi lần ngủ/redeploy; free Postgres hết hạn sau 30 ngày; hết 750 giờ thì treo tới đầu tháng sau. Cần link/ping giữ ấm nếu muốn Hub “sống” khi demo |
| **Railway Free** | $5 usage credit/tháng | Gần như bật: chỉ ngủ khi không có outbound traffic 5–10 phút; heartbeat của robot giữ nó thức | Có, mở vô hạn | Hợp: `railway.toml` đã có sẵn; service nhỏ (~$3.5/tháng ước tính) lọt trong $5 credit | Hết $5 là dừng tới chu kỳ sau; đây là credit dùng thử, không phải “miễn phí vĩnh viễn” |
| **Oracle Cloud Always Free (VPS thật)** ⭐ đích đến $0 bền nhất | 2 × `VM.Standard.E2.1.Micro` (AMD) + Ampere A1 **2 OCPU · 12 GB tổng** (đã giảm từ 4/24 GB từ 07/2026) | Có — máy ảo thật, bật 24/7 | Có (tự cài reverse proxy) | Hợp nhất về lâu dài: chạy Docker + Caddy/nginx + Cloudflare Tunnel tuỳ chọn, đúng như luồng S7 | Phải tự quản trị VPS; A1 thường báo **“Out of host capacity”** ở home region (region chọn lúc đăng ký, không đổi được); cần thẻ để xác minh tài khoản |
| **Máy nhà + Cloudflare Tunnel (Quick/Named)** | Miễn phí trên mọi gói Cloudflare | Chỉ khi máy nhà bật | Có — Quick Tunnel hỗ trợ WebSocket | Hợp để test trong ngày: `cloudflared tunnel --url http://localhost:8000` ra URL `*.trycloudflare.com` trong vài giây | Quick Tunnel đổi hostname mỗi lần chạy, giới hạn 200 request đang xử lý, không phù hợp production; muốn hostname cố định cần Named Tunnel + domain trên Cloudflare |
| Fly.io / Koyeb (không khuyến nghị gói free) | Fly: $1 credit 7 ngày hoặc $5/tháng khi thêm thẻ, máy 256 MB ~$2.19/tháng. Koyeb: tài khoản mới phải đăng ký Pro $29/tháng trước | Fly bật liên tục nếu đủ credit | Có | Chạy được nhưng không còn “free thật” cho người mới | Chỉ cân nhắc khi đã có ngân sách nhỏ (~$2–7/tháng) và cần Hub không bao giờ ngủ |

**Kết luận chọn nhanh:**

1. **Demo tuần này** → Render Free (hoặc Quick Tunnel nếu chỉ test tại bàn). Rẻ nhất về thời gian: nối repo `cloud-hub` là chạy.
2. **Robot để ở nhà người dùng dùng thật, vẫn $0** → Oracle Always Free + domain riêng (hoặc Named Tunnel). Chấp nhận công cài đặt + săn capacity A1.
3. **Muốn luôn bật mà không tự quản VPS** → Railway Free trong hạn credit, hoặc trả ~$7/tháng cho Render paid/Fly khi đã qua giai đoạn demo. Đừng tối ưu tiền ở giai đoạn này bằng một Hub hay ngủ.

## Cách deploy trên Render Free (10 phút)

Repo `cloud-hub` đã có sẵn `render.yaml` (Blueprint) và Dockerfile đọc `${PORT:-8000}`.

1. Vào [render.com](https://render.com) → đăng nhập GitHub → **New + → Blueprint** → chọn repo `ESP32-modules/cloud-hub`. Render đọc `render.yaml`, tạo service `iot-bot-cloud-hub`, plan `free`, runtime Docker, health check `/health`.
2. Điền env: `DEEPSEEK_API_KEY` (chỉ dán trên dashboard Render, không commit), giữ nguyên `CORS_ALLOW_ORIGINS=https://esp32-modules.github.io,http://127.0.0.1:8000,http://localhost:8000`.
3. Bấm **Create**. Xong, Hub có URL dạng `https://iot-bot-cloud-hub.onrender.com`. Kiểm tra: mở `<url>/health` thấy `{"status":"ok",...}` — lần đầu có thể chờ ~1 phút vì service đang đánh thức.
4. Mở web remote [esp32-modules.github.io/iot-bot-web](https://esp32-modules.github.io/iot-bot-web/) → mục **Cài đặt kết nối Hub** → dán URL trên → **Lưu & kết nối lại**. Badge chuyển 🟢 LIVE là nối thành công.
5. Firmware/robot: cấu hình Hub base URL bằng domain trên (không dùng IP cứng) — xem S7. Khi đổi sang VPS/domain khác, chỉ cần đổi DNS/trỏ lại URL, robot không cần OTA.

Deploy tay không dùng Blueprint: New Web Service → chọn repo → runtime **Docker** → root directory để trống → env như trên. Hub tự lắng nghe `$PORT` nên không cần khai báo cổng.

## Cách deploy trên Railway Free

1. [railway.com](https://railway.com) → New Project → Deploy from GitHub repo → chọn `cloud-hub` (Railway tự đọc `railway.toml` + Dockerfile).
2. Thêm biến `DEEPSEEK_API_KEY`, `CORS_ALLOW_ORIGINS` như trên. Railway cấp domain `*.up.railway.app` (Settings → Networking → Generate Domain) hoặc nối domain riêng.
3. Kiểm tra `<domain>/health`, rồi dán vào web remote như bước 4 ở mục Render.
4. Theo dõi usage trong dashboard: service nhỏ + heartbeat đều đặn thường nằm trong $5 credit/tháng; nếu thấy báo sắp hết credit, cân nhắc chuyển sang Render Free/Oracle trước khi bị dừng giữa demo.

## Oracle Always Free + Cloudflare (đích $0 bền — đúng luồng S7)

1. Đăng ký Oracle Cloud, **chọn home region ít đông** (quyết định này không sửa được sau đăng ký). Tạo instance `VM.Standard.A1.Flex` **2 OCPU · 12 GB** (tổng toàn tenancy) hoặc 2 máy AMD `E2.1.Micro`; nếu báo “Out of host capacity” thì thử lại sau / đổi fault domain để trống — đừng tăng lên 4 OCPU/24 GB vì số liệu cũ đã lỗi thời và có thể bị tính phí vượt hạn mức free.
2. Trên VPS: cài Docker, clone `cloud-hub`, chạy `docker run -d --restart unless-stopped -p 127.0.0.1:8000:8000 -e PORT=8000 -e DEEPSEEK_API_KEY=... -e CORS_ALLOW_ORIGINS=... <image>` (hoặc `docker compose` tự viết).
3. Đưa ra Internet bằng **Cloudflare Tunnel (Named)** trỏ `hub.yourdomain.com → http://localhost:8000`: có HTTPS tự động, không cần mở cổng router, WebSocket chạy qua tunnel. Bật “WebSockets = On” ở Network settings của zone.
4. Đánh thức/kiểm tra: `curl https://hub.yourdomain.com/health`.
5. Đây là bản thực thi của S7: VPS chết → tạo VPS mới ở nhà cung cấp bất kỳ → dựng lại từ Git/Docker → đổi DNS của `hub.yourdomain.com` → robot reconnect bằng UUID/token cũ, không cần OTA.

## Giữ Hub miễn phí luôn thức (chấp nhận đánh đổi)

- Render Free ngủ sau 15 phút không traffic; robot heartbeat đều sẽ giữ service thức trong giờ dùng, nhưng qua đêm không ai gọi thì lần gọi đầu hôm sau chờ ~1 phút — **robot phải có reconnect/backoff** và coi Hub ngủ là trạng thái offline bình thường (đúng thiết kế offline-first trong docs/14).
- Ping giữ ấm (cron ngoài như cron-job.org gọi `/health` mỗi 10 phút) chỉ là mẹo demo: tốn instance-hours và có thể vi phạm tinh thần free tier nếu lạm dụng. Chỉ dùng khi quay demo có giờ cố định, và nói rõ trong storyboard.
- DeepSeek/STT/TTS tính phí riêng theo API — “server $0” không có nghĩa là “AI $0”. Tắt `DEEPSEEK_API_KEY` thì `/health` báo `deepseek_configured: false` và phần chat chưa chạy, nhưng devices/OTA/memory demo vẫn phục vụ được.

## Giới hạn dữ liệu — điều phải nói thẳng

Bản `cloud-hub` hiện tại lưu devices, command queue, memory, schedules **in-memory** (repository dict). Trên mọi server miễn phí (đặc biệt Render ngủ/redeploy), **restart = mất toàn bộ** dữ liệu đó. Vì vậy:

- Giai đoạn demo hiện tại: chấp nhận được — robot tự đăng ký lại bằng heartbeat, người dùng dạy lại fact/đặt lại lịch trong vài phút.
- Khi dùng thật: gắn Postgres/SQLite trên persistent volume (Render paid disk, Railway volume, hoặc VPS Oracle) trước khi giao robot cho người nhà. Đây là việc của roadmap backend, không phải việc của trang web.
- Backup trước khi đổi server (S7): export dữ liệu Hub ra ngoài VPS cũ — đừng để bản sao duy nhất nằm trên máy sắp bị thu hồi.

## Checklist nối Hub miễn phí → robot thật phản ứng

- [ ] `<hub-url>/health` trả 200 từ điện thoại/máy khác mạng.
- [ ] Web remote: dán Hub URL → badge 🟢 LIVE, danh sách robot thật hiện ra (không còn robot DEMO).
- [ ] Bấm `beep` trên remote → nhật ký ghi “Đã gửi” và robot kêu ở heartbeat kế tiếp.
- [ ] Tắt Hub 1 phút (hoặc để Render ngủ) → robot hiện offline nhưng vẫn chạy alarm đã lưu; bật lại Hub → robot tự nối lại không cần cấu hình SoftAP.
- [ ] Không có API key/token nào trong firmware, web hay git — chỉ nằm trong env của server.

## Liên kết

- Luồng đổi server khi VPS chết: [13-workflow-sequence-storyboard.md](13-workflow-sequence-storyboard.md) (mục S7)
- Offline/local storage khi Hub mất: [14-local-storage-64gb.md](14-local-storage-64gb.md)
- Repo server: `ESP32-modules/cloud-hub` (`render.yaml`, `railway.toml`, `Dockerfile`)
- Nguồn đối chiếu free tier (12/2026): [Render Free docs](https://render.com/docs/free) · [so sánh WebSocket hosting 2026](https://gregale.dev/articles/websockets-scale-to-zero-platforms-compared) · [so sánh free FastAPI hosting 2026](https://gregale.dev/articles/free-fastapi-hosting) · [Oracle Always Free A1 2 OCPU/12 GB](https://community.oracle.com/customerconnect/discussion/970310/oci-always-free-updated-ampere-a1-compute-allocation) · [Cloudflare Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)
