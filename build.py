#!/usr/bin/env python3
"""filmichistory sitesini oluşturur.

Kullanım:
  python3 build.py          # yalnızca tarihi gelmiş yazılar (canlı site için)
  python3 build.py --all    # gelecek tarihli yazılar dahil (önizleme için)

Yeni yazı: content/posts/ içine bir .md dosyası ekle (üstteki --- bloğuyla).
Tarihte bugün notları: content/tarihte-bugun.json
Çıktı: docs/ klasörü (GitHub Pages buradan yayınlar).
"""
import json, re, shutil, sys, datetime as dt
from html import escape
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
CFG = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
SHOW_ALL = "--all" in sys.argv
TODAY = dt.date.today()

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
CATS = {c["slug"]: c for c in CFG["categories"]}


def tr_date(d):
    return f"{d.day} {AYLAR[d.month - 1]} {d.year}"


def parse_md(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    meta["slug"] = path.stem
    meta["date"] = dt.date.fromisoformat(meta["date"])
    meta["html"] = markdown.markdown(m.group(2), extensions=["extra"])
    return meta


def visible(d):
    return SHOW_ALL or d <= TODAY


# ---------- içerik ----------
posts = [p for p in (parse_md(f) for f in sorted((ROOT / "content/posts").glob("*.md")))
         if visible(p["date"]) and p.get("draft", "").lower() != "true"]
posts.sort(key=lambda p: p["date"], reverse=True)

days = json.loads((ROOT / "content/tarihte-bugun.json").read_text(encoding="utf-8"))
for d in days:
    d["date"] = dt.date.fromisoformat(d["date"])
days = [d for d in days if visible(d["date"])]
days.sort(key=lambda d: d["date"], reverse=True)


# ---------- parçalar ----------
def rel(depth):
    return "../" * depth


def header(r, current=""):
    links = "".join(
        f'<a href="{r}kategori/{c["slug"]}.html"{" aria-current=page" if current == c["slug"] else ""}>{escape(c["name"])}</a>'
        for c in CFG["categories"])
    return f'''<header class="top"><div class="wrap">
<a class="brand" href="{r}index.html" aria-label="filmichistory ana sayfa"><span class="mark" aria-hidden="true"></span><b>filmichistory</b></a>
<nav class="nav" aria-label="Kategoriler">{links}<a href="{r}hakkinda.html"{" aria-current=page" if current == "hakkinda" else ""}>Hakkında</a><a class="btn solid" href="{r}bulten.html">Abone ol</a></nav>
</div></header>'''


def news_band():
    kit = CFG.get("kit_form_id")
    action = f' action="https://app.kit.com/forms/{kit}/subscriptions" method="post"' if kit else ""
    return f'''<section class="news dots" id="bulten"><div class="wrap">
<div><h2>Haftanın sinema bülteni</h2><p>Her hafta sinema dünyasından haberler ve sinema tarihinden bir hikâye, doğrudan e-postana.</p></div>
<div><form class="sub"{action} data-kit="{kit or ""}">
<label class="label" for="em" style="position:absolute;left:-9999px">E-posta adresin</label>
<input id="em" type="email" name="email_address" placeholder="E-posta adresin" required autocomplete="email">
<button type="submit">Abone ol</button></form>
<p class="sub-msg" role="status"></p></div>
</div></section>'''


def footer(r):
    links = "".join(f'<a href="{r}kategori/{c["slug"]}.html">{escape(c["name"])}</a>' for c in CFG["categories"])
    return f'''<footer><div class="wrap"><p>Biraz sinema, biraz tarih. © {TODAY.year} filmichistory</p>
<nav>{links}<a href="{CFG["instagram"]}">Instagram</a></nav></div></footer>'''


SCRIPT = '''<script>{const f=document.querySelector('.sub');if(f){const m=f.nextElementSibling;f.addEventListener('submit',e=>{if(!f.dataset.kit){e.preventDefault();m.textContent='Teşekkürler! Bülten çok yakında başlıyor.';return}if(window.self!==window.top){e.preventDefault();m.textContent='Bu bir önizleme: abonelik canlı sitede çalışacak.';return}m.textContent='Kaydediliyor…'})}}</script>'''


def page(title, body, depth=0, desc=None, current="", band=True):
    r = rel(depth)
    desc = desc or CFG["description"]
    full = title if title == CFG["name"] else f"{title} · {CFG['name']}"
    return f'''<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(full)}</title>
<meta name="claude:search" content="filmichistory adlı Türkçe sinema tarihi blogu ve haftalık bülten sitesi. Ziyaretçiler sinema tarihi yazılarını, tarihte bugün notlarını ve kategorileri okuyor, e-postayla bültene abone olabiliyor. Pembe zemin üzerinde lacivert, baskı dokulu, dergi havasında bir tasarım.">
<meta name="description" content="{escape(desc)}">
<meta property="og:title" content="{escape(full)}"><meta property="og:description" content="{escape(desc)}">
<meta property="og:image" content="{r}static/img/logo-square.jpg">
<link rel="icon" href="{r}static/img/apple-touch-icon.png"><link rel="apple-touch-icon" href="{r}static/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=Oswald:wght@500;700&family=Playfair+Display:ital,wght@0,700;1,700&display=swap">
<link rel="stylesheet" href="{r}static/style.css">
</head><body>
{header(r, current)}
<main>{body}</main>
{news_band() if band else ""}
{footer(r)}
{SCRIPT}
</body></html>'''


def card(p, r):
    cat = CATS[p["category"]]["name"]
    return f'''<a class="card" href="{r}yazi/{p["slug"]}.html"><img src="{r}static/img/{p["cover"]}" alt="" loading="lazy">
<span class="meta">{escape(cat)} · {tr_date(p["date"])}</span><h3>{escape(p["title"])}</h3><p>{escape(p["excerpt"])}</p></a>'''


def day_card(d, r):
    return f'''<a class="day" href="{r}yazi/{d["slug"]}.html"><img src="{r}static/img/{d["image"]}" alt="" loading="lazy">
<div><span class="n">{d["date"].day}</span> <span class="m">{AYLAR[d["date"].month - 1]} {d["year"]}</span><h3>{escape(d["title"])}</h3></div></a>'''


def empty(cat):
    return f'<div class="empty">{escape(cat["empty"])} İlk yazılar geldiğinde bülten aboneleri haberdar olacak.</div>'


# ---------- çıktı ----------
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "yazi").mkdir(parents=True)
(OUT / "kategori").mkdir()
shutil.copytree(ROOT / "static", OUT / "static")
(OUT / ".nojekyll").write_text("")
if CFG.get("domain"):
    (OUT / "CNAME").write_text(CFG["domain"] + "\n")

# ana sayfa
feat = posts[0] if posts else None
rest = posts[1:7]
hero = ""
if feat:
    hero = f'''<section class="hero dots"><div class="wrap">
<figure><img src="static/img/{feat["cover"]}" alt="{escape(feat.get("cover_caption", ""))}"></figure>
<div><span class="label">{escape(CATS[feat["category"]]["name"])} · {tr_date(feat["date"])}</span>
<h1>{escape(feat["title"])}</h1><p>{escape(feat["excerpt"])}</p>
<a class="btn solid" href="yazi/{feat["slug"]}.html">Okumaya devam et</a></div></div></section>'''
strip = ""
if days:
    strip = f'''<section class="block"><div class="wrap"><div class="head"><h2>Tarihte bugün</h2><a href="kategori/tarihte-bugun.html">Tümü</a></div>
<div class="strip">{"".join(day_card(d, "") for d in days[:7])}</div></div></section>'''
latest = ""
if rest:
    latest = f'''<section class="block"><div class="wrap"><div class="head"><h2>Son yazılar</h2><a href="kategori/sinema-tarihi.html">Tümü</a></div>
<div class="grid">{"".join(card(p, "") for p in rest)}</div></div></section>'''
(OUT / "index.html").write_text(page(CFG["name"], hero + strip + latest), encoding="utf-8")

# yazılar
for p in posts:
    cat = CATS[p["category"]]
    more = [q for q in posts if q["slug"] != p["slug"]][:3]
    body = f'''<article class="article">
<a class="label" href="../kategori/{cat["slug"]}.html">{escape(cat["name"])}</a> <span class="meta">· {tr_date(p["date"])}</span>
<h1>{escape(p["title"])}</h1>
<figure><img src="../static/img/{p["cover"]}" alt="{escape(p.get("cover_caption", ""))}"><figcaption>{escape(p.get("cover_caption", ""))}</figcaption></figure>
{p["html"]}
<p class="sign">@filmichistory</p>
{f'<p class="source">Kaynak: <a href="{escape(p["source"])}">{escape(p["source"])}</a></p>' if p.get("source") else ""}
</article>'''
    if more:
        body += f'''<section class="block" style="border-top:2px solid var(--ink)"><div class="wrap"><div class="head"><h2>Okumaya devam</h2></div>
<div class="grid">{"".join(card(q, "../") for q in more)}</div></div></section>'''
    (OUT / "yazi" / f'{p["slug"]}.html').write_text(page(p["title"], body, 1, p["excerpt"], cat["slug"]), encoding="utf-8")

for d in days:
    rel_post = next((q for q in posts if q["slug"] == d.get("related")), None)
    extra = f'<p><a class="btn" href="{rel_post["slug"]}.html">Hikâyenin tamamı: {escape(rel_post["title"])}</a></p>' if rel_post else ""
    body = f'''<article class="article">
<a class="label" href="../kategori/tarihte-bugun.html">Tarihte bugün</a> <span class="meta">· {d["day"]} {d["year"]}</span>
<h1>{escape(d["title"])}</h1>
<figure><img src="../static/img/{d["image"]}" alt="{escape(d["caption"])}"><figcaption>{escape(d["caption"])}</figcaption></figure>
<p class="lead">{escape(d["text"])}</p>{extra}
<p class="source">Kaynak: <a href="{escape(d["source"])}">{escape(d["source"])}</a></p>
</article>'''
    (OUT / "yazi" / f'{d["slug"]}.html').write_text(page(d["title"], body, 1, d["text"], "tarihte-bugun"), encoding="utf-8")

# kategoriler
for c in CFG["categories"]:
    if c["slug"] == "tarihte-bugun":
        inner = f'<div class="grid">{"".join(day_card(d, "../") for d in days)}</div>' if days else empty(c)
    else:
        items = [p for p in posts if p["category"] == c["slug"]]
        inner = f'<div class="grid">{"".join(card(p, "../") for p in items)}</div>' if items else empty(c)
    body = f'''<section class="page-head dots"><div class="wrap"><span class="label">Kategori</span><h1>{escape(c["name"])}</h1><p>{escape(c["intro"])}</p></div></section>
<section class="list"><div class="wrap">{inner}</div></section>'''
    (OUT / "kategori" / f'{c["slug"]}.html').write_text(page(c["name"], body, 1, c["intro"], c["slug"]), encoding="utf-8")

# hakkında ve bülten
about = f'''<section class="page-head dots"><div class="wrap"><span class="label">Hakkında</span><h1>Biraz sinema, biraz tarih.</h1>
<p>{escape(CFG["about"])}</p></div></section>
<section class="list"><div class="wrap"><div class="grid">{"".join(f'<a class="card" href="kategori/{c["slug"]}.html"><span class="meta">Kategori</span><h3>{escape(c["name"])}</h3><p>{escape(c["intro"])}</p></a>' for c in CFG["categories"])}</div>
<p style="margin-top:36px"><a class="btn" href="{CFG["instagram"]}">Instagram'da @filmichistory</a></p></div></section>'''
(OUT / "hakkinda.html").write_text(page("Hakkında", about, 0, current="hakkinda"), encoding="utf-8")

bulten = '''<section class="page-head dots"><div class="wrap"><span class="label">Bülten</span><h1>Her hafta, bir avuç sinema.</h1>
<p>Haftanın sinema haberlerinden bir derleme ve sinema tarihinden bir hikâye. Haftada bir e-posta, istediğin an tek tıkla ayrılabilirsin.</p></div></section>'''
(OUT / "bulten.html").write_text(page("Bülten", bulten, 0), encoding="utf-8")

tesekkur = '''<section class="page-head dots"><div class="wrap"><span class="label">Bülten</span><h1>Neredeyse tamam!</h1>
<p>E-postana bir onay bağlantısı gönderdik. Ona tıkladığında aboneliğin başlıyor, ilk bülten haftaya kutunda. Gelen kutunda göremezsen gereksiz klasörüne de bir bak.</p>
<p style="margin-top:26px"><a class="btn solid" href="index.html">Ana sayfaya dön</a></p></div></section>'''
(OUT / "tesekkurler.html").write_text(page("Teşekkürler", tesekkur, 0, band=False), encoding="utf-8")

onay = '''<section class="page-head dots"><div class="wrap"><span class="label">Bülten</span><h1>Hoş geldin!</h1>
<p>Aboneliğin onaylandı. Her cuma sabahı sinema dünyasından haberler ve sinema tarihinden bir hikâye kutunda olacak. İlk bülteni beklerken arşivden bir yazıyla başlamaya ne dersin?</p>
<p style="margin-top:26px"><a class="btn solid" href="kategori/sinema-tarihi.html">Sinema tarihi yazıları</a></p></div></section>'''
(OUT / "onaylandi.html").write_text(page("Abonelik onaylandı", onay, 0, band=False), encoding="utf-8")

print(f"{len(posts)} yazı, {len(days)} tarihte bugün notu → {OUT}")
