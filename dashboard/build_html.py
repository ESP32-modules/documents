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
:root{--bg:#fff;--panel:#fff;--ink:#151515;--text:#262626;--secondary:#595959;--muted:#595959;--line:#ededed;--line-strong:#d4d4d4;
--blue:#1f78ff;--pink:#1f78ff;--fill-subtle:#fafafa;--fill-strong:#f5f5f5;--pre-bg:#f5f5f5;--header-bg:rgba(255,255,255,.96);--shadow:0 0 0 1px rgba(21,21,21,.06),0 2px 4px rgba(21,21,21,.04);--radius:12px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
background:var(--bg);color:var(--ink);line-height:1.5;-webkit-font-smoothing:antialiased}
a{color:var(--blue)}a:hover{text-decoration:underline}
:focus-visible{outline:2px solid var(--blue);outline-offset:2px;border-radius:4px}
.topbar{position:sticky;top:0;z-index:10;background:var(--header-bg);border-bottom:1px solid var(--line)}
.topbar-in{max-width:80rem;margin:0 auto;padding:0 20px;min-height:56px;display:flex;gap:20px;align-items:center;flex-wrap:wrap}
.topbar .brand{font-weight:600;letter-spacing:-.02em;color:var(--ink);font-size:15px}
.topbar .brand:hover{text-decoration:none}
.topbar nav{display:flex;gap:4px;align-items:center;flex-wrap:wrap}
.topbar nav a{display:inline-flex;align-items:center;min-height:44px;padding:0 10px;color:var(--secondary);font-size:14px;font-weight:500;border-radius:8px}
.topbar nav a:hover{color:var(--ink);background:var(--fill-strong);text-decoration:none}
.topbar nav a:active{transform:scale(.97)}
.topbar .src{margin-left:auto;color:var(--muted);font-size:13px;font-family:"JetBrains Mono",ui-monospace,Consolas,monospace;max-width:42ch;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.topbar .progress{height:2px;background:var(--blue);transform:scaleX(0);transform-origin:0 50%}
.layout{display:grid;grid-template-columns:260px minmax(0,1fr);gap:36px;max-width:80rem;margin:0 auto;padding:32px 20px 56px}
aside.toc{position:sticky;top:80px;align-self:start;max-height:calc(100vh - 104px);overflow:auto;padding:4px 0}
aside.toc h2{font-size:12px;font-weight:500;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:0 0 10px}
aside.toc a{display:block;color:var(--secondary);font-size:14px;line-height:1.45;padding:5px 10px;border-radius:8px;border-left:2px solid transparent;text-decoration:none}
aside.toc a:hover{color:var(--ink);background:var(--fill-subtle);text-decoration:none}
aside.toc a.active{color:var(--ink);font-weight:600;border-left-color:var(--blue)}
aside.toc a.lv3{padding-left:22px;font-size:13px}
article{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:36px 44px;box-shadow:var(--shadow);min-width:0}
article h1{font-size:clamp(28px,4vw,36px);font-weight:450;line-height:1.25;letter-spacing:-.025em;text-wrap:balance;margin:0 0 18px}
article h2{font-size:26px;margin:36px 0 12px;padding-top:18px;border-top:1px solid var(--line);scroll-margin-top:76px}
article h3{font-size:20px;margin:28px 0 10px;scroll-margin-top:76px}
article h4{font-size:17px;margin:22px 0 8px}
article p{color:var(--text);margin:10px 0;text-wrap:pretty}
article ul,article ol{color:var(--text);padding-left:24px}
article li{margin:4px 0}
article li.task{list-style:none;margin-left:-24px}
article img{max-width:100%;height:auto;border-radius:8px;border:1px solid var(--line)}
pre{margin:16px 0;background:var(--pre-bg);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:16px 18px;overflow-x:auto;font-size:13px;line-height:1.6}
pre code{display:block;background:transparent;border:0;padding:0;color:inherit;font-family:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;line-height:1.6;white-space:pre}
pre.mermaid{background:#fff !important;color:var(--ink);border:1px solid var(--line);text-align:center}
code{font-family:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--fill-subtle);color:var(--ink);border:1px solid var(--line);border-radius:4px;padding:1px 6px;font-size:.92em}
blockquote{margin:16px 0;padding:12px 18px;border-left:3px solid var(--blue);background:var(--fill-subtle);border-radius:0 8px 8px 0;color:var(--text)}
hr{border:0;border-top:1px solid var(--line);margin:28px 0}
.table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:14px;margin:14px 0}
table{border-collapse:collapse;width:100%}
th,td{font-variant-numeric:tabular-nums;padding:11px 13px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line);color:var(--text)}
th{background:var(--fill-subtle);font-size:12px;font-weight:500;color:var(--secondary);text-transform:uppercase;letter-spacing:.04em}
tbody tr:hover{background:var(--fill-subtle)}
tr:last-child td{border-bottom:0}
.prevnext{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:32px;padding-top:20px;border-top:1px solid var(--line)}
.prevnext a{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid var(--line);border-radius:8px;color:var(--ink);font-size:14px;font-weight:500}
.prevnext a:hover{background:var(--fill-subtle);text-decoration:none}
.prevnext a:active{transform:scale(.97)}
.footer-note{color:var(--muted);font-size:13px;margin-top:22px}

/* Themes: light (default) / dark / blue / midnight — set via html[data-theme] */
:root,[data-theme="light"]{color-scheme:light}
[data-theme="dark"]{color-scheme:dark;--bg:#101010;--panel:#171717;--ink:#f5f5f5;--text:#e5e5e5;--secondary:#a3a3a3;--muted:#8a8a8a;--line:#2a2a2a;--line-strong:#404040;--blue:#5ea2ff;--fill-subtle:#1c1c1c;--fill-strong:#242424;--pre-bg:#1c1c1c;--header-bg:rgba(16,16,16,.96);--shadow:0 0 0 1px rgba(255,255,255,.08),0 2px 4px rgba(0,0,0,.4)}
[data-theme="blue"]{color-scheme:light;--bg:#eaf1fe;--panel:#ffffff;--ink:#102a52;--text:#1e3a5f;--secondary:#4a648c;--muted:#5b7396;--line:#cfdef7;--line-strong:#a9c4ef;--blue:#2563eb;--fill-subtle:#f2f7ff;--fill-strong:#e3edfd;--pre-bg:#eef4ff;--header-bg:rgba(234,241,254,.96);--shadow:0 0 0 1px rgba(37,99,235,.12),0 2px 4px rgba(16,42,82,.08)}
[data-theme="midnight"]{color-scheme:dark;--bg:#070b16;--panel:#0d1424;--ink:#e8efff;--text:#dbe7ff;--secondary:#9db1d6;--muted:#7d90b5;--line:#1e2a44;--line-strong:#31456b;--blue:#6ea8ff;--fill-subtle:#111a2e;--fill-strong:#16223c;--pre-bg:#0a1220;--header-bg:rgba(7,11,22,.96);--shadow:0 0 0 1px rgba(148,184,255,.14),0 2px 4px rgba(0,0,0,.5)}
.theme-switch{display:inline-flex;gap:2px;border:1px solid var(--line);border-radius:999px;padding:3px;background:var(--panel);margin-left:12px}
.theme-switch button{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 12px;border:0;border-radius:999px;background:transparent;color:var(--secondary);font:inherit;font-size:13px;font-weight:500;cursor:pointer}
.theme-switch button:hover{color:var(--ink);background:var(--fill-strong)}
.theme-switch button:active{transform:scale(.96)}
.theme-switch button[aria-pressed="true"]{background:var(--fill-strong);color:var(--ink);font-weight:600}
.theme-switch .dot{width:10px;height:10px;border-radius:50%;border:1px solid var(--line-strong);flex:0 0 auto}
@media(max-width:640px){.theme-switch button{padding:0 9px}.theme-switch button{font-size:12px}}
@media(prefers-reduced-motion:no-preference){body,header.topbar,article,aside.toc,pre,blockquote,.table-wrap,.prevnext a,.theme-switch{transition:background-color 150ms ease-out,border-color 150ms ease-out,color 150ms ease-out}}


/* Layout pass (docs): tidy header, dots-only themes, calmer measure */
.topbar-in{gap:14px;flex-wrap:nowrap}
.topbar .brand{font-size:16px;white-space:nowrap}
.theme-switch .lbl{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.theme-switch button[aria-pressed="true"]{box-shadow:inset 0 0 0 1px var(--line-strong)}
@media(max-width:1200px){.topbar .src{display:none}}
@media(max-width:900px){.topbar-in{flex-wrap:wrap}}

/* Mobile focus pass (docs): compact header, readable article, no sideways scroll */
@media(max-width:900px){
  .topbar-in{gap:2px 10px;padding:8px 16px}
  .topbar nav{margin:0 -16px;padding:2px 16px 6px}
  .topbar nav a{min-height:38px;padding:0 13px;font-size:13px;background:var(--fill-subtle);border:1px solid var(--line)}
  .topbar nav a.back-btn{background:var(--fill-strong)}
  .theme-switch{margin-left:auto}
  .theme-switch button{min-height:38px;padding:0 8px}
  aside.toc{max-height:170px;padding:12px 14px}
  article h1{font-size:26px;line-height:1.25}
  article h2{font-size:21px;margin-top:26px}
  article p,article li{font-size:15px}
  pre{font-size:12px}
  code{font-size:12px;overflow-wrap:anywhere}
  .prevnext a{width:100%}
}
@media(max-width:480px){
  .layout{padding:16px 12px 40px}
  article{padding:18px 14px}
  aside.toc{max-height:150px}
}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important;animation:none!important}}

.topbar-in{flex-wrap:nowrap}
.topbar nav a.back-btn{border:1px solid var(--line);background:var(--fill-subtle);color:var(--ink);font-weight:600;padding:0 14px}
@media(max-width:1150px){.theme-switch .lbl{display:none}}
@media(max-width:900px){.topbar-in{flex-wrap:wrap}}
@media(max-width:900px){.layout{grid-template-columns:1fr;gap:20px;padding:24px 16px 48px}aside.toc{position:static;max-height:none;border:1px solid var(--line);border-radius:12px;padding:14px 16px;background:var(--fill-subtle)}aside.toc a{border-left:0;padding:4px 6px;display:inline-block}aside.toc a.lv3{padding-left:6px}article{padding:26px 20px}.topbar .src{display:none}}
/* Responsive pass (docs): 2-row header, scrollable nav, compact article */
img{max-width:100%}
.topbar nav{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;min-width:0}
.topbar nav::-webkit-scrollbar{display:none}
.topbar nav a{flex:0 0 auto;white-space:nowrap}
@media(max-width:900px){
  .topbar-in{display:flex;flex-wrap:wrap;gap:4px 12px;padding-top:8px;padding-bottom:8px;min-height:0}
  .topbar .brand{order:1}
  .theme-switch{order:2;margin-left:auto}
  .topbar nav{order:3;flex-basis:100%}
  .layout{padding:20px 16px 48px;gap:16px}
  aside.toc{max-height:200px;overflow:auto}
  article{padding:24px 18px}
  article h1{font-size:28px}
  .prevnext{flex-direction:column}
  .prevnext a{justify-content:center}
}
@media(max-width:560px){
  .topbar .brand{font-size:15px}
  .topbar nav a{min-height:38px;padding:0 12px;font-size:13px}
  .theme-switch button{min-height:36px;padding:0 9px}
  article{padding:20px 14px;border-radius:10px}
  pre{padding:12px}
}
/* Header tidy pass (docs): no underlines, round theme dots, 1-row mobile header */
.topbar a{text-decoration:none}
.topbar .brand{padding:7px 10px;margin-left:-10px;border-radius:8px}
.topbar .brand:hover{background:var(--fill-strong)}
.topbar nav a.md-link{color:var(--muted);border:1px solid var(--line);background:var(--fill-subtle);font-size:13px;font-weight:500;padding:0 14px}
.topbar nav a.md-link:hover{color:var(--ink);background:var(--fill-strong)}
.theme-switch{align-items:center}
.theme-switch button{width:40px;height:40px;min-height:40px;padding:0;display:grid;place-items:center;border-radius:50%}
.theme-switch .dot{width:12px;height:12px}
@media(max-width:900px){
  .topbar nav{display:none}
  .theme-switch{margin-left:auto}
  .theme-switch button{width:38px;height:38px;min-height:38px}
}
/* Small-screen pass (docs): true round dots */
.theme-switch .lbl{display:none}
.theme-switch{flex:0 0 auto}
.theme-switch button{flex:0 0 38px;width:38px;height:38px}
@media(max-width:640px){
  .theme-switch button{flex-basis:34px;width:34px;height:34px;min-height:34px}
  .theme-switch .dot{width:10px;height:10px}
  .topbar .brand{flex:0 0 auto}
}
@media(max-width:380px){
  .theme-switch button{flex-basis:31px;width:31px;height:31px;min-height:31px}
}
/* Theme lock (docs): pill never stretches */
.theme-switch{flex:0 0 auto!important;width:max-content;max-width:100%;align-self:center}
.theme-switch button{flex:0 0 38px!important;width:38px;height:38px;aspect-ratio:1/1}
"""

MERMAID_JS = """
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<script>if(window.mermaid){mermaid.initialize({startOnLoad:true,theme:'default'});}</script>
"""



SCROLL_JS = """
<script>
(function(){
  try{history.scrollRestoration='manual';}catch(e){}
  var key='scroll:'+location.pathname+location.search;
  var saved=null;
  try{saved=sessionStorage.getItem(key);}catch(e){}
  var de=document.documentElement;
  var prevBehavior=de.style.scrollBehavior;
  de.style.scrollBehavior='auto';
  function restore(){
    if(location.hash) return;
    if(saved!==null){var y=parseInt(saved,10); if(!isNaN(y)&&y>0) window.scrollTo(0,y);}
  }
  requestAnimationFrame(function(){restore(); setTimeout(restore,60); setTimeout(restore,300);});
  var ticking=false;
  function save(){
    if(!ticking){ticking=true; requestAnimationFrame(function(){
      try{sessionStorage.setItem(key,String(window.scrollY));}catch(e){}
      ticking=false;
    });}
  }
  window.addEventListener('scroll',save,{passive:true});
  window.addEventListener('pagehide',function(){try{sessionStorage.setItem(key,String(window.scrollY));}catch(e){}});
  window.addEventListener('pageshow',function(){restore(); setTimeout(function(){de.style.scrollBehavior=prevBehavior;},350);});
  var bar=document.getElementById('progress');
  function prog(){
    if(!bar) return;
    var h=de.scrollHeight-window.innerHeight;
    var p=h>0 ? Math.min(1,Math.max(0,window.scrollY/h)) : 0;
    bar.style.transform='scaleX('+p+')';
  }
  window.addEventListener('scroll',prog,{passive:true});
  requestAnimationFrame(prog);
  var links=[].slice.call(document.querySelectorAll('.toc a'));
  if(links.length && 'IntersectionObserver' in window){
    var map={};
    links.forEach(function(a){ if(a.hash) map[a.hash.slice(1)]=a; });
    var obs=new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if(en.isIntersecting){
          links.forEach(function(a){a.classList.remove('active');});
          var a=map[en.target.id]; if(a) a.classList.add('active');
        }
      });
    },{rootMargin:'-80px 0px -70% 0px'});
    Object.keys(map).forEach(function(id){var el=document.getElementById(id); if(el) obs.observe(el);});
  }
})();
</script>
"""


THEME_INIT = "<script>\ntry{var t=localStorage.getItem('bot-theme');if(!t||['light','dark','blue','midnight'].indexOf(t)<0){t='midnight';}document.documentElement.dataset.theme=t;}catch(e){document.documentElement.dataset.theme='light';}\n</script>"

THEME_JS = "<script>\n(function(){\n  var root=document.documentElement;\n  var btns=[].slice.call(document.querySelectorAll('[data-set-theme]'));\n  function mark(){\n    var cur=root.dataset.theme||'light';\n    btns.forEach(function(b){b.setAttribute('aria-pressed', String(b.getAttribute('data-set-theme')===cur));});\n  }\n  btns.forEach(function(b){\n    b.addEventListener('click',function(){\n      var name=b.getAttribute('data-set-theme');\n      root.dataset.theme=name; mark();\n      try{localStorage.setItem('bot-theme',name);}catch(e){}\n    });\n  });\n  mark();\n})();\n</script>"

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
    scroll_js = SCROLL_JS
    theme_init = THEME_INIT
    theme_js = THEME_JS
    page = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title, quote=False)} · IoT Companion Bot</title>
{theme_init}
<style>{CSS}</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-in">
    <a class="brand" href="{html.escape(dashboard_href, quote=True)}">IoT Companion Bot</a>
    <nav>
      <a class="md-link" href="https://github.com/ESP32-modules/project-plan/blob/main/{html.escape(md_path.relative_to(ROOT).as_posix(), quote=True)}" target="_blank" rel="noopener">File .md gốc</a>
    </nav>
  <div class="theme-switch" role="group" aria-label="Chủ đề giao diện">
        <button type="button" data-set-theme="light" aria-pressed="true" title="Light theme" aria-label="Light theme"><span class="dot" style="background:#ffffff" aria-hidden="true"></span><span class="lbl">Light</span></button>
        <button type="button" data-set-theme="dark" aria-pressed="false" title="Dark theme" aria-label="Dark theme"><span class="dot" style="background:#171717" aria-hidden="true"></span><span class="lbl">Dark</span></button>
        <button type="button" data-set-theme="blue" aria-pressed="false" title="Blue theme" aria-label="Blue theme"><span class="dot" style="background:#2563eb" aria-hidden="true"></span><span class="lbl">Blue</span></button>
        <button type="button" data-set-theme="midnight" aria-pressed="false" title="Midnight theme" aria-label="Midnight theme"><span class="dot" style="background:#0d1424" aria-hidden="true"></span><span class="lbl">Midnight</span></button>
      </div>
    <span class="src" title="{html.escape(md_path.relative_to(ROOT).as_posix(), quote=False)}">{html.escape(md_path.relative_to(ROOT).as_posix(), quote=False)}</span>
  </div>
  <div class="progress" id="progress"></div>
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

{scroll_js}
{theme_js}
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
    (DASHBOARD / '.nojekyll').write_text('', encoding='utf-8')
    for path in generated:
        print(f'generated {path.relative_to(ROOT)}')
    print(f'done: {len(generated)} pages')


if __name__ == '__main__':
    main()
