"""Build the static archive from publications.json with Python 3.10+."""
from datetime import datetime
from html import escape as esc
from itertools import groupby
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
URL = "https://wilmerhenao.github.io"
NAME = "Wilmer Emisser Henao"
INTRO = "Research in mathematical finance, portfolio choice and statistical learning."
PATHS = {
    "arrow": "M4 12h16m-7-7 7 7-7 7", "out": "M6 18 18 6M6 6h12v12",
    "back": "M20 12H4m7-7-7 7 7 7", "close": "m6 6 12 12M6 18 18 6",
    "pdf": "M14 3H5v18h14V8zM14 3v5h5M8 12h8m-8 4h6",
    "quote": "M4 17h6v-6H5q0-4 5-5M4 17v-6m10 6h6v-6h-5q0-4 5-5m-6 11v-6",
    "copy": "M9 8h11v13H9zM5 16H4V3h11v1", "download":"M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"
}

def icon(name):
    return f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="{PATHS[name]}"/></svg>'

def shell(title, description, path, body, extra="", home=False):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="{NAME}">
<link rel="canonical" href="{URL}{path}">
<link rel="icon" href="/assets/mark.svg" type="image/svg+xml">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{URL}{path}">
<meta property="og:type" content="{'website' if home else 'article'}">
{extra}
<link rel="stylesheet" href="/assets/site.css">
<script defer src="/assets/site.js"></script>
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header><div class="shell bar">
  <a href="/" class="brand"><img width="38" height="38" alt="" src="/assets/mark.svg">{NAME}</a>
  <nav aria-label="Main"><a href="/" {'aria-current="page"' if home else ''}>Publications</a>
  <a href="https://github.com/wilmerhenao">GitHub {icon('out')}</a></nav>
</div></header>
<main class="shell" id="content">{body}</main>
<footer><div class="shell foot"><span>© {YEAR} {NAME}</span>
  <a href="/publications.bib" download>{icon("download")} Bibliography (.bib)</a>
</div></footer>
<dialog aria-labelledby="cite-title">
  <div class="dialogtitle"><h2 id="cite-title">Cite this paper</h2>
  <form method="dialog"><button aria-label="Close">{icon("close")}</button></form></div>
  <p id="citation"></p>
  <pre tabindex="0"></pre>
  <div class="actions"><button id="copy" class="primary">{icon("copy")} <span aria-live="polite">Copy BibTeX</span></button>
  <a id="bibfile" download>{icon("download")} Download .bib</a></div>
</dialog>
</body>
</html>
'''

def interactive(key):
    if key != "merton-regret":
        raise ValueError(f"No interactive figure for {key}")
    return '''<section class="experiment" aria-labelledby="example">
  <p class="label">Numerical illustration &nbsp; / &nbsp; Table 3</p>
  <h2 id="example">How long does learning take?</h2>
  <p>Compare the expected Sharpe ratio of a portfolio based on estimated returns with that of an investor who knows the true drift. The model assumes annual rebalancing, constant expected returns and known covariance.</p>
  <div id="interactive" hidden>
    <div class="controls">
      <label>Risky assets<select id="assets"><option>5</option><option selected>10</option><option>30</option></select></label>
      <label>Tangency Sharpe ratio<select id="signal"><option>0.3</option><option selected>0.5</option><option>0.7</option></select></label>
    </div>
    <p class="measure" aria-live="polite" aria-atomic="true">After 20 years the expected Sharpe ratio reaches <strong id="share"></strong> of the known-drift benchmark. Reaching 90% takes <strong id="years"></strong>.</p>
    <div id="plot"></div>
    <p class="note">The horizontal axis shows years of price history on a logarithmic scale. The dots mark 20 years and the first whole year at or above 90%. The curve interpolates estimates from numerical quadrature.</p>
  </div>
  <a class="inline" href="merton-regret.pdf#page=30">View Table 3 in the PDF <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" aria-hidden="true"><path d="M3 13 13 3M4 3h9v9"/></svg></a>
</section>'''

def paper(p):
    key = p["id"]
    if not re.fullmatch("[a-z0-9-]+", key):
        raise ValueError(key)
    path = "/papers/" + key + "/"
    first_version = ""
    if p.get("versioned"):
        if not re.fullmatch("[1-9][0-9]*", p["version"]):
            raise ValueError(f"Invalid version for {key}")
        first_version = f'<p><a class="inline" href="{path}">View the original preprint</a></p>'
        path += f'v{p["version"]}/'
    folder = ROOT / path.strip("/")
    pdf = path + key + ".pdf"
    for file in (key+".pdf", "cover.png"):
        if not (folder/file).is_file():
            raise FileNotFoundError(folder/file)
    title, subtitle = esc(p["title"]), esc(p["subtitle"])
    name = " ".join([p["title"],p["subtitle"]]).strip()
    year, month = p['date'].split('-')
    date = datetime.strptime(p['date'], '%Y-%m').strftime('%B %Y')
    kind = p['type']
    summary = esc(p['summary'])
    authors = esc(", ".join(p["authors"]))
    meta = f'{esc(kind)} · Version {esc(p["version"])} · {date}'

    code = p.get("code", "")
    if code and not re.fullmatch(r"https://github[.]com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", code):
        raise ValueError(f"Invalid repository URL for {key}")
    code_link = f'<a href="{code}">Replication code {icon("out")}</a>' if code else ""
    # Software has a separate identifier from the paper's citation DOI.
    software_link = ""
    software_doi = p.get("software_doi", "")
    if software_doi:
        if not re.fullmatch(r"10[.]5281/zenodo[.][0-9]+", software_doi):
            raise ValueError(f"Invalid Zenodo software DOI for {key}")
        software_link = f'<p><a class="inline" href="https://doi.org/{software_doi}">Software DOI {software_doi} {icon("out")}</a></p>'
    doi = p.get("doi", "")
    if doi and not re.fullmatch(r"10[.][0-9]{4,9}/[-._()/:a-zA-Z0-9]+", doi):
        raise ValueError(f"Invalid DOI for {key}")
    doi_url = f"https://doi.org/{doi}" if doi else ""
    doi_link = f'<p><a class="inline" href="{doi_url}">DOI {doi} {icon("out")}</a></p>' if doi else ""
    doi_field = f"  doi = {{{doi}}},\n" if doi else ""
    bib = f'''@misc{{{p["cite_key"]},
  author = {{{" and ".join(p.get("bib_authors", p["authors"]))}}},
  title = {{{{{name}}}}},
  year = {{{year}}},
  month = {date[:3].lower()},
  note = {{{kind}, version {p['version']}}},
{doi_field}  url = {{{URL}{path}}}
}}'''
    (folder/'citation.bib').write_text(bib+'\n')
    citation_title = esc(name) + ("" if name.endswith((".", "?", "!")) else ".")
    citation_suffix = " " + doi_url if doi else ""
    cite = f'''<a href="{path}citation.bib" class="cite" download data-citation="{authors} ({year}). {citation_title} {esc(kind)}, version {esc(p['version'])}.{citation_suffix}" data-bib="{esc(bib)}">{icon("quote")} Cite</a>'''
    read = f'''<a class="primary" href="{pdf}">{icon("pdf")} Read PDF</a>'''
    info = f'''<div class="meta"><span>{esc(kind)}</span><i></i><time datetime="{p['date']}">{date}</time><i></i>{p["pages"]} pages</div>'''
    byline = f'<p class="authors">{authors}</p>' if p["authors"] != [NAME] else ""
    card = f'''<article class="entry">
    <div class="description">{info}
      <h3><a href="{path}">{title}<span>{subtitle}</span></a></h3>{byline}
      <p>{summary}</p>
      <div class="actions">{read}{cite}<a href="{path}">Paper details {icon("arrow")}</a></div>
    </div>
    <a class="cover" href="{pdf}" aria-label="Open PDF of {esc(name)}">
      <img src="{path}cover.png" alt="" width="567" height="860">
      <span>{icon("out")}</span>
    </a>
  </article>'''
    extra = f'''<meta name="citation_title" content="{esc(name)}">
<meta name="citation_publication_date" content="{year}/{month}">
<meta name="citation_pdf_url" content="{URL}{pdf}">
<meta name="citation_firstpage" content="1">
<meta name="citation_lastpage" content="{p["pages"]}">
<meta property="og:image" content="{URL}{path}cover.png">'''
    if doi:
        extra += f'\n<meta name="citation_doi" content="{doi}">'
    for a in p['authors']:
        extra += f'\n<meta name="citation_author" content="{esc(a)}">'
    formulas = ("d ≥ 2", "d/|θ|²", "|θ| ≤ B", "|θ|", "log N", "(d/2γ) log(1 + NB²T/d)", "d√N")
    abstract = re.sub("|".join(map(re.escape, formulas)),
                      lambda m: f'<span class="formula">{m[0]}</span>', esc(p["abstract"]))
    body = f'''
<article class="paper">
  <a href="/" class="back">{icon('back')} All publications</a>
  {info}
  <h1>{title}<span>{subtitle}</span></h1>
  <p class="byline">{authors}</p>
  <div class="actions">{read}{cite}{code_link}</div>
  <section class="abstract"><h2>Abstract</h2>
    <p>{abstract}</p>
    <p class="keywords"><b>Keywords</b> &nbsp; {' · '.join(esc(k) for k in p['keywords'])}</p>
  </section>
{("  " + interactive(key)) if p.get("interactive") else ""}
  <section class="record"><h2>Publication details</h2>
  <p>{meta} · {p['pages']} pages</p>
{doi_link}{software_link}{first_version}
  <div class="actions">
    <a href="{pdf}" download>{icon("download")} Download PDF</a>
    <a href="{path}citation.bib" download>{icon("download")} Download citation (.bib)</a>
  </div></section>
</article>'''
    (folder/'index.html').write_text(shell(name+" | "+NAME, p['summary'], path, body, extra))
    return card, bib, path

items = sorted(json.loads((ROOT/'publications.json').read_text()),key=lambda p:p["date"],reverse=True)
YEAR = items[0]["date"][:4]
if len({p["cite_key"] for p in items}) != len(items):
    raise ValueError("Duplicate citation key")
if len({p['id'] for p in items}) != len(items):
    raise ValueError('Duplicate paper identifier')
hero = f'''
<div class="mast">
  <div><h1>Publications</h1><p>{INTRO}</p></div>
  <img src="/assets/surface.svg" alt="" width="542" height="220">
</div>'''
citations, urls = [], ['/']
for year, group in groupby(items, key=lambda p: p['date'][:4]):
    hero += f'\n<section class="year" aria-labelledby="year{year}"><h2 id="year{year}">{year}</h2><div class="list">'
    for entry in group:
        card, bib, path = paper(entry)
        hero += card
        citations.append(bib)
        urls.append(path)
    hero += '</div></section>'
(ROOT/'index.html').write_text(shell("Publications | "+NAME, NAME+". "+INTRO, "/", hero, home=True))
(ROOT/'publications.bib').write_text('\n\n'.join(citations)+'\n')
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{URL}{url}</loc></url>\n' for url in urls)+'</urlset>\n')
(ROOT/'404.html').write_text(shell("Page not found | "+NAME,"Return to the publication index.","/404.html",
    f'<section class="missing"><h1>Page not found</h1><a class="inline" href="/">{icon("back")} All publications</a></section>',
    '<meta name="robots" content="noindex">'))
