"""Render source-linked examples for the lookup and a crawlable, script-free guide."""
from datetime import datetime
from html import escape as esc
from urllib.parse import urlencode, urlsplit
import re

BASE = "https://coolcode.ca/ghostlinks/"


def render_example(item, guide=False):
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
        preview = f"""<div class="local-slot" hidden>
          <label class="file-link">Add my screenshot<input type="file" aria-label="Add my screenshot for {esc(item['title'])} on {when:%Y-%m-%d}" accept="image/png,image/jpeg,image/webp"></label>
          <a class="local-image" hidden target="_blank" rel="noopener"></a>
          <small role="status"></small><button class="button" type="button" hidden>Remove picture</button></div>""" if guide else ''
        cards.append(f'''<article>
          <small>Requested {day}</small>
          <h3>{when:%b %d, %Y}</h3>
          <small>{timing} · {when:%H:%M UTC}</small>
          <a class="action" href="{esc(replay._replace(scheme='https').geturl())}" target="_blank" rel="noopener noreferrer">Try replay ↗</a>
          <small>{esc(original)}</small>
          <a class="help" href="{esc(receipt)}" target="_blank" rel="noopener noreferrer">Check index entry ↗</a>{preview}
        </article>''')
    first = item["lookups"][0]
    date = datetime.strptime(first["timestamp"], "%Y%m%d").date()
    reference = '<p><a href="#yahoo-1994">See Yahoo’s 1994 directory screenshot ↑</a></p>' if guide and key=='yahoo' else ''
    return f'''<section id="{key}" data-address="{esc(first['url'])}" data-day="{date}">
      <h2>{esc(item["title"])}</h2><p>{esc(item["prompt"])}</p>
      {reference}<div class="year-grid">{"".join(cards)}</div>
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
    cards = ''.join('<div class="panel">' + render_example(item, True) + '</div>' for item in items)
    guide.joinpath('index.html').write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Visit the early web in the Wayback Machine · Ghost Links</title>
<meta name="description" content="See CERN, Yahoo and Wikipedia screenshots. Explore historical Wayback copies of Chebucto, GeoCities, Netscape, Yahoo and CBC and compare your own pictures.">
<link rel="canonical" href="{BASE}old-web/"><link rel="stylesheet" href="../style.css">
<script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script><script type="module" src="../replay-pictures.mjs"></script></head>
<body><header class="mast"><div class="wrap mast-inner"><a class="brand" href="../">Ghost Links</a><a href="../#research">Look up any public page</a></div></header>
<main><div class="hero"><div class="wrap guide"><p class="kicker">Internet Archive · Wayback Machine</p>
<h1>Visit the early web</h1>
<p>See how a page of links became a directory and how Wikipedia changed in just five months.</p>
<nav class="links" aria-label="Jump to a website"><a href="#pictures">Screenshots</a>{nav}</nav></div></div>
<div class="wrap workbench">
<section id="pictures"><h2>What did early websites look like?</h2>
<p>Open a picture for the full image. Each has its own date and source. The Wayback links farther down lead to separate captures.</p>
<div class="gallery">
<figure><h3>CERN · The first website</h3>
<a href="../cern.png" class="original"><img src="../cern.png" alt="The World Wide Web project page in a grey browser with a menu down the left. Open full image."></a>
<figcaption>The site explains the web using links to the project, software and people. This picture was made in 2021 in <a href="https://worldwideweb.cern.ch/browser/">CERN’s browser emulator</a>.<small>CERN and Tim Berners-Lee · <a href="https://commons.wikimedia.org/wiki/File:W3_First_Website.png">File and public domain statement</a></small></figcaption></figure>
<figure id="yahoo-1994"><h3>Yahoo · 1994</h3>
<a href="../yahoo.png" class="original"><img src="../yahoo.png" alt="Yahoo lists subjects with entry counts and tiny new markers. Open full image."></a>
<figcaption>Imagine finding a website by browsing a list of subjects. Yahoo put counts beside each one and offered a random link. <a href="#yahoo">Visit later Yahoo captures ↓</a><small>Yahoo · David Filo and Jerry Yang · <a href="https://commons.wikimedia.org/wiki/File:Yahoo_screenshot_1994.png">Wikimedia Commons lists this simple directory image as public domain</a>.</small></figcaption></figure>
<figure><h3>Wikipedia · 27 July 2001</h3>
<a href="../wiki-jul.png" class="original"><img src="../wiki-jul.png" alt="A simple HomePage heading above Wikipedia topic links. Open full image."></a>
<figcaption>The English homepage announces more than 6,000 articles. Look at how little space the title takes.<small>Wikipedia contributors · <a href="https://commons.wikimedia.org/wiki/File:Wikipedia2001.png">Screenshot by RodiauOUI</a>, unchanged · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a></small></figcaption></figure>
<figure><h3>Wikipedia · 17 December 2001</h3>
<a href="../wiki-dec.png" class="original"><img src="../wiki-dec.png" alt="The Wikipedia homepage with a globe, news and a larger title. Open full image."></a>
<figcaption>Now there’s a globe, a larger heading and a claim of more than 19,000 articles. <a href="https://web.archive.org/web/20011217201553/http://www.wikipedia.com/">Try this exact replay ↗</a><small>Wikipedia contributors · <a href="https://commons.wikimedia.org/wiki/File:Wikipedia_Screenshot_2001-12-17.png">Screenshot by Agon S. Buchholz</a>, unchanged · <a href="https://creativecommons.org/licenses/by-sa/3.0/">CC BY-SA 3.0</a></small></figcaption></figure>
</div></section>
<h2>Visit five sites across three dates each</h2>
<p>We asked for New Year’s Day in different years. Each large date is the actual copy Wayback suggested. It can be weeks away or use another hostname. Compare the addresses below the buttons.</p>
<p>These selected index entries were checked on {esc(examples["checked"])}. An entry can survive even when a replay or its images fail. The live index may return a different match.</p>
<details class="import"><summary>Why are some replays links only?</summary><p>We show public pictures where we found reuse terms. An archive can let you visit a page even when we cannot verify permission to republish its text, photos or artwork. Read the <a href="https://archivesupport.zendesk.com/hc/en-us/articles/360014759692-Rights">Internet Archive’s rights guidance</a>.</p></details>
<p id="local-help" hidden>To compare a site below, open two replays and take a screenshot of each. Choose <b>Add my screenshot</b> beside the matching date. PNG, JPEG and WebP files up to 12 MiB stay in this tab. Reload to clear them.</p>
{clock}{cards}<p class="paths"><a href="../">Try your own address or explore Canadian government redirects →</a></p></div></main>
<footer><div class="wrap footer-inner">By Jeffrey Dyer · <a href="https://archive.org/help/wayback_api.php">Internet Archive availability index</a> · <a href="https://coolcode.ca/">CoolCode.ca</a></div></footer></body></html>''')
    urls = ''.join(f'<url><loc>{BASE}{path}</loc></url>' for path in ('', 'old-web/'))
    output.joinpath('sitemap.xml').write_text(f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
