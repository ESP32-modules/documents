# Dashboard — GitHub Pages

Trang tài liệu tĩnh cho thành viên. **Chỉ mục này (README) giải thích lựa chọn + plan**; nội dung dự án nằm ở các file `.md` gốc.

## Cấu trúc

```
dashboard/
├─ index.html        # Trang chủ ngắn gọn (viết tay) — robot preview, BOM tóm tắt, bước 00–11
├─ build_html.py     # Sinh HTML từ .md, không cần thư viện ngoài
├─ site/             # [TỰ SINH — không sửa tay] chỉ .html từ docs/, architectures/, README, PLAN (.md gốc nằm ngoài site/)
└─ assets/           # [TỰ SINH] bản sao của ../assets/ để Pages phục vụ được ảnh/BOM
```

Publish directory trên GitHub Pages = `dashboard/`. Nhờ vậy mọi HTML đều nằm trong `/dashboard`, không rò rỉ ra gốc repo hay `docs/`, `architectures/`.

## Chạy local

```bash
python dashboard/build_html.py
# mở dashboard/index.html (file://) — link sang site/... và assets/ đều tương đối
```

Muốn xem đúng như production thì chạy server tĩnh trong thư mục `dashboard/`:

```bash
python -m http.server 8000 --directory dashboard
# http://localhost:8000
```

## Deploy GitHub Pages (lựa chọn đã chốt)

- **Cách chọn:** GitHub Actions (`/.github/workflows/pages.yml`) build bằng `build_html.py` rồi upload thư mục `dashboard/`. Không dùng nhánh `gh-pages`, không commit HTML sinh ra.
- **Vì sao:** repo này là docs-only; workflow tự sinh HTML mỗi lần push `main` nên không bao giờ lệch với `.md`, và chỉ cần bật Pages một lần.
- **Bật Pages (làm 1 lần):** vào repo → Settings → Pages → Build and deployment → Source: **GitHub Actions**.
- **URL dự kiến:** `https://esp32-modules.github.io/project-plan/` (trang chủ = `dashboard/index.html`).

File `.nojekyll` được script tạo trong `dashboard/` để Pages không bỏ qua file/thư mục bắt đầu bằng `_`.

## Quy ước sửa tài liệu

1. Sửa nội dung ở file `.md` gốc (`README.md`, `PLAN.md`, `docs/`, `architectures/`).
2. Chạy lại `python dashboard/build_html.py` để xem trước.
3. **Không sửa tay** trong `dashboard/site/` hay `dashboard/assets/` — hai thư mục này nằm trong `.gitignore` và sẽ bị ghi đè khi build.
4. Trang chủ `dashboard/index.html` là file viết tay duy nhất cần giữ ngắn: chỉ tóm tắt + link, nội dung dài để ở trang `site/...`.
