#!/usr/bin/env python3
"""Generate readable standalone HTML pages next to Markdown docs.

This lets team members open the documentation directly from disk via
file:// URLs (the project folder is often opened locally) instead of
seeing raw Markdown text in the browser. The .md files remain the
source of truth; re-run this script after editing them:

    python dashboard/build_html.py
"""
from __future__ import annotations

import html
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DASHBOARD = ROOT / 'dashboard'
SITE = DASHBOARD / 'site'
ASSETS_SRC = ROOT / 'assets'
ASSETS_OUT = DASHBOARD / 'assets'
_CTX = {'src_dir': ROOT, 'out_dir': SITE}

CSS = """
:root{--bg:#fff;--panel:#fff;--ink:#151515;--muted:#595959;--line:#ededed;
--blue:#1f78ff;--pink:#1f78ff;--radius:12px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
background:var(--bg);color:var(--ink);line-height:1.5;-webkit-font-smoothing:antialiased}
a{color:var(--blue)}a:hover{text-decoration:underline}
:focus-visible{outline:2px solid var(--blue);outline-offset:2px;border-radius:4px}
.topbar{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:10px;align-items:center;
padding:10px 18px;background:rgba(255,255,255,.96);border-bottom:1px solid var(--line)}
.topbar a{font-weight:700;font-size:14px}
.topbar .spacer{flex:1}.topbar .src{color:var(--muted);font-weight:600}
.layout{display:grid;grid-template-columns:280px minmax(0,1fr);gap:24px;max-width:1320px;margin:0 auto;padding:24px 18px 48px}
aside.toc{position:sticky;top:64px;align-self:start;max-height:calc(100vh - 84px);overflow:auto;
background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px}
aside.toc h2{font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:0 0 10px}
aside.toc a{display:block;color:#344054;font-size:14px;padding:4px 6px;border-radius:8px;text-decoration:none}
aside.toc a:hover{background:#fafafa;text-decoration:none}
aside.toc a.lv3{padding-left:20px;font-size:13px;color:var(--muted)}
article{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:34px 40px;box-shadow:0 0 0 1px rgba(21,21,21,.06),0 2px 4px rgba(21,21,21,.04);min-width:0}
article h1{font-size:clamp(28px,4vw,36px);font-weight:450;line-height:1.25;letter-spacing:-.025em;text-wrap:balance;margin:0 0 18px}
article h2{font-size:26px;margin:36px 0 12px;padding-top:18px;border-top:1px solid var(--line);scroll-margin-top:76px}
article h3{font-size:20px;margin:28px 0 10px;scroll-margin-top:76px}
article h4{font-size:17px;margin:22px 0 8px}
article p{color:#262626;margin:10px 0;text-wrap:pretty}
article ul,article ol{color:#262626;padding-left:24px}
article li{margin:4px 0}
article li.task{list-style:none;margin-left:-24px}
article img{max-width:100%;height:auto;border-radius:8px;border:1px solid var(--line)}
pre{margin:16px 0;background:#f5f5f5;color:#151515;border:1px solid var(--line);border-radius:8px;padding:16px 18px;overflow-x:auto;font-size:13px;line-height:1.6}
pre code{display:block;background:transparent;border:0;padding:0;color:inherit;font-family:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;line-height:1.6;white-space:pre}
pre.mermaid{background:#fff;color:var(--ink);border:1px solid var(--line);text-align:center}
code{font-family:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:#fafafa;color:#151515;border:1px solid var(--line);border-radius:4px;padding:1px 6px;font-size:.92em}
blockquote{margin:16px 0;padding:12px 18px;border-left:3px solid var(--blue);background:#fafafa;border-radius:0 8px 8px 0;color:#262626}
hr{border:0;border-top:1px solid var(--line);margin:28px 0}
.table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:14px 0}
table{border-collapse:collapse;width:100%}
th,td{font-variant-numeric:tabular-nums;padding:11px 13px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line);color:#262626}
th{background:#fafafa;font-size:12px;font-weight:500;color:#595959;text-transform:uppercase;letter-spacing:.04em}
tbody tr:hover{background:#fafafa}
tr:last-child td{border-bottom:0}
.prevnext{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:28px;padding-top:18px;border-top:1px solid var(--line)}
.prevnext a{font-weight:700}
.footer-note{color:var(--muted);font-size:13px;margin-top:22px}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important;animation:none!important}}
@media(max-width:900px){.layout{grid-template-columns:1fr}aside.toc{position:static;max-height:none}article{padding:24px 18px}}
"""

MERMAID_JS = """
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<script>if(window.mermaid){mermaid.initialize({startOnLoad:true,theme:'default'});}</script>
"""


def slugify(text: str) -> str:
    text = re.sub(r'<[^>]+>', '', text)
    text = text.strip().lower()
    text = re.sub(r'[^\w\s-]', '', text, flags=re.UNICODE)
    text = re.sub(r'\s+', '-', text)
    return text


def rewrite_href(url: str) -> str:
    # Map a repo-relative link in a .md file to the published location
    # under dashboard/:  *.md -> site/*.html, assets/* -> assets/*,
    # dashboard/* stays. Relative path is recomputed from the output dir.
    if re.match(r'^(https?:|mailto:|data:|#)', url):
        return url
    if '#' in url:
        path_part, frag = url.split('#', 1)
        frag = '#' + frag
    else:
        path_part, frag = url, ''
    if not path_part:
        return url
    src_dir = _CTX['src_dir']; out_dir = _CTX['out_dir']
    candidate = Path(os.path.normpath(src_dir / path_part))
    try:
        rel = candidate.relative_to(ROOT)
    except ValueError:
        return re.sub(r'\.md($|#)', r'.html\1', url)
    if rel.suffix == '.md':
        target = SITE / rel.with_suffix('.html')
    elif rel.parts and rel.parts[0] == 'assets':
        target = DASHBOARD / rel
    elif rel.parts and rel.parts[0] == 'dashboard':
        target = ROOT / rel
    else:
        target = SITE / rel
    return _rel(out_dir, target) + frag


def inline(text: str) -> str:
    codes: list[str] = []

    def stash(m: re.Match) -> str:
        codes.append(html.escape(m.group(1), quote=False))
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r'`([^`]+)`', stash, text)
    text = html.escape(text, quote=False)

    def img_repl(m: re.Match) -> str:
        alt = m.group(1)
        src = rewrite_href(html.unescape(m.group(2)))
        return f'<img alt="{alt}" src="{html.escape(src, quote=True)}">'

    def link_repl(m: re.Match) -> str:
        label = m.group(1)
        url = rewrite_href(html.unescape(m.group(2)))
        return f'<a href="{html.escape(url, quote=True)}">{label}</a>'

    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', img_repl, text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link_repl, text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', r'<em>\1</em>', text)
    text = re.sub(r'\x00(\d+)\x00', lambda m: f"<code>{codes[int(m.group(1))]}</code>", text)
    return text


def plain(text: str) -> str:
    text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return text.replace('**', '').replace('`', '').strip()


def split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith('|'):
        line = line[1:]
    if line.endswith('|'):
        line = line[:-1]
    return [c.strip() for c in re.split(r'(?<!\\)\|', line)]


def render_markdown(md: str) -> tuple[str, list[tuple[int, str, str]], str]:
    lines = md.splitlines()
    out: list[str] = []
    toc: list[tuple[int, str, str]] = []
    title = ''
    i = 0
    n = len(lines)

    def is_table_start(idx: int) -> bool:
        if idx + 1 >= n or not lines[idx].lstrip().startswith('|'):
            return False
        sep = lines[idx + 1].strip()
        return bool(re.fullmatch(r'\|?[\s:|-]+\|?', sep)) and '-' in sep

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith('```'):
            lang = stripped[3:].strip()
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith('```'):
                buf.append(lines[i])
                i += 1
            i += 1  # closing fence
            raw = '\n'.join(buf)
            if lang == 'mermaid':
                out.append(f'<pre class="mermaid">{html.escape(raw, quote=False)}</pre>')
            else:
                cls = f' class="language-{html.escape(lang, quote=True)}"' if lang else ''
                out.append(f'<pre><code{cls}>{html.escape(raw, quote=False)}</code></pre>')
            continue

        heading = re.match(r'^(#{1,6})\s+(.*?)\s*$', line)
        if heading:
            level = len(heading.group(1))
            raw_text = heading.group(2)
            label = plain(raw_text)
            slug = slugify(label)
            if level == 1 and not title:
                title = label
            if level in (2, 3):
                toc.append((level, slug, label))
            out.append(f'<h{level} id="{html.escape(slug, quote=True)}">{inline(raw_text)}</h{level}>')
            i += 1
            continue

        if re.fullmatch(r'-{3,}', stripped):
            out.append('<hr>')
            i += 1
            continue

        if is_table_start(i):
            header = split_row(line)
            i += 2
            rows = []
            while i < n and lines[i].lstrip().startswith('|'):
                rows.append(split_row(lines[i]))
                i += 1
            thead = ''.join(f'<th>{inline(c)}</th>' for c in header)
            body_rows = []
            for row in rows:
                cells = (row + [''] * len(header))[: len(header)]
                body_rows.append('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in cells) + '</tr>')
            out.append(f'<div class="table-wrap"><table><thead><tr>{thead}</tr></thead><tbody>{"".join(body_rows)}</tbody></table></div>')
            continue

        if stripped.startswith('>'):
            buf = []
            while i < n and lines[i].strip().startswith('>'):
                buf.append(re.sub(r'^\s*>\s?', '', lines[i]))
                i += 1
            out.append('<blockquote>' + '<br>'.join(inline(b) for b in buf) + '</blockquote>')
            continue

        list_match = re.match(r'^(\s*)([-*]|\d+\.)\s+(.*)$', line)
        if list_match:
            ordered = bool(re.match(r'\d+\.', list_match.group(2)))
            tag = 'ol' if ordered else 'ul'
            items = []
            while i < n:
                m = re.match(r'^(\s*)([-*]|\d+\.)\s+(.*)$', lines[i])
                if not m:
                    break
                indent = len(m.group(1).replace('\t', '  '))
                content = m.group(3)
                cls = ' class="task"' if re.match(r'\[[ xX]\]\s', content) else ''
                style = f' style="margin-left:{indent * 8}px"' if indent >= 2 and not cls else ''
                checked = re.match(r'\[([ xX])\]\s+(.*)', content)
                if checked:
                    box = '<input type="checkbox" disabled checked> ' if checked.group(1).lower() == 'x' else '<input type="checkbox" disabled> '
                    content_html = box + inline(checked.group(2))
                else:
                    content_html = inline(content)
                items.append(f'<li{cls}{style}>{content_html}</li>')
                i += 1
            out.append(f'<{tag}>' + ''.join(items) + f'</{tag}>')
            continue

        if not stripped:
            i += 1
            continue

        # Paragraph: consume until blank line or a block starter.
        buf = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            if not nxt.strip() or nxt.strip().startswith('```') or re.match(r'^#{1,6}\s+', nxt) or re.fullmatch(r'-{3,}', nxt.strip()) or is_table_start(i) or nxt.strip().startswith('>'):
                break
            if re.match(r'^\s*([-*]|\d+\.)\s+', nxt):
                break
            buf.append(nxt.strip())
            i += 1
        out.append('<p>' + inline(' '.join(buf)) + '</p>')

    return '\n'.join(out), toc, title


def rel_target(source_dir: Path, target: Path) -> str:
    return Path(re.sub(r'\.md$', '.html', target.as_posix())).relative_to('.', ) if False else _rel(source_dir, target)


def _rel(source_dir: Path, target: Path) -> str:
    import os
    return Path(os.path.relpath(target, source_dir)).as_posix()


def build_page(md_path: Path, prev_path: Path | None, next_path: Path | None) -> Path:
    out_path = SITE / md_path.relative_to(ROOT).with_suffix('.html')
    out_dir = out_path.parent
    _CTX['src_dir'] = md_path.parent; _CTX['out_dir'] = out_dir
    dashboard_href = _rel(out_dir, DASHBOARD / 'index.html')

    body, toc, title = render_markdown(md_path.read_text(encoding='utf-8'))
    if not title:
        title = md_path.stem

    toc_html = ''.join(
        f'<a class="lv{level}" href="#{html.escape(slug, quote=True)}">{html.escape(label, quote=False)}</a>'
        for level, slug, label in toc
    ) or '<span class="small">Không có mục lục</span>'

    def nav_link(path: Path | None, label: str) -> str:
        if path is None:
            return '<span></span>'
        href = _rel(out_dir, SITE / path.relative_to(ROOT).with_suffix('.html'))
        return f'<a href="{html.escape(href, quote=True)}">{label}: {html.escape(plain(path.stem), quote=False)}</a>'

    mermaid = MERMAID_JS if 'class="mermaid"' in body else ''
    page = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title, quote=False)} · IoT Companion Bot</title>
<style>{CSS}</style>
</head>
<body>
<header class="topbar">
  <a href="{html.escape(dashboard_href, quote=True)}">← Dashboard</a>
  <span class="spacer"></span>
  <span class="src">Nguồn: {html.escape(md_path.relative_to(ROOT).as_posix(), quote=False)}</span>
  <a href="{html.escape(md_path.name, quote=True)}">Xem .md gốc</a>
</header>
<div class="layout">
  <aside class="toc"><h2>Mục lục</h2>{toc_html}</aside>
  <article>
{body}
    <nav class="prevnext">{nav_link(prev_path, '← Trước')}{nav_link(next_path, 'Tiếp theo →')}</nav>
    <p class="footer-note">Trang HTML được sinh tự động từ Markdown bằng <code>dashboard/build_html.py</code> vào <code>dashboard/site/</code>. Sửa nội dung ở file .md rồi chạy lại script.</p>
  </article>
</div>
{mermaid}
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page, encoding='utf-8')
    return out_path


def main() -> None:
    groups: list[list[Path]] = [
        [ROOT / 'README.md', ROOT / 'PLAN.md'],
        sorted((ROOT / 'architectures').glob('*.md')),
        sorted((ROOT / 'docs').glob('*.md')),
    ]
    # Clean previous output so deleted/renamed docs do not linger in site/.
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True, exist_ok=True)
    # Publish assets inside dashboard/ so GitHub Pages (publish dir = dashboard/) can serve them.
    if ASSETS_OUT.exists():
        shutil.rmtree(ASSETS_OUT)
    if ASSETS_SRC.exists():
        shutil.copytree(ASSETS_SRC, ASSETS_OUT)
    generated: list[Path] = []
    for group in groups:
        group = [p for p in group if p.exists()]
        for idx, md_path in enumerate(group):
            prev_path = group[idx - 1] if idx > 0 else None
            next_path = group[idx + 1] if idx + 1 < len(group) else None
            generated.append(build_page(md_path, prev_path, next_path))
    for group in groups:
        for md_path in group:
            if md_path.exists():
                dest = SITE / md_path.relative_to(ROOT)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(md_path, dest)
    (DASHBOARD / '.nojekyll').write_text('', encoding='utf-8')
    for path in generated:
        print(f'generated {path.relative_to(ROOT)}')
    print(f'done: {len(generated)} pages')


if __name__ == '__main__':
    main()
