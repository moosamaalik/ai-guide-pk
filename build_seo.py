"""
SEO Static Page & Sitemap Generator for AI Guide PK
Run: python3 build_seo.py
"""
import html
import json
import pathlib
import re
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
POSTS_DIR = PUBLIC / "posts"
POSTS_DATA = ROOT / "posts_data.json"

# Change this single constant to your real domain (e.g. https://aiguidepk.com) and re-run!
SITE_URL = "https://moosamaalik.github.io/ai-guide-pk"
SITE_NAME = "AI Guide PK"
SITE_EMAIL = "editor@aiguidepk.com"
GOOGLE_TAG_ID = "GTM-MXXFB6Z7"
GOOGLE_TAG_SNIPPET = f"""<!-- GOOGLE_TAG_START -->
<script async src="https://www.googletagmanager.com/gtm.js?id={GOOGLE_TAG_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
</script>
<!-- GOOGLE_TAG_END -->"""
GISCUS_REPO = "moosamaalik/ai-guide-pk"
GISCUS_REPO_ID = "R_kgDOWqQOyQ"
GISCUS_CATEGORY = "General"
GISCUS_CATEGORY_ID = "DIC_kwDOWqQOyc4DO8Ji"

CAT_LABELS = {
    "ai-tools": ("AI Tools", "AI ٹولز"),
    "how-to": ("How-To Guides", "آسان گائیڈز"),
    "productivity": ("Productivity", "پروڈکٹیوٹی"),
    "earning": ("Earning & Skills", "کمائی اور سکلز"),
}


def esc(s: str) -> str:
    return html.escape(str(s or ""), quote=True)


def render_markdown_html(md: str, is_ur: bool = False) -> str:
    parts = re.split(r"```(?:prompt|code|text)?\n?", str(md or ""), flags=re.IGNORECASE)
    out = []
    cls = ' class="ur"' if is_ur else ""
    dir_attr = ' dir="rtl"' if is_ur else ' dir="ltr"'
    for i, part in enumerate(parts):
        if i % 2 == 1:
            code = part.strip()
            out.append(
                f'<div class="code-block" dir="ltr">'
                f'<div class="code-head"><span>AI Prompt</span>'
                f'<button type="button" class="copy-btn" onclick="copyPrompt(this)">Copy</button></div>'
                f'<pre>{esc(code)}</pre></div>'
            )
        else:
            list_buf = []

            def flush():
                if list_buf:
                    items = "".join(f"<li>{li}</li>" for li in list_buf)
                    out.append(f'<ul{cls}{dir_attr}>{items}</ul>')
                    list_buf.clear()

            for raw in part.splitlines():
                line = raw.strip()
                if not line:
                    flush()
                    continue
                rich = esc(line)
                rich = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", rich)
                if line.startswith("## "):
                    flush()
                    out.append(f'<h2{cls}{dir_attr}>{esc(line[3:])}</h2>')
                elif line.startswith("- "):
                    item = esc(line[2:])
                    item = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", item)
                    list_buf.append(item)
                elif line.startswith("> "):
                    flush()
                    tip = esc(line[2:])
                    tip = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", tip)
                    out.append(f'<div class="tip-box{ " ur" if is_ur else "" }"{dir_attr}>{tip}</div>')
                else:
                    flush()
                    out.append(f'<p{cls}{dir_attr}>{rich}</p>')
            flush()
    return "\n".join(out)


BASE_CSS = """
:root {
  --bg: #070b14; --surface: #11192c; --border: rgba(148,163,184,0.18);
  --text: #f1f5f9; --soft: #cbd5e1; --muted: #94a3b8;
  --ac1: #10b981; --ac2: #06b6d4; --ac3: #6366f1;
  --grad: linear-gradient(135deg, #10b981 0%, #06b6d4 55%, #6366f1 100%);
  --code-bg: #080d19; --code-text: #a5f3fc;
}
[data-theme="light"] {
  --bg: #f4f7fb; --surface: #ffffff; --border: rgba(15,23,42,0.12);
  --text: #0f172a; --soft: #334155; --muted: #64748b;
  --code-bg: #0f172a; --code-text: #7dd3fc;
}
*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0; font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  background: radial-gradient(800px 420px at 10% -5%, rgba(16,185,129,0.14), transparent 60%), var(--bg);
  color: var(--text); line-height: 1.72;
}
.ur { font-family: "Noto Nastaliq Urdu", "Jameel Noori Nastaleeq", "Noto Sans Arabic", "Segoe UI", sans-serif; line-height: 2.05; }
a { color: inherit; text-decoration: none; }
#bar { position: fixed; top: 0; left: 0; right: 0; height: 3px; background: var(--grad); transform: scaleX(0); transform-origin: left; z-index: 90; }
header {
  position: sticky; top: 0; z-index: 50;
  background: rgba(7,11,20,0.88); backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--border);
}
[data-theme="light"] header { background: rgba(244,247,251,0.9); }
.nav { max-width: 960px; margin: 0 auto; padding: 12px 18px; display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.brand { display: flex; align-items: center; gap: 10px; font-weight: 800; font-size: 16px; }
.logo { width: 34px; height: 34px; border-radius: 10px; background: var(--grad); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 900; }
.controls { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.pills { display: inline-flex; background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 3px; gap: 2px; }
.pills button { border: 0; background: transparent; color: var(--muted); padding: 5px 10px; border-radius: 7px; font-size: 12px; font-weight: 700; cursor: pointer; }
.pills button.active { background: var(--grad); color: #fff; }
.btn { display: inline-flex; align-items: center; gap: 6px; padding: 7px 12px; border-radius: 10px; border: 1px solid var(--border); background: var(--surface); color: var(--text); font-size: 12px; font-weight: 700; cursor: pointer; }
.btn:hover { border-color: var(--ac1); color: var(--ac1); }
.btn-primary { background: var(--grad); color: #fff; border: 0; }
.btn-primary:hover { opacity: 0.92; color: #fff; }
main { max-width: 880px; margin: 0 auto; padding: 28px 18px 56px; }
.crumb { font-size: 12.5px; color: var(--muted); display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 16px; }
.crumb a:hover { color: var(--ac1); }
.hero-img { width: 100%; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 20px; border: 1px solid var(--border); display: block; margin-bottom: 22px; box-shadow: 0 20px 50px -22px rgba(0,0,0,0.6); }
.meta { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; font-size: 12.5px; color: var(--muted); margin-bottom: 12px; }
.tag { padding: 3px 11px; border-radius: 999px; background: rgba(16,185,129,0.14); color: var(--ac1); font-weight: 700; }
h1 { margin: 0 0 10px; font-size: clamp(24px, 4vw, 36px); line-height: 1.22; letter-spacing: -0.02em; }
.excerpt { font-size: 16.5px; color: var(--soft); margin: 0 0 24px; }
article h2 { margin: 28px 0 10px; font-size: 21px; color: var(--ac1); }
article p { margin: 12px 0; color: var(--soft); font-size: 16px; }
article ul { margin: 10px 0 16px; padding-inline-start: 22px; color: var(--soft); }
article li { margin: 6px 0; }
.tip-box { margin: 18px 0; padding: 14px 18px; border-radius: 14px; background: rgba(16,185,129,0.12); border-inline-start: 4px solid var(--ac1); color: var(--text); font-size: 15px; }
.code-block { margin: 18px 0; border-radius: 14px; overflow: hidden; background: var(--code-bg); border: 1px solid var(--border); }
.code-head { display: flex; justify-content: space-between; align-items: center; padding: 8px 14px; border-bottom: 1px solid rgba(255,255,255,0.1); font-size: 12px; color: #94a3b8; }
.copy-btn { background: rgba(16,185,129,0.2); border: 1px solid var(--ac1); color: var(--ac1); border-radius: 8px; padding: 3px 10px; font-size: 12px; font-weight: 700; cursor: pointer; }
.code-block pre { margin: 0; padding: 15px; color: var(--code-text); font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 13.5px; white-space: pre-wrap; }
.dual { display: grid; grid-template-columns: 1fr 1fr; gap: 26px; }
.dual > section:first-child { border-inline-end: 1px solid var(--border); padding-inline-end: 20px; }
.share-row { display: flex; flex-wrap: wrap; gap: 10px; margin: 28px 0; padding: 18px 0; border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); }
.related { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; margin-top: 14px; }
.rel-card { border-radius: 16px; overflow: hidden; background: var(--surface); border: 1px solid var(--border); transition: transform 0.2s, border-color 0.2s; }
.rel-card:hover { transform: translateY(-3px); border-color: var(--ac1); }
.rel-card img { width: 100%; height: 126px; object-fit: cover; display: block; }
.rel-card .rc-body { padding: 12px; }
.rel-card h3 { margin: 6px 0 0; font-size: 14.5px; line-height: 1.35; }
.panel { background: var(--surface); border: 1px solid var(--border); border-radius: 20px; padding: 26px; }
footer { border-top: 1px solid var(--border); padding: 24px 18px; text-align: center; font-size: 12.5px; color: var(--muted); }
footer .fl { display: flex; flex-wrap: wrap; justify-content: center; gap: 16px; margin-top: 8px; }
footer a:hover { color: var(--ac1); }
@media (max-width: 780px) {
  .dual { grid-template-columns: 1fr; }
  .dual > section:first-child { border-inline-end: 0; border-bottom: 1px solid var(--border); padding-inline-end: 0; padding-bottom: 20px; }
}
"""

FONTS_HEAD = """<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&family=Noto+Nastaliq+Urdu:wght@400;600;700&family=Noto+Sans+Arabic:wght@400;600;700&display=swap" rel="stylesheet" />"""


def generate_post_page(post: dict, idx: int, all_posts: list) -> None:
    slug = post["id"]
    url = f"{SITE_URL}/posts/{slug}.html"
    img_url = f"{SITE_URL}/images/{post['theme']}.jpg"
    cat_en, cat_ur = CAT_LABELS.get(post["category"], (post["category"], post["category"]))
    prev_p = all_posts[idx - 1] if idx > 0 else None
    next_p = all_posts[idx + 1] if idx + 1 < len(all_posts) else None
    related = [p for p in all_posts if p["id"] != slug][:3]

    ld_article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": post["titleEn"],
        "alternativeHeadline": post["titleUr"],
        "description": post["excerptEn"],
        "image": [img_url],
        "datePublished": post["date"],
        "dateModified": post["date"],
        "author": {"@type": "Organization", "name": SITE_NAME, "url": SITE_URL},
        "publisher": {
            "@type": "Organization",
            "name": SITE_NAME,
            "logo": {"@type": "ImageObject", "url": img_url},
        },
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "inLanguage": ["en", "ur"],
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": cat_en, "item": f"{SITE_URL}/#guidesSection"},
            {"@type": "ListItem", "position": 3, "name": post["titleEn"], "item": url},
        ],
    }

    body_en_html = render_markdown_html(post["bodyEn"], is_ur=False)
    body_ur_html = render_markdown_html(post["bodyUr"], is_ur=True)
    wa_text = esc(f"{post['titleEn']} — {post['titleUr']}\n{url}")
    wa_href = f"https://wa.me/?text={html.escape(re.sub(r'[^A-Za-z0-9:/?=&%._\\-]+', '%20', post['titleEn'] + ' ' + url))}"

    rel_cards = "".join(
        f'<a class="rel-card" href="{r["id"]}.html">'
        f'<img src="../images/{r["theme"]}.jpg" alt="{esc(r["titleEn"])}" loading="lazy" />'
        f'<div class="rc-body"><span class="tag" style="font-size:11px">{esc(CAT_LABELS.get(r["category"], (r["category"],))[0])}</span>'
        f'<h3>{esc(r["titleEn"])}</h3></div></a>'
        for r in related
    )

    nav_links = ""
    if prev_p or next_p:
        p_html = f'<a class="btn" href="{prev_p["id"]}.html">← {esc(prev_p["titleEn"][:38])}…</a>' if prev_p else "<span></span>"
        n_html = f'<a class="btn" href="{next_p["id"]}.html">{esc(next_p["titleEn"][:38])}… →</a>' if next_p else "<span></span>"
        nav_links = f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;margin:22px 0">{p_html}{n_html}</div>'

    page_html = f"""<!DOCTYPE html>
<html lang="en" dir="ltr" data-theme="dark">
<head>
{GOOGLE_TAG_SNIPPET}
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(post['titleEn'])} | {SITE_NAME}</title>
<meta name="description" content="{esc(post['excerptEn'])}" />
<meta name="robots" content="index, follow" />
<link rel="canonical" href="{esc(url)}" />
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME} RSS Feed" href="{SITE_URL}/feed.xml" />
<meta property="og:type" content="article" />
<meta property="og:site_name" content="{SITE_NAME}" />
<meta property="og:title" content="{esc(post['titleEn'])} | {esc(post['titleUr'])}" />
<meta property="og:description" content="{esc(post['excerptEn'])}" />
<meta property="og:image" content="{esc(img_url)}" />
<meta property="og:image:width" content="720" />
<meta property="og:image:height" content="405" />
<meta property="og:url" content="{esc(url)}" />
<meta property="article:published_time" content="{esc(post['date'])}" />
<meta property="article:section" content="{esc(cat_en)}" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{esc(post['titleEn'])}" />
<meta name="twitter:description" content="{esc(post['excerptEn'])}" />
<meta name="twitter:image" content="{esc(img_url)}" />
{FONTS_HEAD}
<script type="application/ld+json">{json.dumps(ld_article, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld_crumb, ensure_ascii=False)}</script>
<style>{BASE_CSS}</style>
</head>
<body>
<div id="bar"></div>
<header>
  <div class="nav">
    <a class="brand" href="../index.html">
      <div class="logo">AI</div>
      <span>{SITE_NAME}</span>
    </a>
    <div class="controls">
      <div class="pills" aria-label="Language view">
        <button type="button" id="bEn" onclick="setMode('en')">EN</button>
        <button type="button" id="bUr" onclick="setMode('ur')">اردو</button>
        <button type="button" id="bBoth" class="active" onclick="setMode('both')">Both</button>
      </div>
      <button type="button" class="btn" id="themeBtn" onclick="toggleTheme()">☀️</button>
      <a class="btn" href="../index.html">← All Guides</a>
    </div>
  </div>
</header>

<main>
  <nav class="crumb" aria-label="Breadcrumb">
    <a href="../index.html">Home</a> <span>/</span>
    <a href="../index.html#guidesSection">{esc(cat_en)}</a> <span>/</span>
    <span>{esc(post['titleEn'])}</span>
  </nav>

  <article>
    <div class="meta">
      <span class="tag">{esc(cat_en)} / {esc(cat_ur)}</span>
      <span>{esc(post['date'])}</span>
      <span>•</span>
      <span>{post['readTime']} min read</span>
      <span>•</span>
      <span>{SITE_NAME} Editorial</span>
    </div>

    <img class="hero-img" src="../images/{post['theme']}.jpg" alt="{esc(post['titleEn'])}" />

    <div id="contentWrap" class="dual">
      <section id="secEn" dir="ltr">
        <h1>{esc(post['titleEn'])}</h1>
        <p class="excerpt">{esc(post['excerptEn'])}</p>
        {body_en_html}
      </section>
      <section id="secUr" dir="rtl">
        <h1 class="ur">{esc(post['titleUr'])}</h1>
        <p class="excerpt ur">{esc(post['excerptUr'])}</p>
        {body_ur_html}
      </section>
    </div>

    <div class="share-row">
      <a class="btn btn-primary" href="{wa_href}" target="_blank" rel="noopener">Share on WhatsApp</a>
      <button type="button" class="btn" onclick="copyLink(this)">Copy Article Link</button>
      <a class="btn" href="../index.html#interactiveStudio">Open AI Prompt Builder</a>
    </div>

    {nav_links}

    <section id="comments" style="margin-top:34px;padding-top:26px;border-top:1px solid var(--border)">
      <h2 style="margin:0 0 6px;font-size:20px">Comments &amp; Reactions / قارئین کے کمنٹس</h2>
      <p style="margin:0 0 16px;font-size:13.5px;color:var(--muted)">Real reactions and comments powered by GitHub Discussions — visible to everyone worldwide. / حقیقی لائکس اور کمنٹس سب قارئین کو نظر آتے ہیں۔</p>
      <div class="panel" style="padding:18px">
        <script src="https://giscus.app/client.js"
          data-repo="{GISCUS_REPO}"
          data-repo-id="{GISCUS_REPO_ID}"
          data-category="{GISCUS_CATEGORY}"
          data-category-id="{GISCUS_CATEGORY_ID}"
          data-mapping="pathname"
          data-strict="0"
          data-reactions-enabled="1"
          data-emit-metadata="0"
          data-input-position="top"
          data-theme="dark"
          data-lang="en"
          data-loading="lazy"
          crossorigin="anonymous"
          async>
        </script>
      </div>
    </section>

    <section style="margin-top:28px">
      <h2 style="margin:0 0 8px;font-size:20px">More Guides You May Like</h2>
      <div class="related">{rel_cards}</div>
    </section>
  </article>
</main>

<footer>
  <div><strong>{SITE_NAME}</strong> © 2027 — Bilingual Tech, AI Tools &amp; How-To Guides</div>
  <div class="fl">
    <a href="../index.html">Home</a>
    <a href="../about.html">About</a>
    <a href="../privacy.html">Privacy Policy</a>
    <a href="../terms.html">Terms</a>
    <a href="../contact.html">Contact</a>
    <a href="../feed.xml">RSS Feed</a>
    <a href="../sitemap.xml">Sitemap</a>
  </div>
</footer>

<script>
function setMode(m) {{
  const wrap = document.getElementById('contentWrap');
  const en = document.getElementById('secEn');
  const ur = document.getElementById('secUr');
  ['En','Ur','Both'].forEach(k => document.getElementById('b'+k).classList.toggle('active', k.toLowerCase()===m));
  if (m === 'en') {{ wrap.className = ''; en.style.display = 'block'; ur.style.display = 'none'; }}
  else if (m === 'ur') {{ wrap.className = ''; en.style.display = 'none'; ur.style.display = 'block'; }}
  else {{ wrap.className = 'dual'; en.style.display = 'block'; ur.style.display = 'block'; }}
}}
function toggleTheme() {{
  const cur = document.documentElement.getAttribute('data-theme');
  const nxt = cur === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', nxt);
  document.getElementById('themeBtn').textContent = nxt === 'dark' ? '☀️' : '🌙';
  const frame = document.querySelector('iframe.giscus-frame');
  if (frame) frame.contentWindow.postMessage({{ giscus: {{ setConfig: {{ theme: nxt === 'dark' ? 'dark' : 'light' }} }} }}, 'https://giscus.app');
}}
function copyPrompt(btn) {{
  const txt = btn.closest('.code-block').querySelector('pre').textContent;
  navigator.clipboard?.writeText(txt).catch(()=>{{}});
  const old = btn.textContent; btn.textContent = 'Copied!';
  setTimeout(() => btn.textContent = old, 1800);
}}
function copyLink(btn) {{
  navigator.clipboard?.writeText(window.location.href).catch(()=>{{}});
  const old = btn.textContent; btn.textContent = 'Link Copied!';
  setTimeout(() => btn.textContent = old, 1800);
}}
window.addEventListener('scroll', () => {{
  const h = document.documentElement;
  const pct = (h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight));
  document.getElementById('bar').style.transform = 'scaleX(' + Math.min(1, pct) + ')';
}});
</script>
</body>
</html>
"""
    (POSTS_DIR / f"{slug}.html").write_text(page_html, encoding="utf-8")


def generate_policy_page(filename: str, title_en: str, title_ur: str, desc: str, body_en: str, body_ur: str) -> None:
    url = f"{SITE_URL}/{filename}"
    img_url = f"{SITE_URL}/images/ai.jpg"
    html_text = f"""<!DOCTYPE html>
<html lang="en" dir="ltr" data-theme="dark">
<head>
{GOOGLE_TAG_SNIPPET}
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(title_en)} | {SITE_NAME}</title>
<meta name="description" content="{esc(desc)}" />
<link rel="canonical" href="{esc(url)}" />
<meta property="og:type" content="website" />
<meta property="og:title" content="{esc(title_en)} | {SITE_NAME}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:image" content="{esc(img_url)}" />
<meta property="og:url" content="{esc(url)}" />
{FONTS_HEAD}
<style>{BASE_CSS}</style>
</head>
<body>
<header>
  <div class="nav">
    <a class="brand" href="index.html"><div class="logo">AI</div><span>{SITE_NAME}</span></a>
    <div class="controls">
      <button type="button" class="btn" id="themeBtn" onclick="const d=document.documentElement;const n=d.getAttribute('data-theme')==='dark'?'light':'dark';d.setAttribute('data-theme',n);this.textContent=n==='dark'?'☀️':'🌙'">☀️</button>
      <a class="btn btn-primary" href="index.html">← Home</a>
    </div>
  </div>
</header>
<main>
  <div class="panel dual">
    <section dir="ltr">
      <h1>{esc(title_en)}</h1>
      {body_en}
    </section>
    <section dir="rtl">
      <h1 class="ur">{esc(title_ur)}</h1>
      {body_ur}
    </section>
  </div>
</main>
<footer>
  <div><strong>{SITE_NAME}</strong> © 2027 — Bilingual Tech, AI Tools &amp; How-To Guides</div>
  <div class="fl">
    <a href="index.html">Home</a>
    <a href="about.html">About</a>
    <a href="privacy.html">Privacy Policy</a>
    <a href="terms.html">Terms</a>
    <a href="contact.html">Contact</a>
    <a href="sitemap.xml">Sitemap</a>
  </div>
</footer>
</body>
</html>
"""
    (PUBLIC / filename).write_text(html_text, encoding="utf-8")


def generate_sitemap(posts: list, policy_files: list) -> None:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = [
        (f"{SITE_URL}/", today, "daily", "1.0"),
    ]
    for p in posts:
        urls.append((f"{SITE_URL}/posts/{p['id']}.html", p["date"], "weekly", "0.9"))
    for fn in policy_files:
        urls.append((f"{SITE_URL}/{fn}", today, "monthly", "0.5"))

    entries = "\n".join(
        f"""  <url>
    <loc>{esc(u)}</loc>
    <lastmod>{mod}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{prio}</priority>
  </url>"""
        for u, mod, freq, prio in urls
    )
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""
    (PUBLIC / "sitemap.xml").write_text(xml, encoding="utf-8")


def generate_rss(posts: list) -> None:
    now_rfc = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT")
    items = []
    for p in posts:
        link = f"{SITE_URL}/posts/{p['id']}.html"
        pub = datetime.strptime(p["date"], "%Y-%m-%d").strftime("%a, %d %b %Y 08:00:00 GMT")
        items.append(
            f"""    <item>
      <title>{esc(p['titleEn'])}</title>
      <link>{esc(link)}</link>
      <guid>{esc(link)}</guid>
      <pubDate>{pub}</pubDate>
      <description>{esc(p['excerptEn'])} — {esc(p['excerptUr'])}</description>
      <category>{esc(p['category'])}</category>
    </item>"""
        )
    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>{SITE_NAME} — Tech, AI Tools &amp; How-To Guides</title>
    <link>{SITE_URL}/</link>
    <description>Bilingual (English &amp; Urdu) tutorials on AI tools, smartphones, productivity, and online skills.</description>
    <lastBuildDate>{now_rfc}</lastBuildDate>
    <language>en</language>
{chr(10).join(items)}
  </channel>
</rss>
"""
    (PUBLIC / "feed.xml").write_text(rss, encoding="utf-8")


def generate_robots() -> None:
    text = f"""User-agent: *
Allow: /
Sitemap: {SITE_URL}/sitemap.xml
"""
    (PUBLIC / "robots.txt").write_text(text, encoding="utf-8")


def enhance_index_html(posts: list) -> None:
    idx_path = PUBLIC / "index.html"
    doc = idx_path.read_text(encoding="utf-8")

    # Skip if already enhanced cleanly
    tag_marker = "<!-- GOOGLE_TAG_START -->"
    if tag_marker in doc:
        doc = re.sub(r"<!-- GOOGLE_TAG_START -->[\s\S]*?<!-- GOOGLE_TAG_END -->\n?", "", doc)
    doc = doc.replace("<head>", "<head>\n" + GOOGLE_TAG_SNIPPET, 1)

    seo_marker = "<!-- SEO_META_START -->"
    if seo_marker in doc:
        doc = re.sub(r"<!-- SEO_META_START -->[\s\S]*?<!-- SEO_META_END -->\n?", "", doc)

    ld_site = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "url": f"{SITE_URL}/",
        "description": "Bilingual (English & Urdu) guides on AI tools, latest AI model updates, Android tips, productivity, and online skills.",
        "inLanguage": ["en", "ur"],
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{SITE_URL}/?q={{search_term_string}}",
            "query-input": "required name=search_term_string",
        },
    }
    seo_head = f"""  {seo_marker}
  <meta name="description" content="AI Guide PK — Practical bilingual (English &amp; Urdu) guides on AI tools, latest AI updates, smartphones, prompts, and online skills." />
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="{SITE_URL}/" />
  <link rel="alternate" type="application/rss+xml" title="{SITE_NAME} RSS Feed" href="{SITE_URL}/feed.xml" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{SITE_NAME}" />
  <meta property="og:title" content="{SITE_NAME} — Tech, AI Tools &amp; How-To Guides" />
  <meta property="og:description" content="Bilingual (English &amp; Urdu) tutorials, live AI Prompt Builder, AI Tools Finder, and 2027 tech updates." />
  <meta property="og:image" content="{SITE_URL}/images/ai.jpg" />
  <meta property="og:image:width" content="720" />
  <meta property="og:image:height" content="405" />
  <meta property="og:url" content="{SITE_URL}/" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{SITE_NAME} — Tech, AI Tools &amp; How-To Guides" />
  <meta name="twitter:description" content="Practical bilingual (English &amp; Urdu) guides on AI tools, smartphones, productivity, and online skills." />
  <meta name="twitter:image" content="{SITE_URL}/images/ai.jpg" />
  <script type="application/ld+json">{json.dumps(ld_site, ensure_ascii=False)}</script>
  <!-- SEO_META_END -->
"""
    doc = doc.replace("</title>", "</title>\n" + seo_head, 1)

    # Wire direct crawlable SEO links on article cards (replace date span with date + Full Page link)
    old_foot = """              <span>${esc(p.date)}</span>
              <div style="display:flex;gap:6px">"""
    new_foot = """              <a href="posts/${esc(p.id)}.html" style="color:var(--ac-1);font-weight:700" title="Open SEO Article Page">${esc(p.date)} ↗</a>
              <div style="display:flex;gap:6px">"""
    if old_foot in doc:
        doc = doc.replace(old_foot, new_foot, 1)

    # Wire Full Page & WhatsApp share button inside Reader Modal
    old_share = """<button type="button" class="action-ico" onclick="copyText('${esc(p.titleEn)} — AI Guide PK')">🔗 Share</button>"""
    new_share = f"""<a class="action-ico" href="posts/${{esc(p.id)}}.html" target="_blank" rel="noopener">↗ Full Page</a>
          <button type="button" class="action-ico" onclick="copyText('${{esc(p.titleEn)}} — {SITE_URL}/posts/${{esc(p.id)}}.html')">🔗 Copy URL</button>"""
    if old_share in doc:
        doc = doc.replace(old_share, new_share, 1)

    # Wire real AdSense-ready policy links in footer
    old_fl = """      <div class="foot-links">
        <button type="button" onclick="openInfo('about')" id="uiAbout">About</button>
        <button type="button" onclick="openInfo('privacy')" id="uiPrivacy">Privacy Policy</button>
        <button type="button" onclick="openInfo('contact')" id="uiContact">Contact</button>
        <button type="button" onclick="openEditor(null)" id="uiFootWrite">Write Guide</button>
        <button type="button" onclick="resetDemo()">Reset Demo</button>
      </div>"""
    new_fl = """      <div class="foot-links">
        <a href="about.html" id="uiAbout" style="font-weight:600">About</a>
        <a href="privacy.html" id="uiPrivacy" style="font-weight:600">Privacy Policy</a>
        <a href="terms.html" style="font-weight:600">Terms</a>
        <a href="contact.html" id="uiContact" style="font-weight:600">Contact</a>
        <a href="feed.xml" style="font-weight:600">RSS</a>
        <a href="sitemap.xml" style="font-weight:600">Sitemap</a>
        <button type="button" onclick="openEditor(null)" id="uiFootWrite">Write Guide</button>
        <button type="button" onclick="resetDemo()">Reset Demo</button>
      </div>"""
    if old_fl in doc:
        doc = doc.replace(old_fl, new_fl, 1)

    idx_path.write_text(doc, encoding="utf-8")


def main() -> None:
    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    posts = json.loads(POSTS_DATA.read_text(encoding="utf-8"))

    for i, post in enumerate(posts):
        generate_post_page(post, i, posts)

    policy_pages = [
        (
            "about.html",
            "About AI Guide PK",
            "AI Guide PK کے بارے میں",
            "Learn about AI Guide PK — our mission to make AI tools, tech tutorials, and productivity guides easy in both English and Urdu.",
            f"<p><strong>{SITE_NAME}</strong> is a bilingual (English &amp; Urdu) technology publication built for students, freelancers, and everyday learners across Pakistan and worldwide.</p>"
            "<p>Our mission is simple: translate fast-moving AI launches, smart workflows, and practical device troubleshooting into clear, step-by-step guides you can actually use today.</p>"
            "<div class='tip-box'>Every guide is reviewed for readability, practical prompts, and real-world accuracy before publication.</div>",
            f"<p class='ur'><strong>{SITE_NAME}</strong> ایک دو لسانی (انگریزی اور اردو) ٹیکنالوجی پلیٹ فارم ہے جو پاکستان اور دنیا بھر کے طلباء، فری لانسرز اور عام قارئین کے لیے بنایا گیا ہے۔</p>"
            "<p class='ur'>ہمارا مقصد تیز رفتاری سے آنے والے نئے AI ٹولز، ٹیک اپ ڈیٹس اور موبائل مسائل کے حل کو آسان، عملی اور مرحلہ وار گائیڈز کی صورت میں پیش کرنا ہے۔</p>"
            "<div class='tip-box ur'>ہر مضمون کو آسان زبان، عملی پرامپٹس اور مستند معلومات کے ساتھ شائع کیا جاتا ہے۔</div>",
        ),
        (
            "privacy.html",
            "Privacy Policy",
            "پرائیویسی پالیسی",
            f"Privacy policy for {SITE_NAME} detailing cookies, local browser storage, analytics, and advertising disclosures.",
            f"<p>Last updated: January 1, 2027.</p>"
            f"<p>At <strong>{SITE_NAME}</strong>, we respect your privacy. Interactive preferences (theme, language, saved guides, and draft posts) are stored locally in your browser via <code>localStorage</code>. Real reader comments and reactions on article pages are powered by <strong>Giscus</strong> via GitHub Discussions.</p>"
            "<h2>Cookies &amp; Advertising</h2>"
            "<p>When third-party analytics or advertising partners (such as Google AdSense) are enabled on the live domain, they may use cookies to serve relevant content and measure performance. You can manage or disable cookies anytime in your browser settings.</p>"
            f"<h2>Contact</h2><p>Questions about privacy? Email us at <strong>{SITE_EMAIL}</strong>.</p>",
            "<p class='ur'>آخری اپ ڈیٹ: یکم جنوری 2027۔</p>"
            f"<p class='ur'><strong>{SITE_NAME}</strong> پر آپ کی پرائیویسی کا پورا احترام کیا جاتا ہے۔ زبان، کلر تھیم اور محفوظ شدہ مضامین آپ کے اپنے براؤزر میں محفوظ رہتے ہیں۔ مضامین پر حقیقی کمنٹس اور ری ایکشنز <strong>Giscus (GitHub Discussions)</strong> کے ذریعے چلتے ہیں۔</p>"
            "<h2 class='ur'>کوکیز اور اشتہارات</h2>"
            "<p class='ur'>لائیو ڈومین پر Google Analytics یا Google AdSense شامل ہونے کی صورت میں معیاری کوکیز استعمال ہو سکتی ہیں، جنہیں آپ اپنے براؤزر کی سیٹنگز سے کسی بھی وقت کنٹرول یا بند کر سکتے ہیں۔</p>"
            f"<h2 class='ur'>رابطہ</h2><p class='ur'>کسی بھی سوال کے لیے رابطہ کریں: <strong dir='ltr'>{SITE_EMAIL}</strong></p>",
        ),
        (
            "terms.html",
            "Terms of Use",
            "استعمال کی شرائط",
            f"Terms of use and editorial disclaimer for {SITE_NAME}.",
            f"<p>Welcome to <strong>{SITE_NAME}</strong>. All tutorials, prompt templates, and guides on this website are provided for educational and informational purposes.</p>"
            "<h2>Accuracy &amp; Updates</h2>"
            "<p>AI tools, pricing tiers, and software menus change frequently. While we verify articles at publication, please double-check official vendor sites before making financial or technical decisions.</p>"
            "<h2>Content Usage</h2>"
            "<p>You are welcome to copy and customize any prompt templates shared on this site for personal or client projects. Please do not republish full articles verbatim without permission.</p>",
            f"<p class='ur'><strong>{SITE_NAME}</strong> پر خوش آمدید۔ اس ویب سائٹ پر موجود تمام ٹیوٹوریلز، پرامپٹس اور گائیڈز تعلیمی اور معلوماتی مقصد کے لیے ہیں۔</p>"
            "<h2 class='ur'>معلومات کی درستی</h2>"
            "<p class='ur'>AI ٹولز اور ان کی قیمتیں وقت کے ساتھ بدلتی رہتی ہیں، اس لیے کوئی بھی اہم یا مالی فیصلہ کرنے سے پہلے آفیشل ویب سائٹ ضرور چیک کریں۔</p>"
            "<h2 class='ur'>پرامپٹس کا استعمال</h2>"
            "<p class='ur'>آپ یہاں دیے گئے پرامپٹس ذاتی یا فری لانس کاموں کے لیے استعمال کر سکتے ہیں، البتہ پورے مضامین بغیر اجازت کاپی کر کے شائع کرنا ممنوع ہے۔</p>",
        ),
        (
            "contact.html",
            "Contact Us",
            "رابطہ کریں",
            f"Contact {SITE_NAME} for tutorial requests, feedback, corrections, or business collaborations.",
            f"<p>Have a question about an AI tool, spotted a correction, or want to request a tutorial in English or Urdu? We would love to hear from you.</p>"
            f"<div class='tip-box'><strong>Editorial Email:</strong> {SITE_EMAIL}<br/><strong>Response Time:</strong> Typically within 24–48 hours.</div>"
            "<p><em>Tip: Replace this placeholder email with your real Gmail/domain email before applying for Google AdSense.</em></p>",
            "<p class='ur'>اگر آپ کو کسی AI ٹول کے بارے میں سوال پوچھنا ہو، کسی مضمون میں تصحیح بتانی ہو، یا نیا گائیڈ لکھوانا ہو تو ہم سے ضرور رابطہ کریں۔</p>"
            f"<div class='tip-box ur'><strong>ای میل:</strong> <span dir='ltr'>{SITE_EMAIL}</span><br/><strong>جواب کا وقت:</strong> عموماً 24 سے 48 گھنٹوں میں۔</div>"
            "<p class='ur'><em>مشورہ: Google AdSense اپلائی کرنے سے پہلے یہاں اپنا اصل ای میل شامل کریں۔</em></p>",
        ),
    ]

    for fn, te, tu, d, be, bu in policy_pages:
        generate_policy_page(fn, te, tu, d, be, bu)

    policy_files = [p[0] for p in policy_pages]
    generate_sitemap(posts, policy_files)
    generate_rss(posts)
    generate_robots()
    enhance_index_html(posts)

    print(f"Generated {len(posts)} SEO post pages in {POSTS_DIR}")
    print(f"Generated {len(policy_files)} policy pages, sitemap.xml, feed.xml, robots.txt")
    print("Enhanced public/index.html with SEO meta tags & direct article links!")


if __name__ == "__main__":
    main()
