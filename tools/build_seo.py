#!/usr/bin/env python3
"""Build the plain HTML copy of every topic page and the glossary, for search engines.

The main site is one page that draws each topic with JavaScript, behind addresses like
#A3-design. Search engines index that as a single page. This script writes each topic
(and the full glossary) as its own ordinary page under notes/, with a proper title,
description and links, so every topic and definition can be found in search. Each page
links back to the interactive version.

    python3 tools/build_seo.py

Run it after changing the notes, then commit the notes/ folder and sitemap.xml with them.
"""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://d1v4nchik.github.io/dpcomputerscience27/"
OUT = ROOT / "notes"
TODAY = datetime.date.today().isoformat()

data_src = (ROOT / "assets/js/data.js").read_text(encoding="utf-8").split("\n")[2]
CS = json.loads(data_src[len("window.CS="):].rstrip(";"))
pages_src = (ROOT / "assets/pages.html").read_text(encoding="utf-8")
css_ver = re.search(r'style\.css\?v=([^"]+)"', (ROOT / "index.html").read_text(encoding="utf-8")).group(1)

templates = dict(re.findall(r'<template id="pg-([^"]+)">(.*?)</template>', pages_src, re.S))
order = [p["id"] for line in CS["lines"] for p in line["pages"]] + [p for p in templates if not any(p == q["id"] for l in CS["lines"] for q in l["pages"])]
order = [p for p in order if p in templates]
names = {p["id"]: (p["code"], p["name"]) for l in CS["lines"] for p in l["pages"]}
topic_names = {t["id"]: t["name"] for t in CS["fc"]["topics"]}


def slug(pid):
    return pid.lower() + ".html"


def text(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def clip(s, n=158):
    if len(s) <= n:
        return s
    return s[: s.rfind(" ", 0, n - 1)].rstrip(",;:") + "…"


def info(pid):
    t = templates[pid]
    h1 = text(re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1))
    sub = re.search(r"</h1>\s*<p[^>]*>(.*?)</p>", t, re.S)
    sub = text(sub.group(1)) if sub else ""
    if pid in names:
        code, name = names[pid]
        title = f"{code} {h1} | IB Computer Science notes 2027"
        label = f"{code} {name}"
    else:
        title = f"{h1} | IB Computer Science notes 2027"
        label = h1
    sections = [text(x) for x in re.findall(r"<h2[^>]*>(.*?)</h2>", t, re.S)]
    desc = f"IB Computer Science {label}: {sub}"
    extra = " Free SL and HL notes with diagrams, definitions and exam-style questions."
    desc = desc + extra if len(desc + extra) <= 160 else clip(desc)
    return dict(h1=h1, sub=sub, title=title, label=label, desc=desc, sections=sections)


def convert(body):
    # glossary buttons become links to the glossary page
    body = re.sub(r'<button type="button" class="(gl[^"]*)" data-t="([^"]+)">(.*?)</button>',
                  r'<a class="\1" href="glossary.html#\2">\3</a>', body)
    # stops in the header jump to their section
    body = re.sub(r'<button type="button" class="st" data-sec="([^"]+)"(.*?)</button>',
                  r'<a class="st" href="#\1"\2</a>', body, flags=re.S)
    def href(m):
        target = m.group(1)
        if target in templates:
            return f'href="{slug(target)}"'
        if target == "map":
            return 'href="../"'
        return f'href="../#{target}"'
    return re.sub(r'href="#([A-Za-z][^"]*)"', href, body)


HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:site_name" content="IB Computer Science notes"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{site}assets/img/social-preview.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#15171C"><link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=JetBrains+Mono:wght@400;600&display=swap">
<link rel="stylesheet" href="../assets/css/style.css?v={ver}">
<style>
.sx-top{{background:#15171C;color:#fff}}.sx-top .in{{max-width:1360px;margin:0 auto;padding:12px 20px;display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap}}
.sx-top a{{color:#fff;font-weight:700;text-decoration:none}}.sx-top .go{{background:#fff;color:#15171C;border-radius:999px;padding:8px 16px;font-size:14px}}
a.gl{{color:inherit;text-decoration:underline dotted;text-decoration-thickness:2px;text-underline-offset:3px;text-decoration-color:var(--mid,#9AA3AE)}}
a.gl.gA1{{--mid:#8EA8E6}}a.gl.gA2{{--mid:#7CC4B1}}a.gl.gA3{{--mid:#F2B07A}}a.gl.gA4{{--mid:#DA8DBF}}a.gl.gB1{{--mid:#B3A4EE}}a.gl.gB2{{--mid:#7FC3D6}}a.gl.gB3{{--mid:#EDA19C}}a.gl.gB4{{--mid:#E6C65C}}
a.st{{text-decoration:none}}.sx-foot{{max-width:1360px;margin:0 auto;padding:28px 20px 48px;font-size:14px;line-height:1.7}}.sx-foot h2{{font-size:18px;margin:0 0 8px}}.sx-foot ul{{columns:2 240px;padding-left:18px;margin:0}}
.sx-gl{{max-width:980px;margin:0 auto;padding:32px 20px}}.sx-gl h1{{font-family:var(--f-disp,inherit);font-size:44px;margin:0 0 10px}}.sx-gl h2{{margin:36px 0 10px;font-size:22px}}.sx-gl dt{{font-weight:700;margin-top:14px;scroll-margin-top:16px}}.sx-gl dd{{margin:4px 0 0}}.sx-gl dd a{{font-size:13px;color:var(--muted)}}
</style>
<script type="application/ld+json">{ld}</script>
</head><body data-level="hl">
<div class="sx-top"><div class="in"><a href="../">IB Computer Science notes</a><a class="go" href="{app}">Open the interactive version</a></div></div>
"""


def footer():
    items = "".join(f'<li><a href="{slug(p)}">{html.escape(info(p)["label"])}</a></li>' for p in order)
    return (f'<footer class="sx-foot"><h2>Every topic</h2><ul>{items}<li><a href="glossary.html">Glossary of every term</a></li></ul>'
            f'<p>Free notes for the IB Diploma Programme Computer Science course, first exams 2027. <a href="../about.html">About these notes</a>.</p></footer></body></html>\n')


def ld_page(pid, i, url):
    return json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "LearningResource", "name": i["label"], "headline": i["title"], "description": i["desc"], "url": url,
         "inLanguage": "en", "learningResourceType": "Study notes", "educationalLevel": "IB Diploma Programme",
         "isAccessibleForFree": True, "teaches": i["sections"][:12],
         "about": {"@type": "Thing", "name": "Computer science"},
         "isPartOf": {"@type": "WebSite", "name": "IB Computer Science notes", "url": SITE}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "IB Computer Science notes", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": i["label"], "item": url}]}]}, ensure_ascii=False)


OUT.mkdir(exist_ok=True)
urls = []
for pid in order:
    i = info(pid)
    url = SITE + "notes/" + slug(pid)
    head = HEAD.format(title=html.escape(i["title"]), desc=html.escape(i["desc"]), url=url, site=SITE, ver=css_ver,
                       ld=ld_page(pid, i, url), app="../#" + pid)
    (OUT / slug(pid)).write_text(head + "<main>" + convert(templates[pid]) + "</main>\n" + footer(), encoding="utf-8")
    urls.append(url)

# glossary
groups = {}
for k, t in CS["terms"].items():
    groups.setdefault(t["g"], []).append(k)
def gname(g):
    return {"CS": "Case study", "EX": "Command terms"}.get(g, f"{g} {topic_names.get(g, '')}".strip())
body = ['<main class="sx-gl"><h1>IB Computer Science glossary</h1><p>Every term in the notes with its exam definition, '
        f'{len(CS["terms"])} in all, grouped by topic. Learn the definitions word for word: "define" questions reward the precise wording.</p>']
for g in sorted(groups, key=lambda x: [int(n) if n.isdigit() else n for n in re.split(r"(\d+)", x)]):
    body.append(f'<h2 id="{html.escape(g)}">{html.escape(gname(g))}</h2><dl>')
    for k in sorted(groups[g], key=lambda k: CS["terms"][k]["t"].lower()):
        t = CS["terms"][k]
        link = f' <a href="{slug(t["p"])}{"#" + t["s"] if t["s"] else ""}">Read it in the notes</a>' if t["p"] in templates else ""
        hl = " (HL)" if t["h"] else ""
        full = f' <span>({html.escape(t["f"])})</span>' if t["f"] and len(t["f"]) < 40 else ""
        body.append(f'<dt id="{k}">{html.escape(t["t"])}{full}{hl}</dt><dd>{html.escape(t["ib"])}{link}</dd>')
    body.append("</dl>")
body.append("</main>")
gurl = SITE + "notes/glossary.html"
gdesc = clip(f"Definitions of all {len(CS['terms'])} IB Computer Science terms for the 2027 syllabus, SL and HL, written to earn full marks in define questions.")
gld = json.dumps({"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "IB Computer Science glossary", "url": gurl,
                  "description": gdesc, "inLanguage": "en",
                  "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t["t"], "description": t["ib"], "url": gurl + "#" + k}
                                     for k, t in CS["terms"].items()]}, ensure_ascii=False)
gtitle = "IB Computer Science glossary: every definition (2027 syllabus)"
(OUT / "glossary.html").write_text(HEAD.format(title=html.escape(gtitle), desc=html.escape(gdesc), url=gurl, site=SITE, ver=css_ver, ld=gld, app="../#glossary")
                                   + "".join(body) + footer(), encoding="utf-8")
urls.append(gurl)

sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in [SITE, SITE + "about.html"] + urls:
    sm.append(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>")
sm.append("</urlset>")
(ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
print(f"Wrote {len(urls)} pages to notes/ and {len(urls) + 2} URLs to sitemap.xml")
