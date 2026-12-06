"""Headless CI smoke checks for the local browser explorer; no external sessions."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1280,'height':1000})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((root/'index.html').as_uri())
    assert 'HR 0.969' in page.locator('#estimate').inner_text()
    page.locator('#measure').select_option('RR')
    assert 'RR 0.973' in page.locator('#estimate').inner_text()
    page.locator('#tau').fill('0.2');page.locator('#tau').dispatch_event('change')
    assert '0.973' not in page.locator('#estimate').inner_text()
    for x in page.locator('#trials input').all(): x.uncheck()
    assert 'Select at least one' in page.locator('#error').inner_text()
    for x in page.locator('#trials input').all(): x.check()
    assert page.locator('#error').inner_text()==''
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate('document.documentElement.scrollWidth')==390
    assert page.locator('img').evaluate('(e)=>e.complete && e.naturalWidth>0')
    assert not errors,errors
    browser.close()
print('Browser smoke checks PASS: HR/RR, tau, empty selection, restoration, mobile width, image, JS errors')
