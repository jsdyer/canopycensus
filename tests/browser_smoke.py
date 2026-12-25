"""Check the published path, a custom mobile query and a static saved result."""
import json
import os
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def street_checks(page, url, screenshots):
    data = json.loads((ROOT/'web/data/vancouver.json').read_text())
    def counts(label, genus):
        rows = [(data['species'][t][1].split(' ')[0], n) for _,s,t,n,*_ in data['rows']
                if data['streets'][s]==label]
        return sum(n for g,n in rows if g==genus), sum(n for g,n in rows)
    for width in (320, 1280):
        page.set_viewport_size({'width':width, 'height':900})
        page.goto(url+'#maple-change')
        page.wait_for_selector('#maple-change details[open]')
        assert 'Endeavor Elm' in page.inner_text('#maple-change')
        assert '154 of 415' in page.inner_text('#maple-change')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.goto(url+'#streets')
        page.wait_for_selector('#sign-game')
        records = [counts(street, 'Acer') for street in ['Maple St','Oak St']]
        assert page.locator('.sign-result strong').all_text_contents()==[f'{n:,}' for n,_ in records]
        assert 'opendata.vancouver.ca' in page.locator('.sign-notes a').get_attribute('href')
        page.click('#street-share')
        assert 'measure=share' in page.url
        assert page.locator('.sign-result strong').all_text_contents()==[f'{100*n/t:.1f}%' for n,t in records]
        page.locator('#streets').screenshot(animations='disabled', path=screenshots/f'streets-{width}.png')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.click('#next-sign')
        assert page.locator('.sign').last.input_value()=='Spruce St'
        page.select_option('#street-genus','Picea')
        page.click('#street-count')
        page.reload()
        page.wait_for_selector('#sign-game')
        n,total=counts('Spruce St','Picea')
        assert page.locator('.sign-result strong').last.inner_text()==f'{n:,}'
        page.locator('.sign-result').last.click()
        page.wait_for_selector('#tree-match a')
        assert 'street=Spruce+St' in page.url and 'genus=Picea' in page.url
        assert f'{n:,} matching' in page.inner_text('#summary')
        assert f'of {total:,} records in Spruce St' in page.inner_text('#summary')
        page.click('#tree-match a')
        page.locator('.all-street').last.click()
        page.wait_for_selector('#tree-match a')
        assert f'{total:,} matching' in page.inner_text('#summary')
        assert page.locator('#records td:first-child').first.inner_text()=='Spruce St'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.click('#reset')
        assert 'street=' not in page.url and page.locator('#tree-match').inner_text()==''


def main():
    name = json.loads((ROOT/'tool.json').read_text())['id']
    examples = json.loads((ROOT/'config/explorer.json').read_text())['examples']
    screenshots = ROOT/'browser-checks'
    screenshots.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        (Path(tmp)/name).symlink_to(ROOT/'dist',target_is_directory=True)
        server = ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=tmp))
        Thread(target=server.serve_forever,daemon=True).start()
        url = f'http://127.0.0.1:{server.server_port}/{name}/'
        try:
            with sync_playwright() as client:
                browser = client.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None)
                page = browser.new_page(viewport={'width':1280,'height':950})
                errors = []
                page.on('pageerror',lambda error: errors.append(str(error)))
                street_checks(page, url, screenshots)
                page.set_viewport_size({'width':1280,'height':950})
                page.goto(url)
                page.wait_for_function("document.querySelector('#extra').options.length > 1")
                assert page.locator('#records tr').count()
                assert page.locator('#q').input_value() == examples[0]['q']
                page.screenshot(path=screenshots/'desktop.png')
                assert page.locator(".specimens a").count()==4
                assert page.locator(".specimens a").last.get_attribute("href")==f"/{name}/results/{examples[-1]['slug']}/"
                page.locator("#reset").click()
                assert not page.locator("#q").input_value() and not page.locator("#extra").input_value()
                assert page.locator("#records tr").count() and "?city=vancouver" in page.url
                page.set_viewport_size({'width':390,'height':844})
                city = examples[-1]['city']
                page.locator('#city').select_option(city)
                page.wait_for_function("!document.querySelector('#coverage').textContent.includes('Loading')")
                page.locator('#q').fill('no-such-counter-or-tree')
                page.get_by_role('button',name='Search',exact=True).click()
                assert page.locator('#records tr').count()==0
                page.locator('#q').fill(examples[-1]['q'])
                page.get_by_role('button',name='Search',exact=True).click()
                page.wait_for_selector('#records tr')
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                page.select_option('#fruit-filter','yes')
                assert 'fruit=yes' in page.url
                page.select_option('#extra','Chappelle')
                assert 'Chappelle' in page.locator('#summary').inner_text()
                assert 'Yes' in page.locator('#records tr').first.inner_text()
                assert 'Edmonton' in page.locator('#genus-results').inner_text()
                page.reload()
                page.wait_for_function("document.querySelector('#extra').value === 'Chappelle'")
                assert page.locator('#fruit-filter').input_value()=='yes'
                page.screenshot(path=screenshots/'mobile.png')
                page.route('**/plantatlas/data/canonical-names.json',lambda r:r.fulfill(json={'9053':'Populus tremuloides'}))
                page.goto(url+'?city=edmonton&species=Populus+tremuloides&q=Private#search')
                assert page.locator('#tree-match a').get_attribute('href')=='/plantatlas/?taxon=9053&species=Populus+tremuloides&province=AB#native'
                assert page.locator('#records tr').count()>0
                saved=browser.new_context(java_script_enabled=False).new_page()
                saved.goto(url+'results/'+examples[-1]['slug']+'/')
                assert saved.locator('#records tr').count()>0
                assert saved.locator('h1').inner_text()==examples[-1]['title']
                assert 'Chappelle' in saved.locator('table').last.inner_text()
                # Montréal saved views share the exact genus filter and provide reciprocal language links.
                page.goto(url+'results/montreal-maple-trees/')
                assert page.locator('a[hreflang="fr-CA"]').count()==1
                assert 'genus=Acer' in page.get_by_role('link',name='Explore all matching records').get_attribute('href')
                page.get_by_role('link',name='Explore all matching records').click()
                page.wait_for_function("document.querySelector('#tree-match').textContent.includes('Botanical genus: Acer')")
                assert 'genus=Acer' in page.url
                assert page.locator('#records tr').count()
                page.locator('#reset').click()
                assert 'genus=Acer' not in page.url
                for width in (390, 1280):
                    page.set_viewport_size({'width':width,'height':900})
                    page.goto(url+'results/montreal-maple-trees/')
                    page.locator('a[hreflang="fr-CA"]').click()
                    page.wait_for_function("!document.querySelector('#reset').hidden")
                    assert page.locator('html').get_attribute('lang')=='fr-CA'
                    assert page.locator('#records tr').count()==25
                    assert 'érables recensés' in page.locator('#summary').inner_text()
                    assert 'Érable argenté' in page.locator('#records tr').first.inner_text()
                    assert page.locator('#prev').is_disabled()
                    page.locator('#next').click()
                    assert '26' in page.locator('#range').inner_text()
                    page.locator('#prev').click()
                    page.locator('#extra').select_option('Le Plateau-Mont-Royal')
                    page.locator('#q').fill('la fontaine')
                    page.get_by_role('button',name='Rechercher',exact=True).click()
                    assert 'La Fontaine' in page.locator('#records tr').first.inner_text()
                    assert page.locator('#records tr').count()>0
                    page.locator('#q').fill('definitely-no-tree-123')
                    page.get_by_role('button',name='Rechercher',exact=True).click()
                    assert page.locator('#records tr').count()==0
                    assert 'Aucun érable' in page.locator('#fr-status').inner_text()
                    page.locator('#reset').click()
                    assert page.locator('#records tr').count()==25
                    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                    assert page.locator('.borough-table tbody tr').count() > 0
                    page.screenshot(path=screenshots/f'montreal-fr-{width}.png')
                for width in (360, 1200):
                    page.set_viewport_size({'width':width,'height':880})
                    page.goto(url)
                    page.locator('.walk-invite a').click()
                    page.locator('#walk-band').wait_for()
                    assert '47 municipal' in page.locator('#walk-total').inner_text()
                    page.locator('.walk-clue input').first.check()
                    assert '1 of 4' in page.locator('#walk-score').inner_text()
                    for index,total in [('0',12), ('1',42)]:
                        page.select_option('#walk-band', index)
                        assert f'{total} municipal' in page.locator('#walk-total').inner_text()
                    page.locator('#walk-reset').click()
                    assert '0 of 4' in page.locator('#walk-score').inner_text()
                    assert 'segment=362' in page.locator('.walk-map').get_attribute('href')
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert not errors,errors
                browser.close()
        finally:
            server.shutdown()
            server.server_close()

if __name__=='__main__':
    main()
