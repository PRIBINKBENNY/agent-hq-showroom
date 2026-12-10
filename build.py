"""
Build the Everwake showroom from one template and one content file.

  template.html   structure, style and the 3D scene, with <!--@MARKERS--> where copy goes
  content.json    every word on the page: hero, cards, the brief, FAQ, chat, labels, JSON-LD facts
  seo.json        site settings: canonical URL (when there is a domain), contact links

Outputs
  src/page.html   the artifact version (asset paths "assets/")
  index.html      the served page with a full SEO head (asset paths "/showroom/assets/")
  sitemap.xml     only when seo.json has a site_url

Usage:  python build.py
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT / "content.json").read_text())
SEO = json.loads((ROOT / "seo.json").read_text())
TEMPLATE = (ROOT / "template.html").read_text()
ROMAN = ["i", "ii", "iii", "iv", "v", "vi"]


def esc(s: str) -> str:
    return html.escape(str(s or ""), quote=True)


def em(s: str) -> str:
    """'*phrase*' becomes <em>phrase</em>; everything else is escaped."""
    parts = re.split(r"\*(.+?)\*", str(s or ""))
    return "".join(f"<em>{esc(p)}</em>" if i % 2 else esc(p) for i, p in enumerate(parts))


def plain(s: str) -> str:
    return re.sub(r"\*(.+?)\*", r"\1", str(s or ""))


def link(l: dict, cls: str = "") -> str:
    if not l or not l.get("url") or not l.get("text"):
        return ""
    ext = l["url"].startswith("http")
    return f'<a{(" class=" + chr(34) + cls + chr(34)) if cls else ""} href="{esc(l["url"])}"{" target=" + chr(34) + "_blank" + chr(34) + " rel=" + chr(34) + "noopener" + chr(34) if ext else ""}>{esc(l["text"])}</a>'


def items(lst: list) -> str:
    if not lst:
        return ""
    out = []
    for i, it in enumerate(lst):
        badge = f' <span class="price">{esc(it["badge"])}</span>' if it.get("badge") else ""
        lk = f" {link(it.get('link'))}" if (it.get("link") or {}).get("url") else ""
        out.append(f'<li><i>{ROMAN[i]}</i><span><b>{esc(it["label"])}</b> {esc(it["text"])}{badge}{lk}</span></li>')
    return "<ul>" + "".join(out) + "</ul>"


def button(label: str, prefill: str = "", primary: bool = False, extra: str = "") -> str:
    if not label:
        return ""
    return f'<button class="btn{" primary" if primary else ""}" type="button" data-desk="{esc(prefill)}"{extra}>{esc(label)}</button>'


def render_hero() -> str:
    h = C["hero"]
    nums = "".join(f"<div><b>{esc(n)}</b><span>{esc(lbl)}</span></div>" for n, lbl in C["stats"])
    return f"""  <section class="hero" data-stop="0" aria-labelledby="h-top">
    <div class="eyebrow">{esc(h["eyebrow"])}</div>
    <h1 id="h-top">{em(h["h1"])}</h1>
    <p>{esc(h["paragraph"])}</p>
    <p class="product">{esc(h["product_line"])}</p>
    <div class="row">{button(h["cta_primary"], h.get("cta_primary_prefill", ""), True)}<button class="btn" type="button" data-go="2">{esc(h["cta_secondary"])}</button></div>
    <div class="nums">{nums}</div>
  </section>"""


def render_gallery() -> str:
    g = C["gallery"]
    return (f'<div class="gallery">'
            f'<button type="button" data-img="assets/ea-desktop.jpg" data-cap="{esc(g["caption_desktop"])}" data-alt="{esc(g["alt_desktop"])}"><img src="assets/ea-desktop.jpg" alt="{esc(g["alt_desktop"])}" loading="lazy" width="1600" height="1000"><span>{esc(g["badge_desktop"])}</span></button>'
            f'<button type="button" data-img="assets/ea-phone.jpg" data-cap="{esc(g["caption_phone"])}" data-alt="{esc(g["alt_phone"])}"><img src="assets/ea-phone.jpg" alt="{esc(g["alt_phone"])}" loading="lazy" width="585" height="1266"><span>{esc(g["badge_phone"])}</span></button>'
            f"</div>")


def render_card(i: int, c: dict) -> str:
    cid = c["id"]
    body = [f'<div class="eyebrow">{esc(c["eyebrow"])}</div>', f'<h2 id="h-{cid}">{em(c["h2"])}</h2>']
    if cid == "studio":
        body.append(render_gallery())
        body.append(f'<button class="btn quiet demo-btn" type="button">{esc(C["gallery"].get("phone_button", "View the product demo"))}</button>')
    if c.get("paragraph"):
        body.append(f"<p>{esc(c['paragraph'])}</p>")
    if cid == "how" and c.get("timeline"):
        body.append('<div class="timeline">' + "".join(f"<div><b>{esc(t['when'])}</b>{esc(t['text'])}</div>" for t in c["timeline"]) + "</div>")
    body.append(items(c.get("items")))
    if cid == "reception":
        L = SEO["links"]
        body.append(f'<div class="clinks"><a href="mailto:{esc(L["email"])}">{esc(L["email"])}</a>{link({"text": "LinkedIn", "url": L["linkedin"]})}{link({"text": "GitHub", "url": L["github"]})}</div>')
        body.append(f'<div class="row">{button(c.get("cta"), c.get("cta_prefill", ""), True)}<button class="btn" type="button" data-copy="{esc(L["email"])}">Copy email</button></div>')
        if c.get("extra_line"):
            body.append(f'<div class="recruit"><span>{esc(c["extra_line"])}</span>{button(c.get("extra_cta"), c.get("extra_prefill", ""), False, " data-quiet")}</div>'.replace('class="btn" type="button" data-desk', 'class="btn quiet" type="button" data-desk'))
    elif c.get("cta"):
        body.append(f'<div class="row">{button(c["cta"], c.get("cta_prefill", ""), cid == "studio")}</div>')
    ident = ' id="doors"' if cid == "reception" else ""
    return f'  <section class="card" data-stop="{i + 1}" aria-labelledby="h-{cid}"{ident}>\n    ' + "\n    ".join(b for b in body if b) + "\n  </section>"


TOC_NAMES = [("servic", "Services"), ("pric", "Pricing"), ("process", "How it works"), ("how", "How it works"), ("data", "Your data"), ("secur", "Approvals and security"),
             ("approv", "Approvals and security"), ("robot", "Robotics Lab"), ("about", "About"), ("pribin", "About"), ("hir", "Hiring"), ("contact", "Contact")]


def toc_name(sid: str, h3: str) -> str:
    for k, v in TOC_NAMES:
        if k in sid.lower():
            return v
    return " ".join(plain(h3).split()[:3])


def render_brief() -> str:
    b = C["brief"]; L = SEO["links"]
    secs = [s for s in b["sections"]]
    contact = [s for s in secs if "contact" in s["id"].lower()]
    body_secs = [s for s in secs if s not in contact]
    def sec(s: dict) -> str:
        out = [f'<section class="b-sec" id="{esc(s["id"])}" aria-labelledby="h3-{esc(s["id"])}"><h3 id="h3-{esc(s["id"])}">{esc(plain(s["h3"]))}</h3>']
        out += [f"<p>{esc(p)}</p>" for p in s.get("paragraphs", []) if p]
        if s.get("bullets"):
            out.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in s["bullets"]) + "</ul>")
        lks = [link(l) for l in s.get("links", []) if l.get("url")]
        if "contact" in s["id"].lower():
            out.append(f'<div class="b-cta">{button(C["nav"]["primary_button"], "", True)}<button class="btn" type="button" data-copy="{esc(L["email"])}">Copy email</button></div>')
        if lks:
            out.append('<div class="b-links">' + "".join(lks) + "</div>")
        return "".join(out) + "</section>"
    faq = ('<section class="b-sec faq" id="questions" aria-labelledby="h3-questions"><h3 id="h3-questions">' + esc(C.get("faq_heading", "Questions")) + "</h3>"
           + "".join(f"<details><summary>{esc(q['q'])}</summary><p>{esc(q['a'])}</p></details>" for q in C["faq"]) + "</section>")
    toc_items = [(s["id"], toc_name(s["id"], s["h3"])) for s in body_secs] + [("questions", "Questions")] + [(s["id"], "Contact") for s in contact]
    seen, toc = set(), []
    for sid, name in toc_items:
        if name in seen:
            continue
        seen.add(name); toc.append(f'<li><a href="#{esc(sid)}">{esc(name)}</a></li>')
    f = C["footer"]
    foot = (f'<footer class="b-foot"><p class="id">{esc(f["identity_line"])}</p>'
            f'<p class="links"><a href="mailto:{esc(L["email"])}">{esc(L["email"])}</a>{link({"text": "LinkedIn", "url": L["linkedin"]})}{link({"text": "GitHub", "url": L["github"]})}</p>'
            + (f'<p>{esc(f["note"])}</p>' if f.get("note") else "") + f'<p>© {esc(SEO.get("year", "2026"))} Everwake</p></footer>')
    return (f'<div class="b-wrap">\n<header class="b-head" aria-labelledby="h-brief"><div class="eyebrow">{esc(b["kicker"])}</div><h2 id="h-brief">{em(b["h2"])}</h2><p class="lead">{esc(b["intro"])}</p>'
            f'<nav aria-label="On this page"><ul class="b-toc">{"".join(toc)}</ul></nav></header>\n'
            + "\n".join(sec(s) for s in body_secs) + "\n" + faq + "\n" + "\n".join(sec(s) for s in contact) + "\n" + foot + "\n</div>")


def copy_js(desk: str) -> str:
    ch = C["chat"]
    data = {"steps": C["steps"], "labels": C["scene_labels"], "feed": C.get("feed", []), "facts": C.get("facts", []), "email": SEO["links"]["email"], "desk": desk,
            "chat": {"greeting": ch["greeting"], "offline_note": ch["offline_note"], "preview_handoff": ch["preview_handoff"], "fallback": ch.get("fallback", "")}}
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def render_body(assets: str, desk: str = "") -> str:
    out = TEMPLATE
    rep = {
        "<!--@TITLE-->": esc(C.get("artifact_title", "Everwake Studio")),
        "<!--@NAV_BRIEF-->": esc(C["nav"]["brief_button"]), "<!--@NAV_PRIMARY-->": esc(C["nav"]["primary_button"]),
        "<!--@HERO-->": render_hero(), "<!--@CARDS-->": "\n".join(render_card(i, c) for i, c in enumerate(C["cards"])),
        "<!--@BRIEF-->": render_brief(),
        "<!--@CHIPS-->": "".join(f'<button type="button">{esc(x)}</button>' for x in C["chat"]["chips"]),
        "@@PLACEHOLDER@@": esc(C["chat"]["placeholder"]), "<!--@LIVE_NOTE-->": esc(C["chat"]["live_note"]),
        "/*@COPY*/null": copy_js(desk),
    }
    for k, v in rep.items():
        assert k in out, f"template marker missing: {k}"
        out = out.replace(k, v)
    if assets != "assets/":
        out = out.replace('src="assets/', f'src="{assets}').replace('data-img="assets/', f'data-img="{assets}')
    return out


def jsonld() -> str:
    site = (SEO.get("site_url") or "").rstrip("/"); L = SEO["links"]; J = C["jsonld"]
    base = site or "https://everwake.studio"
    same = [L["linkedin"], L["github"]]
    graph = [
        {"@type": "ProfessionalService", "@id": base + "/#studio", "name": "Everwake", "description": J["org_description"], "url": site or None,
         "email": L["email"], "areaServed": {"@type": "Country", "name": "United Kingdom"},
         "address": {"@type": "PostalAddress", "addressLocality": "London", "addressCountry": "GB"},
         "founder": {"@id": base + "/#pribin"}, "sameAs": same,
         "makesOffer": [{"@type": "Offer", "description": s["price_note"], "itemOffered": {"@type": "Service", "name": s["name"], "description": s["description"]},
                         **({"price": s["price"], "priceCurrency": "GBP"} if s.get("price") else {})} for s in J["services"]]},
        {"@type": "Person", "@id": base + "/#pribin", "name": "Pribin K Benny", "jobTitle": J["person_job_title"], "description": J["person_description"],
         "email": L["email"], "sameAs": same, "worksFor": {"@id": base + "/#studio"}, "address": {"@type": "PostalAddress", "addressLocality": "London", "addressCountry": "GB"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in C["faq"]]},
    ]
    if site:
        graph.append({"@type": "WebSite", "@id": base + "/#site", "url": site + "/", "name": "Everwake", "publisher": {"@id": base + "/#studio"}, "inLanguage": "en-GB"})
    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items() if v not in (None, "", [], {})}
        if isinstance(o, list):
            return [clean(v) for v in o if v not in (None, "", [], {})]
        return o
    return json.dumps(clean({"@context": "https://schema.org", "@graph": graph}), ensure_ascii=False, indent=1).replace("</", "<\\/")


def head(assets: str) -> str:
    s = C["seo"]; site = (SEO.get("site_url") or "").rstrip("/")
    og_img = f"{site}/assets/og.jpg" if site and (ROOT / "assets" / "og.jpg").exists() else ""
    tags = [
        '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        f"<title>{esc(s['title'])}</title>", f'<meta name="description" content="{esc(s["meta_description"])}">',
        f'<link rel="canonical" href="{site}/">' if site else "",
        '<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="theme-color" content="#07070a">', '<meta name="author" content="Pribin K Benny">',
        f'<link rel="icon" href="{assets}favicon.svg" type="image/svg+xml">', f'<link rel="icon" href="{assets}favicon-32.png" sizes="32x32" type="image/png">',
        f'<link rel="apple-touch-icon" href="{assets}apple-touch-icon.png">',
        '<meta property="og:type" content="website">', '<meta property="og:site_name" content="Everwake">', '<meta property="og:locale" content="en_GB">',
        f'<meta property="og:title" content="{esc(s["og_title"])}">', f'<meta property="og:description" content="{esc(s["og_description"])}">',
        f'<meta property="og:url" content="{site}/">' if site else "",
        (f'<meta property="og:image" content="{og_img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
         f'<meta property="og:image:alt" content="{esc(s.get("og_image_alt", "The Everwake studio at night"))}">') if og_img else "",
        '<meta name="twitter:card" content="summary_large_image">', f'<meta name="twitter:title" content="{esc(s["og_title"])}">', f'<meta name="twitter:description" content="{esc(s["og_description"])}">',
        f'<meta name="twitter:image" content="{og_img}">' if og_img else "",
        '<link rel="preconnect" href="https://fonts.googleapis.com">', '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link rel="preconnect" href="https://cdnjs.cloudflare.com">', '<link rel="preconnect" href="https://cdn.jsdelivr.net">',
        f'<script type="application/ld+json">\n{jsonld()}\n</script>',
    ]
    return "\n".join(t for t in tags if t) + "\n"


def full_page(assets: str, desk: str) -> str:
    body = render_body(assets, desk)
    body = re.sub(r"<title>.*?</title>\s*", "", body, count=1, flags=re.S)
    body = re.sub(r'<meta name="claude:viewport-fit-sides"[^>]*>\s*', "", body, count=1)
    head_bits = []
    for pat in (r'<link rel="stylesheet"[^>]*>\s*', r"<style>.*?</style>\s*"):     # the first match only: the <noscript> style stays in the body
        m = re.search(pat, body, flags=re.S)
        if m:
            head_bits.append(m.group(0)); body = body[:m.start()] + body[m.end():]
    return "<!doctype html>\n<html lang=\"en-GB\">\n<head>\n" + head(assets) + "".join(head_bits) + "</head>\n<body>\n" + body.strip() + "\n</body>\n</html>\n"


PUBLIC_FILES = ["ea-desktop.jpg", "ea-phone.jpg", "env-studio.jpg", "marble.jpg", "marble-rough.jpg", "wood.jpg", "oak.jpg", "Xbot.json",
                "og.jpg", "favicon.svg", "favicon-32.png", "apple-touch-icon.png"]


def build() -> None:
    import shutil
    (ROOT / "src").mkdir(exist_ok=True)
    page = render_body("assets/", "")                                         # the Claude artifact: no reception server
    (ROOT / "src" / "page.html").write_text(page)
    (ROOT / "index.html").write_text(full_page("/showroom/assets/", "/api/desk"))   # served by the office at /showroom
    dist = ROOT / "dist"; (dist / "assets").mkdir(parents=True, exist_ok=True)       # the public website
    (dist / "index.html").write_text(full_page("assets/", SEO.get("desk_url", "")))
    for f in PUBLIC_FILES:
        src = ROOT / "assets" / f
        if src.exists():
            shutil.copy2(src, dist / "assets" / f)
    site = (SEO.get("site_url") or "").rstrip("/")
    (dist / ".nojekyll").write_text("")
    if site:
        (dist / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{site}/</loc><changefreq>monthly</changefreq><priority>1.0</priority></url></urlset>\n')
        (dist / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {site}/sitemap.xml\n")
    print(f"built src/page.html, index.html and dist/ ({sum(1 for _ in (dist / 'assets').iterdir())} assets); "
          f"title {len(C['seo']['title'])} chars, description {len(C['seo']['meta_description'])} chars, desk {'on' if SEO.get('desk_url') else 'off'}")


if __name__ == "__main__":
    build()
