"""Run after scripts/build.py with Playwright and Chromium. No third-party requests."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import re
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def exercise(browser, base, width):
    page = browser.new_page(viewport={"width":width, "height":900})
    errors, requests = [], []
    page.on("pageerror",lambda error: errors.append(str(error)))
    sample = json.loads((ROOT/"web/examples.json").read_text())["sites"][0]["lookups"][0]
    replies = [sample, {"archived_snapshots":{}}, {"error":{"code":"timeout"},"archived_snapshots":{}},
               {"error":{"code":"timeout"},"archived_snapshots":{}}]
    def answer(route):
        requests.append(route.request.url)
        route.fulfill(json=replies.pop(0),headers={"Access-Control-Allow-Origin":"*"})
    page.route("https://archive.org/**",answer)
    page.route("**/assets/tool-metrics.js",lambda r:r.fulfill(body="",content_type="text/javascript"))
    page.goto(base)
    expect(page.locator("#case-count")).to_have_text("8")
    page.locator('.shot-teaser').click()
    expect(page.locator('.shots figure')).to_have_count(2)
    for img in page.locator('.picture img').all():
        img.evaluate('image=>image.decode()')
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.locator('#screenshots').screenshot(path=f"/tmp/ghost-{width}.png")
    files=page.locator('.shots input')
    files.first.set_input_files(str(ROOT/'web/wiki-dec.png'))
    expect(page.locator('.picture').first).to_have_attribute('href',re.compile('^blob:'))
    expect(page.locator('#wiki-story')).to_be_hidden()
    expect(page.locator('.shots figcaption').first).to_be_hidden()
    files.last.set_input_files(dict(name='bad.png',mimeType='image/png',buffer=b'<html>'))
    expect(page.locator('.shots [role=status]').last).to_contain_text('Could not read')
    page.locator('#restore-shots').click()
    expect(page.locator('.picture').first).to_have_attribute('href','./wiki-jul.png')
    expect(page.locator('#wiki-story')).to_be_visible()
    assert not requests
    page.locator('#starters a').first.click()
    expect(page.locator("#saved-example h3")).to_have_count(3)
    page.reload()
    expect(page.locator("#target")).to_have_value("http://www.chebucto.ns.ca/")
    assert not requests
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.locator("#find-capture").click()
    expect(page.locator("#answer")).to_contain_text("20 days before")
    expect(page.locator("#capture-result a").first).to_have_attribute("href",sample["archived_snapshots"]["closest"]["url"].replace("http:","https:",1))
    page.locator("#target").fill("example.org/blog/post?a=1&b=2")
    expect(page.locator("#answer")).to_be_hidden()
    page.locator("#find-capture").click()
    expect(page.locator("#answer")).to_contain_text("no match")
    assert "%26b%3D2" in requests[-1]
    page.locator("#find-capture").click()
    expect(page.locator("#answer")).to_contain_text("lookup failed")
    page.locator("#batch-input").fill("example.org")
    page.locator("#batch-run").click()
    expect(page.locator("#batch-rows")).to_contain_text("lookup unavailable")
    page.goto(base+"#case=industry")
    expect(page.locator("#record-heading")).to_have_text("Industry Canada")
    page.locator('[data-case="health"]').click()
    expect(page.locator("#record-heading")).to_have_text("Health Canada")
    page.goto(base+"#url=https%3A%2F%2Fexample.org%2F")
    expect(page.locator("#target")).to_have_value("https://example.org/")
    page.goto(base+"old-web/#pictures")
    expect(page.locator('.gallery img')).to_have_count(4)
    for image in page.locator('.gallery img').all():
        image.evaluate('image=>image.decode()')
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.screenshot(path=f"/tmp/oldweb-{width}.png")
    slots=page.locator('.local-slot')
    expect(slots).to_have_count(15)
    slots.first.locator('input').set_input_files(str(ROOT/'web/yahoo.png'))
    expect(slots.first.locator('a')).to_have_attribute('href',re.compile('^blob:'))
    slots.nth(1).locator('input').set_input_files(str(ROOT/'web/cern.png'))
    expect(slots.nth(1).locator('a')).to_be_visible()
    slots.first.locator('button').click()
    expect(slots.first.locator('a')).to_be_hidden()
    expect(slots.nth(1).locator('a')).to_be_visible()
    page.reload()
    expect(page.locator('.local-image:visible')).to_have_count(0)
    assert len(requests)==4
    assert not errors,errors
    page.close()
    page=browser.new_page(java_script_enabled=False,viewport={"width":width,"height":900})
    page.goto(base+"old-web/")
    expect(page.locator(".year-grid article")).to_have_count(15)
    expect(page.locator(".gallery img")).to_have_count(4)
    expect(page.locator(".local-slot:visible")).to_have_count(0)
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.close()


if __name__=="__main__":
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=ROOT/"dist"))
    Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROME"))
        for width in (1200,320):
            exercise(browser,f"http://127.0.0.1:{server.server_port}/",width)
        browser.close()
    server.shutdown()
    print("Ghost Links browser checks passed")
