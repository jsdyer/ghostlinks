"""Render source-linked examples for the lookup and a crawlable, script-free guide."""
from datetime import datetime
from html import escape as esc
from urllib.parse import urlencode, urlsplit
import re

BASE = "https://coolcode.ca/ghostlinks/"


def render_example(item):
    key = item["id"]
    if not re.fullmatch("[a-z0-9-]+", key):
        raise ValueError(key)
    cards = []
    for row in item["lookups"]:
        day = datetime.strptime(row["timestamp"], "%Y%m%d").date()
        capture = row["archived_snapshots"]["closest"]
        stamp = capture["timestamp"]
        when = datetime.strptime(stamp, "%Y%m%d%H%M%S")
        replay = urlsplit(capture["url"])
        prefix = f"/web/{stamp}/"
        if (not capture["available"] or replay.netloc != "web.archive.org"
                or not replay.path.startswith(prefix) or replay.scheme not in ("http", "https")):
            raise ValueError(key)
        original = replay.path[len(prefix):]
        receipt = "https://archive.org/wayback/available?" + urlencode(dict(url=row["url"], timestamp=row["timestamp"]))
        difference = (when.date() - day).days
        timing = "Same day" if not difference else f'{abs(difference)} day{"s" if abs(difference)!=1 else ""} {"later" if difference>0 else "earlier"}'
        cards.append(f'''<article>
          <small>Requested {day}</small>
          <h3>{when:%b %d, %Y}</h3>
          <small>{timing} · {when:%H:%M UTC}</small>
          <a class="action" href="{esc(replay._replace(scheme='https').geturl())}" target="_blank" rel="noopener noreferrer">Try replay ↗</a>
          <small>{esc(original)}</small>
          <a class="help" href="{esc(receipt)}" target="_blank" rel="noopener noreferrer">Check index entry ↗</a>
        </article>''')
    first = item["lookups"][0]
    date = datetime.strptime(first["timestamp"], "%Y%m%d").date()
    return f'''<section id="{key}" data-address="{esc(first['url'])}" data-day="{date}">
      <h2>{esc(item["title"])}</h2><p>{esc(item["prompt"])}</p>
      <div class="year-grid">{"".join(cards)}</div>
      <p class="paths"><a href="https://web.archive.org/web/*/{esc(first['url'])}">Browse other dates in the Wayback calendar ↗</a></p>
      <a href="{BASE}#example={key}">Try another date for this site →</a> · <a href="{BASE}#screenshots">Compare your screenshots</a>
    </section>'''


def publish(output, examples):
    items = examples["sites"]
    if len({item["id"] for item in items}) != len(items):
        raise ValueError("Repeated site")
    sections = [render_example(item) for item in items]
    buttons = "".join(f'<a class="button" href="#example={item["id"]}">{esc(item["short"])}</a>' for item in items)
    index = output / "index.html"
    html = index.read_text().replace('id="starters" class="links"></div>',
        f'id="starters" class="links">{buttons}</div>').replace('</main>',
        '<template id="examples">' + ''.join(sections) + '</template></main>')
    index.write_text(html)
    guide = output / 'old-web'
    guide.mkdir(exist_ok=True)
    moments = sorted((datetime.strptime(row["archived_snapshots"]["closest"]["timestamp"], "%Y%m%d%H%M%S"), item)
                     for item in items for row in item["lookups"]
                     if row["timestamp"] == "19990101" and row["archived_snapshots"]["closest"]["timestamp"].startswith("19981212"))
    clock = ""
    if {i["id"] for _,i in moments} == {"netscape","geocities","cbc","chebucto"} and len(moments)==4:
        ticks = ''.join(f'<li><time>{when:%H:%M:%S}</time><a href="#{item["id"]}">{esc(item["title"])} ↓</a></li>' for when,item in moments)
        clock = f'''<aside class="clock panel" id="one-night"><h2>One night in the early web</h2>
          <p>Ask for January 1, 1999. Four sites lead back to December 12, 1998. Follow the archive timestamps in UTC.</p>
          <ol>{ticks}</ol><p>GeoCities and Netscape are just one second apart. These times record archive captures. The sites could have published their pages much earlier.</p></aside>'''
    nav = ''.join(f'<a href="#{item["id"]}">{esc(item["short"])}</a>' for item in items)
    cards = ''.join('<div class="panel">' + section + '</div>' for section in sections)
    guide.joinpath('index.html').write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Visit the early web in the Wayback Machine · Ghost Links</title>
<meta name="description" content="Explore archived homepages from Chebucto Community Net, GeoCities, Netscape, Yahoo and CBC. Compare the dates you ask for with the copies the archive actually has.">
<link rel="canonical" href="{BASE}old-web/"><link rel="stylesheet" href="../style.css">
<script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script></head>
<body><header class="mast"><div class="wrap mast-inner"><a class="brand" href="../">Ghost Links</a><a href="../#research">Look up any public page</a></div></header>
<main><div class="hero"><div class="wrap guide"><p class="kicker">Internet Archive · Wayback Machine</p>
<h1>Visit the early web</h1>
<p>Open two dates for the same homepage. What could you do there in a dial-up browser? Which links or services disappeared?</p>
<nav class="links" aria-label="Jump to a website">{nav}</nav>
<a class="shot-teaser" href="../#screenshots"><img src="../wiki-dec.png" alt=""><span>Compare two Wikipedia homepages from 2001 or bring your own screenshots →</span></a>
<small>Preview by Agon S. Buchholz · <a href="https://commons.wikimedia.org/wiki/File:Wikipedia_Screenshot_2001-12-17.png">Source</a> · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a></small></div></div>
<div class="wrap workbench"><p>We asked for New Year’s Day in different years. Each large date is the actual copy Wayback suggested. It can be weeks away or use another hostname. Compare the addresses below the buttons.</p>
<p>These selected index entries were checked on {esc(examples["checked"])}. An entry can survive even when a replay or its images fail. The live index may return a different match.</p>
{clock}{cards}<p class="paths"><a href="../">Try your own address or explore Canadian government redirects →</a></p></div></main>
<footer><div class="wrap footer-inner">By Jeffrey Dyer · <a href="https://archive.org/help/wayback_api.php">Internet Archive availability index</a> · <a href="https://coolcode.ca/">CoolCode.ca</a></div></footer></body></html>''')
    urls = ''.join(f'<url><loc>{BASE}{path}</loc></url>' for path in ('', 'old-web/'))
    output.joinpath('sitemap.xml').write_text(f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
