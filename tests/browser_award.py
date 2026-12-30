"""Optional browser check for the offline panel preview (Playwright + Chromium).
Requires generated preview, never use private workout data. Writes captures to runtime only.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
url=(ROOT/'runtime/golden-grot-preview.html').as_uri()
out=ROOT/'runtime'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox','--single-process','--no-zygote','--disable-gpu'])
    page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    errors=[]; external=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda req:external.append(req.url) if req.url.startswith(('http:','https:')) else None)
    page.goto(url)
    assert page.locator('#data-badge').inner_text()=='FICTIONAL PREVIEW'
    assert page.locator('#award-coverage').inner_text()=='95% connected track time'
    assert 'frederick' in page.locator('#route-kind').inner_text().lower()
    assert page.locator('#map-tiles image[data-topomap]').count()==1
    page.locator('#award-slow').click()
    assert page.locator('#award-split').inner_text()=='Km 5'
    assert '2:00 watch-paused' in page.locator('#award-slow-note').inner_text()
    assert page.locator('#award-distance').inner_text()!='—'
    assert page.locator('#award-burro-hr').inner_text()!='—'
    assert 'SIMULATED ONLY' in page.locator('#award-companion-note').inner_text()
    page.screenshot(path=out/'award-slow-preview.png',full_page=True)
    page.locator('#award-pause').click()
    assert page.locator('#replay-label').inner_text()=='WATCH PAUSED'
    assert page.locator('#award-distance').inner_text()=='—'
    page.screenshot(path=out/'award-pause-preview.png',full_page=True)
    page.locator('#award-gap').click()
    assert page.locator('#replay-label').inner_text()=='GPS GAP'
    assert page.locator('#award-distance').inner_text()=='—'
    assert page.locator('#award-hr').inner_text()!='—'
    assert page.locator('#award-burro-hr').inner_text()=='—'
    page.screenshot(path=out/'award-gap-preview.png',full_page=True)
    # Select a time at late end of missing HR span; exercise keyboard input on the range control.
    page.locator('#seek').evaluate("(e)=>{e.value=String(3390/4920*1000);e.dispatchEvent(new Event('input',{bubbles:true}));}")
    assert page.locator('#award-hr').inner_text()=='—'
    page.locator('#scenario').select_option('classic')
    assert page.locator('#award-coverage').inner_text()=='97% connected track time'
    assert 'vail' in page.locator('#route-kind').inner_text().lower()
    assert page.locator('#award-distance').inner_text()!='—'
    page.locator('#award-slow').click()
    page.screenshot(path=out/'award-classic-preview.png',full_page=True)
    mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=1,has_touch=True,reduced_motion='reduce')
    mobile.goto(url)
    assert mobile.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    mobile.locator('#award-gap').click()
    assert mobile.locator('#replay-label').inner_text()=='GPS GAP'
    mobile.screenshot(path=out/'award-mobile-preview.png',full_page=True)
    assert not errors,errors
    assert not external,external
    browser.close()
print('PASS desktop and mobile. Both fictional fixtures; cursor, gap, pause, HR missing, and scenario switch; no network requests or page errors.')
