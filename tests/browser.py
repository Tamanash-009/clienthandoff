from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import threading, tempfile, pathlib, json, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        super().end_headers()
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT/'dist')))
threading.Thread(target=server.serve_forever,daemon=True).start()
checks=[]
def check(condition,name):
    assert condition,name
    checks.append(name); print("PASS",name,flush=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True)
    page=context.new_page();page.set_default_timeout(120000);errors=[];requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.url))
    url=f'http://127.0.0.1:{server.server_port}/'
    page.goto(url);page.get_by_role('heading',name='Hand over the work. Keep the context.').wait_for()
    check(page.locator('#count').inner_text()=='0 / 0','fresh blank')
    page.get_by_role('button',name='Load fictional example').click()
    check(page.locator('#count').inner_text()=='5 / 8','demo 5/8')
    page.screenshot(path=str(ROOT/'docs/preview-desktop.png'),full_page=False,timeout=120000)
    page.get_by_role('button',name='Acceptance checks · 2').click()
    page.get_by_role('combobox',name='Status for Contact form delivery').select_option('passed')
    check(page.locator('#count').inner_text()=='6 / 8','acceptance changes count')
    page.get_by_role('button',name='Access & setup · 2').click()
    page.get_by_label('item',exact=True).fill('API config')
    page.get_by_label('placeholder',exact=True).fill('PUBLIC_API_URL')
    page.get_by_label('owner',exact=True).fill('Client technical lead')
    page.get_by_role('button',name='Add to access & setup').click()
    check(page.locator('#count').inner_text()=='6 / 9','actual add')
    page.get_by_role('button',name='Open issues · 1').click()
    page.get_by_role('combobox',name='Status for Footer copy').select_option('resolved')
    check(page.locator('#count').inner_text()=='7 / 9','issue resolution')
    page.reload();check(page.locator('#count').inner_text()=='7 / 9','reload persistence')
    with page.expect_download() as d:page.get_by_role('button',name='Download README').click()
    md=pathlib.Path(d.value.path()).read_text()
    check('PUBLIC\\_API\\_URL' in md and '7/9' in md,'actual markdown export')
    with page.expect_download() as d:page.get_by_role('button',name='Download checklist JSON').click()
    pkg=json.loads(pathlib.Path(d.value.path()).read_text());check(pkg['summary']['total']==9,'actual structured JSON')
    with page.expect_download() as d:page.get_by_role('button',name='Download backup').click()
    backup=pathlib.Path(d.value.path()).read_bytes()
    page.on('dialog',lambda d:d.accept())
    page.get_by_role('button',name='Start fresh').click();check(page.locator('#count').inner_text()=='0 / 0','new workspace')
    page.locator('#restore').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':backup})
    page.get_by_text('Backup restored.',exact=True).wait_for();check(page.locator('#count').inner_text()=='7 / 9','successful restore')
    page.locator('#restore').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{"version":2}'})
    page.get_by_text('Restore rejected.',exact=False).wait_for();check(page.locator('#count').inner_text()=='7 / 9','invalid import leaves state')
    page.evaluate("Promise.race([navigator.serviceWorker.ready.then(()=>true),new Promise((_,reject)=>setTimeout(()=>reject(Error('service worker timed out')),40000))])");page.reload()
    check(page.evaluate("Boolean(navigator.serviceWorker.controller)"),'service worker active')
    context.set_offline(True);page.reload();check(page.locator('#count').inner_text()=='7 / 9','offline reload')
    page.get_by_role('button',name='Open issues · 1').click();page.get_by_role('combobox',name='Status for Footer copy').select_option('open')
    check(page.locator('#count').inner_text()=='6 / 9','offline write')
    context.set_offline(False)
    for width in [320,390,768]:
        page.set_viewport_size({'width':width,'height':850})
        check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'no overflow {width}')
    page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Menu').click();check(page.locator('#menu').get_attribute('aria-expanded')=='true','mobile menu')
    page.screenshot(path=str(ROOT/'docs/preview-mobile.png'),full_page=False,timeout=120000)
    check(not errors,'no page errors');check(all(r.startswith(url) or r.startswith('blob:') for r in requests),'same origin only')
    context.close();browser.close()
server.shutdown();print(json.dumps({'passed':len(checks),'checks':checks},indent=2))
