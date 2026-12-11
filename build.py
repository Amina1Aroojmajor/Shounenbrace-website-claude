#!/usr/bin/env python3
"""Static site builder for ShounenBrace.

Reads menu.json (navigation), data/site.json (copy) and data/products.json
(catalog) and writes plain HTML pages. Re-run after editing any of them:

    python3 build.py

Output pages: index.html, shop/, about/, faq/, contact/ (each as index.html).
"""
import json
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).parent
menu = json.loads((ROOT / "menu.json").read_text())
site = json.loads((ROOT / "data/site.json").read_text())
catalog = json.loads((ROOT / "data/products.json").read_text())["products"]
reviews = json.loads((ROOT / "data/reviews.json").read_text())

IG = site["instagram"]
BRAND = site["brand"]


def page_path(href):
    return "index.html" if href == "/" else href.strip("/") + "/index.html"


def rel(href, depth):
    return ("../" * depth) + page_path(href)


def badge(item):
    return '<span class="badge">Placeholder</span>' if item.get("placeholder") else ""


def text(item):
    return e(item["text"]) + (" " + badge(item) if item.get("placeholder") else "")


def icon_ig():
    return ('<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            'stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/>'
            '<circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>')


CURRENT = ' aria-current="page"'


def layout(title, desc, body, depth, current):
    nav = "".join(
        f'<li><a href="{rel(m["href"], depth)}"{CURRENT if m["href"] == current else ""}>{e(m["label"])}</a></li>'
        for m in menu["menu"]
    )
    cta = menu["cta"][0]
    a = "../" * depth
    full_title = BRAND if current == "/" else f"{title} | {BRAND}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#f3f0ea">
<link rel="icon" href="{a}assets/brand/logo-star.png" type="image/png">
<link rel="stylesheet" href="{a}assets/css/styles.css">
<script>document.documentElement.classList.add('js')</script>
<script src="{a}assets/js/main.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap bar">
    <a class="brand" href="{rel('/', depth)}" aria-label="{e(BRAND)} home"><span class="logo-badge sm"><img class="star" src="{a}assets/brand/logo-star.png" alt="" width="24" height="24"><img class="ring" src="{a}assets/brand/bracelet-ring.png" alt="" width="52" height="52"></span><span class="brand-name">Shounen<b>Brace</b></span></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav"><span class="sr">Menu</span><i></i><i></i><i></i></button>
    <nav id="nav" class="nav" aria-label="Primary">
      <ul>{nav}</ul>
      <a class="btn btn-sm" href="{e(cta['href'])}" target="_blank" rel="noopener noreferrer">{icon_ig()}{e(cta['label'])}</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap foot">
    <div>
      <p class="brand-name big">Shounen<b>Brace</b></p>
      <p class="muted">{e(site['handle'])} on Instagram</p>
    </div>
    <ul class="foot-links">{nav}</ul>
    <a class="btn btn-ghost" href="{e(IG)}" target="_blank" rel="noopener noreferrer">{icon_ig()}{e(site['handle'])}</a>
  </div>
</footer>
</body>
</html>
"""


def page_head(eyebrow, title, lead=""):
    return f"""<section class="page-head">
  <div class="wrap">
    <p class="eyebrow">{e(eyebrow)}</p>
    <h1 class="display">{e(title)}</h1>
    {f'<p class="lead">{lead}</p>' if lead else ''}
  </div>
</section>"""


def product_card(p, i):
    if p.get("images"):
        n = len(p["images"])
        slides = "".join(
            f'<div class="slide" role="group" aria-roledescription="slide" aria-label="{k+1} of {n}">'
            f'<img class="bgimg" src="../{e(im["src"])}" alt="" aria-hidden="true" loading="lazy">'
            f'<img src="../{e(im["src"])}" alt="{e(im.get("alt",""))}" loading="lazy" width="640" height="640"></div>'
            for k, im in enumerate(p["images"]))
        dots = "".join(f'<button type="button" class="dot" aria-label="Show photo {k+1}"></button>' for k in range(n))
        media = (f'<div class="carousel" role="region" aria-roledescription="carousel" aria-label="{e(p["name"])} photos">'
                 f'<div class="track" tabindex="0">{slides}</div>'
                 '<button type="button" class="nav-btn prev" aria-label="Previous photo">&#8249;</button>'
                 '<button type="button" class="nav-btn next" aria-label="Next photo">&#8250;</button>'
                 f'<div class="dots">{dots}</div>'
                 '<button type="button" class="pause" aria-label="Pause automatic sliding" aria-pressed="false">&#10074;&#10074;</button></div>')
    elif p.get("image"):
        media = f'<img src="../{e(p["image"])}" alt="{e(p.get("alt",""))}" loading="lazy" width="640" height="640">'
    else:
        media = '<div class="ph-media" role="img" aria-label="Photo placeholder"><span>Photo coming soon</span></div>'
    return f"""<article class="card reveal" data-category="{e(p['category'])}" style="--d:{i*70}ms">
  <span class="burst" aria-hidden="true"><i class="st k" style="left:-2%;top:10%;--z:9px;--bd:0s"></i><i class="st g" style="left:102%;top:18%;--z:7px;--bd:0.05s"></i><i class="st k" style="left:99%;top:58%;--z:10px;--bd:0.1s"></i><i class="st g" style="left:-3%;top:66%;--z:8px;--bd:0.15s"></i><i class="st k" style="left:18%;top:101%;--z:8px;--bd:0.2s"></i><i class="st g" style="left:84%;top:102%;--z:6px;--bd:0.08s"></i><i class="st k" style="left:52%;top:-2%;--z:7px;--bd:0.12s"></i></span>
  <div class="card-media">{media}{badge(p)}</div>
  <div class="card-body">
    <h3>{e(p['name'])}</h3>
    <p class="muted">{e(p['description'])}</p>
    <div class="card-foot"><a class="btn btn-sm btn-ghost" href="{e(IG)}" target="_blank" rel="noopener noreferrer">Enquire on Instagram</a></div>
  </div>
</article>"""


def reviews_tile(depth):
    pre = "../" * depth
    cells = ""
    pending = False
    for i, r in enumerate(reviews["reviews"][:4]):
        if r.get("image"):
            src = pre + r["image"]
            inner = (f'<button type="button" class="rv-open" data-full="{e(src)}" data-alt="{e(r.get("alt",""))}" '
                     f'aria-label="View review {i+1} full size"><img src="{e(src)}" alt="{e(r.get("alt",""))}" loading="lazy"></button>')
        elif r.get("text"):
            who = f'<cite>{e(r["name"])}</cite>' if r.get("name") else ""
            inner = f'<blockquote><p>{e(r["text"])}</p>{who}</blockquote>'
        else:
            pending = True
            inner = '<span class="rv-empty">Review to be added</span>'
        cells += f'<li class="rv rv{i+1}">{inner}</li>'
    flag = '<span class="badge">Placeholder</span>' if pending else ""
    return f"""<aside class="reviews reveal" style="--d:210ms" aria-label="Customer reviews">
  <div class="rv-head"><h3>{e(reviews['title'])}</h3>{flag}</div>
  <ul class="rv-grid">{cells}</ul>
  <a class="rv-link" href="{e(reviews['link'])}" target="_blank" rel="noopener noreferrer">More on Instagram &rarr;</a>
  <dialog class="lightbox" aria-label="Review, full view">
    <button type="button" class="lb-close" aria-label="Close">&times;</button>
    <button type="button" class="lb-nav lb-prev" aria-label="Previous review">&#8249;</button>
    <figure><img alt=""><figcaption class="sr"></figcaption></figure>
    <button type="button" class="lb-nav lb-next" aria-label="Next review">&#8250;</button>
  </dialog>
</aside>"""


def build_home():
    t1, t2 = site["heroTitle"]
    featured = [product_card(p, i).replace('src="../', 'src="') for i, p in enumerate(catalog)]
    body = f"""<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-art">
      <span class="orbit" aria-hidden="true"><i class="st k" style="left:8%;top:30%;--z:14px"></i><i class="st g" style="left:22%;top:88%;--z:10px"></i><i class="st k" style="left:50%;top:100%;--z:16px"></i><i class="st g" style="left:78%;top:92%;--z:9px"></i><i class="st k" style="left:92%;top:58%;--z:13px"></i><i class="st g" style="left:70%;top:8%;--z:10px"></i></span><span class="sparks" aria-hidden="true"><i class="st tw g" style="left:-6%;top:12%;--z:12px;animation-delay:0s"></i><i class="st tw k" style="left:104%;top:26%;--z:9px;animation-delay:1.2s"></i><i class="st tw k" style="left:-4%;top:74%;--z:9px;animation-delay:2.1s"></i><i class="st tw g" style="left:100%;top:90%;--z:12px;animation-delay:0.6s"></i></span><span class="logo-badge lg"><img class="star" src="assets/brand/logo-star.png" alt="ShounenBrace logo: a monochrome star with the letters SB, circled by a beaded bracelet" width="400" height="392"><img class="ring" src="assets/brand/bracelet-ring.png" alt="" width="590" height="590"></span>
    </div>
    <div class="hero-copy">
      <p class="eyebrow">{e(site['heroEyebrow'])}</p>
      <h1 class="display hero-title"><span>{e(t1)}</span><span class="accent">{e(t2)}</span></h1>
      <p class="lead">{text(site['heroLead'])}</p>
      <div class="actions">
        <a class="btn" href="{rel('/shop', 0)}">Browse the shop</a>
        <a class="btn btn-ghost" href="{e(IG)}" target="_blank" rel="noopener noreferrer">{icon_ig()}Follow on Instagram</a>
      </div>
    </div>
  </div>
</section>

<section class="section business">
  <div class="wrap biz-grid">
    <div class="reveal">
      <p class="eyebrow">{e(site['business']['eyebrow'])}</p>
      <h2 class="display">{e(site['business']['title'])}</h2>
      {''.join(f'<p class="lead">{e(t)}</p>' for t in site['business']['paragraphs'])}
      <p><a class="btn" href="{e(IG)}" target="_blank" rel="noopener noreferrer">{icon_ig()}DM to order</a></p>
    </div>
    <ul class="points">{''.join(f'<li class="reveal" style="--d:{i*80}ms"><h3>{e(x["title"])}</h3><p class="muted">{e(x["text"])}</p></li>' for i,x in enumerate(site['business']['points']))}</ul>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head reveal">
      <p class="eyebrow">Creations</p>
      <h2 class="display">The <span class="accent">creations</span></h2>
      <p class="muted">A few examples of the handmade beadwork, taken from the ShounenBrace Instagram. Send a message there to order.</p>
    </div>
    <div class="grid">{"".join(featured)}</div>
    <p class="center"><a class="btn btn-ghost" href="{rel('/shop', 0)}">View all</a></p>
  </div>
</section>

<section class="section reviews-section">
  <div class="wrap">{reviews_tile(0)}</div>
</section>

<section class="section cta-band">
  <div class="wrap center reveal">
    <h2 class="display">{e(site['intro']['title'])}</h2>
    <p class="lead">{e(site['intro']['text'])}</p>
    <a class="btn" href="{e(IG)}" target="_blank" rel="noopener noreferrer">{icon_ig()}Follow {e(site['handle'])}</a>
  </div>
</section>"""
    return layout("Home", "ShounenBrace storefront. Follow @shounenbrace on Instagram for updates.", body, 0, "/")


def build_shop():
    cats = sorted({p["category"] for p in catalog})
    filt = ""
    if len(cats) > 1:
        chips = '<button class="chip" aria-pressed="true" data-filter="all">All</button>' + "".join(
            f'<button class="chip" aria-pressed="false" data-filter="{e(c)}">{e(c)}</button>' for c in cats)
        filt = f'<div class="chips" role="group" aria-label="Filter by category">{chips}</div>'
    cards = [product_card(p, i) for i, p in enumerate(catalog)]
    body = page_head("Shop", "Creations",
                     "Examples of the beadwork from Instagram. To order or ask about custom pieces, send a DM.") + f"""
<section class="section"><div class="wrap">
  <div class="notice" role="note"><strong>For the owner:</strong> edit <code>data/products.json</code> and run <code>python3 build.py</code>. Delete the placeholder entries when real ones are added.</div>
  {filt}
  <div class="grid" id="grid">{"".join(cards)}</div>
  <p id="empty" class="muted center" hidden>No items in this category.</p>
</div></section>
<section class="section reviews-section"><div class="wrap">{reviews_tile(1)}</div></section>"""
    return layout("Shop", "Browse ShounenBrace offerings.", body, 1, "/shop")


def build_about():
    paras = "".join(f"<p>{text(p)}</p>" for p in site["about"]["paragraphs"])
    body = page_head("About", site["about"]["title"]) + f"""
<section class="section"><div class="wrap narrow prose reveal">
  {paras}
  <p>See the latest work on <a href="{e(IG)}" target="_blank" rel="noopener noreferrer">Instagram</a>.</p>
</div></section>"""
    return layout("About", "About ShounenBrace.", body, 1, "/about")


def build_faq():
    items = "".join(
        f'<details class="reveal"><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>'
        for f in site["faq"])
    body = page_head("FAQ", "Frequently asked questions",
                     "Ordering, payment, delivery and how to get in touch.") + f"""
<section class="section"><div class="wrap narrow faq">{items}</div></section>"""
    return layout("FAQ", "ShounenBrace frequently asked questions.", body, 1, "/faq")


def build_contact():
    c = site["contact"]
    rows = ""
    for ch in c["channels"]:
        val = (f'<a href="{e(ch["href"])}" target="_blank" rel="noopener noreferrer">{e(ch["value"])}</a>'
               if ch.get("href") else f'{e(ch["value"])} <span class="badge">Pending</span>')
        rows += f"<div class='row'><dt>{e(ch['label'])}</dt><dd>{val}</dd></div>"
    body = page_head("Contact", "Get in touch", e(c["intro"])) + f"""
<section class="section"><div class="wrap narrow">
  <dl class="contact reveal">{rows}</dl>
  <p class="center"><a class="btn" href="{e(IG)}" target="_blank" rel="noopener noreferrer">{icon_ig()}Message on Instagram</a></p>
</div></section>"""
    return layout("Contact", "Contact ShounenBrace.", body, 1, "/contact")


builders = {"/": build_home, "/shop": build_shop, "/about": build_about, "/faq": build_faq, "/contact": build_contact}
for m in menu["menu"]:
    out = ROOT / page_path(m["href"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(builders[m["href"]]())
    print("wrote", out.relative_to(ROOT))
