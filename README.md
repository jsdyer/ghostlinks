# Ghost Links

[Ghost Links](https://coolcode.ca/ghostlinks/) looks for older versions of public HTTP or HTTPS pages anywhere in the world. Paste the exact link from an old article or bookmark. A domain alone searches its homepage. The site does not crawl the rest of that domain or search inside archived documents.

## Research a URL

Entering an address prepares links locally. **Find a Wayback copy** sends the address and optional date to the [Internet Archive availability API](https://archive.org/help/wayback_api.php). Avoid private or signed URLs. Check the returned timestamp and original address, then open the replay or try other dates in the calendar. An index match cannot guarantee playback. A failed request leaves coverage unknown.

The [early web guide](https://coolcode.ca/ghostlinks/old-web/) displays selected Wayback responses even when live searches fail. Use `#example=chebucto` to load one in the main lookup. The separate Canadian government files add dated redirect checks and manually selected publisher links. General searches cannot identify a successor page automatically. [Open Data Graveyard](https://coolcode.ca/opendatagraveyard/) covers removed Canadian datasets.

To inspect multiple observations without sending the file anywhere, import the JSON array output of [Wayback CDX](https://github.com/internetarchive/wayback/blob/master/wayback-cdx-server/README.md) with the timestamp and original columns, or use newline-delimited JSON from a [Common Crawl index](https://index.commoncrawl.org/). The browser reads up to 5 MiB and 10,000 input rows per file. If you have entered a research address, the timeline shows rows matching the hostname, path, and query string, with HTTP/HTTPS and the optional `www` prefix treated as equivalents.

Use `#case=industry` to link to a curated record. Other apps can use `#url=` plus the percent-encoded original URL. That fills the research field and builds links locally. The site contacts the Internet Archive when the visitor selects **Find a Wayback copy** or opens a source link.

## Compare screenshots

The [early web gallery](https://coolcode.ca/ghostlinks/old-web/#pictures) presents the following unchanged Commons files with provenance alongside each picture. [W3 First Website.png](https://commons.wikimedia.org/wiki/File:W3_First_Website.png) shows the CERN/Tim Berners-Lee page in an emulator in 2021. Commons marks it public domain. [Yahoo screenshot 1994.png](https://commons.wikimedia.org/wiki/File:Yahoo_screenshot_1994.png) shows the simple factual directory credited to Yahoo, David Filo and Jerry Yang. Commons classifies this particular image as public domain based on its lack of original authorship. That assessment does not cover other Yahoo pages. The gallery links full files. For other replays a visitor may attach a local picture beside a dated entry for the life of the tab. No replay thumbnails are inferred from unrelated dates.

[Open the two pictures](https://coolcode.ca/ghostlinks/#screenshots). Wikipedia contributors wrote the pages. The unchanged July screenshot is [Wikipedia2001.png by RodiauOUI](https://commons.wikimedia.org/wiki/File:Wikipedia2001.png). The unchanged December screenshot is [Wikipedia Screenshot 2001-12-17.png by Agon S. Buchholz](https://commons.wikimedia.org/wiki/File:Wikipedia_Screenshot_2001-12-17.png). Both files retain [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The compact December link shows only the top of the same file. The December replay link uses the timestamp visible in that screenshot. The July date comes from the file description.

Archive access alone does not establish republication rights. See the [Internet Archive rights guidance](https://archivesupport.zendesk.com/hc/en-us/articles/360014759692-Rights). Before adding another public picture, check the source, underlying content, permission or licence, attribution, dates and any changes. Keep credits beside the picture and record them here. For other captures, visitors can compare two local PNG, JPEG or WebP screenshots. The browser decodes these in memory, revokes object URLs on replacement or reset, and never posts them or persists the choice.

## Update the research files

For the early web examples, edit `web/examples.json`. Keep each successful availability response with its original request URL and date fields. Review replay timestamps, prompts and the checked date. If changing the selection, review the December 1998 comparison in `scripts/history.py`, guide copy and tests. The build generates the guide, main page examples and sitemap. These are selected metadata observations. The project links to those archived pages. Separately licensed screenshots are documented below.


`web/cases.json` keeps the verified curation date, original addresses, official successor links, dated Wayback observations and an HTTPS probe for each research file. To refresh a record, query `https://archive.org/wayback/available` with the original URL and a target date in `YYYYMMDD` format. Save the request URL and exact indexed timestamps, and record observed redirect status/location pairs separately from the archive observations. An HTTP error during a probe can come from an intermediary. Missing captures indicate gaps in the evidence. The project distributes capture metadata and links while the archive serves the pages.

[Library and Archives Canada](https://www.canada.ca/en/library-archives/services/government/web-social-media-preservation-program/search-web-archive.html) maintains a separate web archive where more Canadian material may be discoverable.

## Build and serve locally

Python 3 validates the evidence and copies the static site to `dist/`. The build uses the checked-in snapshot and runs offline.

```sh
python3 scripts/build.py
node --test tests/*.test.mjs
# Optional with Playwright and Chromium installed
python3 tests/browser_smoke.py
python3 -m http.server 8000 -d dist
```

GitHub Actions deploys the build artifact to GitHub Pages. The app's stylesheet, scripts, and data use relative paths so the same build works in the project subdirectory.


<!-- coolcode:guide -->
Open the early web guide for CERN in an emulator, Yahoo’s 1994 directory and two Wikipedia homepages from 2001. Add your own pictures beside any of the 15 replay dates for a private comparison. Try Chebucto Community Net, then paste any public page and choose a date. Ghost Links asks Wayback for a nearby copy and shows the actual capture date. The Canadian government examples also trace redirects checked by hand. You can check up to 50 addresses together.
<!-- /coolcode:guide -->

## Check a list

Paste one public address per line and choose an optional date. Each archive lookup contacts the Internet Archive. The optional current response check sends a HEAD request without cookies to each website. Browser restrictions and timeouts are inconclusive. Download the results as JSON for a dated record.
