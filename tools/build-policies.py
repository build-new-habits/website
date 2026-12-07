#!/usr/bin/env python3
# tools/build-policies.py
# 07 Dec 2026 v2
#
# v2 - Curly quotes (paired, so a short defined term reads as one), and
#   boxed notes as <aside class="policy-note">, not <blockquote>, as the
#   website check asks (verify-website, test 2). Home's safeguarding
#   statement is not published (Graeme, 7 Dec: Home holds no health or
#   safeguarding information).
#
# v1 - The policies, from tools/policies/src/ (copied from BNH-Files by
#   tools/policies/sync.py), as two things each:
#     1. tools/policies/html/<src>.html, the body of its web page, which
#        tools/build-pages.py wraps in the family page (header, footer,
#        Display button) and writes to /privacy/, /home/privacy/ and so on;
#     2. assets/policies/<file>.pdf, a branded, tagged PDF to download
#        (PDF/UA-1: headings, lists and tables are marked up, the language
#        is en-GB, the title is set, the logos have text alternatives).
#   The PDFs are not locked with a password or permissions: those settings
#   can stop screen readers and other assistive technology reading a PDF.
#   Every PDF carries its version header ("DD Mon YYYY vN") on the first
#   page and in every page's footer.
#
# Needs: pip install markdown weasyprint
# Run:   python3 tools/build-policies.py, then python3 tools/build-pages.py
import html, json, pathlib, re
import markdown
from weasyprint import HTML

ROOT = pathlib.Path(__file__).resolve().parent.parent
POL = ROOT / "tools/policies"
OUT_PDF = ROOT / "assets/policies"
APP_NAME = {"move": "Alongside: Move", "home": "Alongside: Home", "family": "Build New Habits"}

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]

def split(md_text):
    """Title, version and body (without the H1, the version line, the
    closing rule and the closing footer line)."""
    lines = md_text.strip().split("\n")
    assert lines[0].startswith("# "), "first line must be the H1"
    title = lines[0][2:].strip()
    version = None
    body = []
    for ln in lines[1:]:
        m = re.fullmatch(r"\*\*(\d{2} [A-Z][a-z]{2} \d{4} v\d+)\*\*", ln.strip())
        if m and version is None:
            version = m.group(1)
            continue
        body.append(ln)
    while body and (body[-1].strip() == "" or body[-1].strip().startswith("*Build New Habits") or body[-1].strip() == "---"):
        body.pop()
    assert version, "no version line"
    return title, version, "\n".join(body).strip() + "\n"

def to_html(body_md, for_pdf=False):
    # Curly quotes, paired as they open and close (smarty, quotes only), so a
    # short defined term ("we", "Bad") reads as one; and a boxed note is an
    # <aside class="policy-note">, never a <blockquote>: nothing on the site
    # is presented as someone's words (verify-website, test 2).
    h = markdown.markdown(body_md, extensions=["tables", "sane_lists", "smarty"],
                          extension_configs={"smarty": {"smart_dashes": False, "smart_ellipses": False, "smart_angled_quotes": False}},
                          output_format="html")
    h = h.replace("<blockquote>", '<aside class="policy-note">').replace("</blockquote>", "</aside>")
    # Headings get ids for the contents list and links.
    toc, seen = [], set()
    def hid(m):
        level, text = m.group(1), m.group(2)
        plain = re.sub(r"<[^>]+>", "", text)
        sid = slugify(html.unescape(plain)) or "section"
        while sid in seen: sid += "-x"
        seen.add(sid)
        if level == "2": toc.append((sid, plain))
        return f'<h{level} id="{sid}">{text}</h{level}>'
    h = re.sub(r"<h([23])>(.*?)</h\1>", hid, h)
    # Tables: header cells say what they head; a table whose header row is
    # empty becomes a two-column list of facts, with the first cell of each
    # row its heading. Each table scrolls on its own on a narrow screen.
    def table(m):
        t = m.group(0)
        head = re.search(r"<thead>(.*?)</thead>", t, re.S)
        if head and not re.sub(r"<[^>]+>|\s", "", head.group(1)):
            t = t.replace(head.group(0), "")
            t = re.sub(r"<tr>\s*<td>(.*?)</td>", r'<tr><th scope="row">\1</th>', t, flags=re.S)
        else:
            t = re.sub(r"<th>", '<th scope="col">', t)
        if for_pdf:
            return t
        return f'<div class="scroll" role="region" tabindex="0" aria-label="Table, scrolls sideways if needed">{t}</div>'
    h = re.sub(r"<table>.*?</table>", table, h, flags=re.S)
    return h, toc

PDF_CSS = """
@font-face{font-family:Inter;src:url(%(f)s/inter-latin-400-normal.woff2);font-weight:400}
@font-face{font-family:Inter;src:url(%(f)s/inter-latin-600-normal.woff2);font-weight:600}
@font-face{font-family:Inter;src:url(%(f)s/inter-latin-700-normal.woff2);font-weight:700}
@font-face{font-family:Newsreader;src:url(%(f)s/newsreader-latin-500-normal.woff2);font-weight:500}
@page{size:A4;margin:22mm 20mm 24mm;
  @bottom-left{content:"%(foot)s";font:400 8.5pt Inter;color:#475569}
  @bottom-right{content:"Page " counter(page) " of " counter(pages);font:400 8.5pt Inter;color:#475569}}
html{font:400 11pt/1.5 Inter,sans-serif;color:#0F172A}
.brandbar{display:flex;align-items:center;gap:10pt;border-bottom:1.5pt solid %(accent)s;padding-bottom:10pt;margin-bottom:18pt}
.brandbar img.mark{height:30pt}
.brandbar img.word{height:16pt}
.brandbar .app{font:600 13pt Inter;color:%(accent)s;margin-left:auto}
h1{font:500 26pt/1.15 Newsreader,serif;margin:0 0 4pt}
.version{font:600 11pt Inter;color:#475569;margin:0 0 4pt}
.web{font-size:9.5pt;color:#475569;margin:0 0 16pt}
h2{font:500 16pt/1.25 Newsreader,serif;margin:18pt 0 6pt;color:#0F172A;break-after:avoid}
h3{font:600 12pt Inter;margin:12pt 0 4pt;break-after:avoid}
p,li{orphans:3;widows:3}
ul,ol{padding-left:16pt}
li{margin:2pt 0}
a{color:%(accent)s}
.policy-note{display:block;margin:10pt 0;padding:8pt 12pt;border-left:3pt solid %(accent)s;background:%(tint)s}
table{border-collapse:collapse;width:100%%;margin:8pt 0;font-size:9.5pt}
th,td{text-align:left;vertical-align:top;border:0.75pt solid #CBD5E1;padding:5pt 6pt}
thead th{background:%(tint)s}
tbody th{font-weight:600;width:28%%}
tr{break-inside:avoid}
"""

def pdf(p, title, version, body_html):
    app = p["app"]
    accent = {"move": "#0F766E", "home": "#2B6649", "family": "#0F766E"}[app]
    tint = {"move": "#E3F2F0", "home": "#E4EEE6", "family": "#E6F1EF"}[app]
    url = "buildnewhabits.co.uk/" + p["slug"] + "/"
    foot = f"Build New Habits · {APP_NAME[app] + ' · ' if app != 'family' else ''}{p['title']} · {version}"
    css = PDF_CSS % {"f": (ROOT / "assets/fonts").as_uri(), "foot": foot, "accent": accent, "tint": tint}
    brand = ROOT / "assets/brand"
    applabel = f'<span class="app">{html.escape(APP_NAME[app])}</span>' if app != "family" else ""
    doc = f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8">
<title>{html.escape(title)}</title>
<meta name="author" content="Build New Habits">
<meta name="description" content="{html.escape(p['title'])}, {html.escape(version)}">
<style>{css}</style></head><body>
<div class="brandbar"><img class="mark" src="{(brand / 'bnh-mark-teal.svg').as_uri()}" alt="Build New Habits logo: a hand holding a seedling">
<img class="word" src="{(brand / 'alongside-wordmark-ink.svg').as_uri()}" alt="Alongside">{applabel}</div>
<h1>{html.escape(title)}</h1>
<p class="version">{html.escape(version)}</p>
<p class="web">The current version is always at {url}</p>
{body_html}
</body></html>"""
    name = p["slug"].replace("/", "-")
    out = OUT_PDF / f"{name}.pdf"
    HTML(string=doc, base_url=str(ROOT)).write_pdf(out, pdf_variant="pdf/ua-1", pdf_tags=True, uncompressed_pdf=False)
    return out

def main():
    OUT_PDF.mkdir(parents=True, exist_ok=True)
    (POL / "html").mkdir(exist_ok=True)
    meta = []
    for p in json.loads((POL / "sources.json").read_text()):
        title, version, body = split((POL / "src" / p["src"]).read_text())
        web, toc = to_html(body)
        pdf_body, _ = to_html(body, for_pdf=True)
        out = pdf(p, title, version, pdf_body)
        (POL / "html" / (p["src"][:-3] + ".html")).write_text(web)
        meta.append({**p, "heading": title, "version": version, "toc": toc,
                     "pdf": str(out.relative_to(ROOT)), "pdf_kb": max(1, round(out.stat().st_size / 1024))})
        print("built", p["slug"], version, out.relative_to(ROOT), f"{meta[-1]['pdf_kb']} KB")
    (POL / "built.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()
