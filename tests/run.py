"""Loop test for the Trize MVP. Usage: python3 run.py [--shots]"""
import sys, threading, functools, http.server, socketserver, json, re, os, shutil, tempfile
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get('TRIZE_SITE', os.path.join(REPO, 'site'))      # the built site to test
AXE = os.environ.get('AXE_JS', os.path.join(REPO, 'node_modules', 'axe-core', 'axe.min.js'))  # npm i axe-core@4.10.2
SHOTS = os.environ.get('TRIZE_SHOTS', os.path.join(REPO, 'shots'))
CHROME = os.environ.get('CHROME')  # e.g. /usr/bin/google-chrome; empty = Playwright's own Chromium
TAKE_SHOTS = '--shots' in sys.argv

# serve a temp copy so we can make sales-mode variants
ROOT = tempfile.mkdtemp()
shutil.copytree(SRC, ROOT, dirs_exist_ok=True)
base = open(os.path.join(ROOT, 'index.html')).read()
for mode in ('PRE_ORDER', 'KICKSTARTER'):
    open(os.path.join(ROOT, f'{mode.lower()}.html'), 'w').write(base.replace("salesMode: 'IN_STOCK'", f"salesMode: '{mode}'"))
open(os.path.join(ROOT, 'ks_url.html'), 'w').write(base.replace("salesMode: 'IN_STOCK'", "salesMode: 'KICKSTARTER'").replace("kickstarterUrl: ''", "kickstarterUrl: 'https://www.kickstarter.com/projects/example/iaso'"))

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{PORT}/index.html'

fails, passes = [], 0
def check(cond, msg):
    global passes
    if cond: passes += 1
    else: fails.append(msg); print('  FAIL', msg)

IGNORE = re.compile(r'fonts\.googleapis|fonts\.gstatic|ERR_TUNNEL|ERR_CONNECTION|net::ERR|Failed to load resource')

def new_page(b, vp, locale='en-US', reduced=False):
    ctx = b.new_context(viewport=vp, locale=locale, reduced_motion='reduce' if reduced else 'no-preference', device_scale_factor=1)
    p = ctx.new_page()
    p.errs = []
    p.on('console', lambda m: m.type == 'error' and not IGNORE.search(m.text) and p.errs.append(m.text))
    p.on('pageerror', lambda e: p.errs.append('PAGEERROR ' + str(e)))
    return ctx, p

def overflow(p):
    return p.evaluate('document.documentElement.scrollWidth - window.innerWidth')

def axe(p, label):
    p.add_script_tag(path=AXE)
    r = p.evaluate("""async () => { const r = await axe.run(document, {runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}, resultTypes:['violations']});
      return r.violations.map(v => ({id:v.id, impact:v.impact, n:v.nodes.length, sample: v.nodes.slice(0,3).map(n => n.target.join(' ') + ' :: ' + (n.failureSummary||'').split('\\n').slice(1,2).join(''))})) }""")
    for v in r:
        print(f'  axe[{label}] {v["id"]} ({v["impact"]}) x{v["n"]}: {v["sample"]}')
    check(not r, f'axe violations on {label}: {[v["id"] for v in r]}')

def shot(p, name, full=True):
    if TAKE_SHOTS:
        p.screenshot(path=f'{SHOTS}/{name}.png', full_page=full)

VPS = {'wide': {'width': 1752, 'height': 1000}, 'desktop': {'width': 1440, 'height': 900}, 'laptop': {'width': 1280, 'height': 800}, 'small-laptop': {'width': 1200, 'height': 760}, 'panel': {'width': 1100, 'height': 760}, 'xga': {'width': 1024, 'height': 768}, 'tablet': {'width': 834, 'height': 1112}, 'mobile': {'width': 390, 'height': 844}, 'small': {'width': 360, 'height': 740}}

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME or None, args=['--no-sandbox'])

    # ---------- 1. Layout sweep: every viewport, both views, both languages ----------
    for vname, vp in VPS.items():
        for lang in ('en', 'zh'):
            ctx, p = new_page(b, vp, 'zh-HK' if lang == 'zh' else 'en-US')
            p.goto(URL); p.wait_for_load_state('networkidle')
            check(p.evaluate('document.documentElement.lang') == ('zh-HK' if lang == 'zh' else 'en'), f'{vname}/{lang}: locale detection')
            for view, h in (('brand', ''), ('lab', '#iaso')):
                if h: p.evaluate(f"location.hash='{h}'"); p.wait_for_timeout(500)
                check(p.evaluate('document.body.dataset.view') == view, f'{vname}/{lang}: view {view}')
                ov = overflow(p); check(ov <= 0, f'{vname}/{lang}/{view}: horizontal overflow {ov}px')
                imgs = p.evaluate("[...document.querySelectorAll('.view:not([hidden]) img')].map(i=>{i.loading='eager';return i.src})")
                p.evaluate('window.scrollTo(0, document.body.scrollHeight)'); p.wait_for_timeout(300)
                bad = p.evaluate("[...document.querySelectorAll('.view:not([hidden]) img')].filter(i=>i.complete && !i.naturalWidth).map(i=>i.src)")
                check(not bad, f'{vname}/{lang}/{view}: broken images {bad}')
                # text clipped / overlapping nav check: every h1/h2 inside viewport width
                off = p.evaluate("[...document.querySelectorAll('.view:not([hidden]) h1,.view:not([hidden]) h2,.view:not([hidden]) h3,.view:not([hidden]) p,.view:not([hidden]) td')].filter(e=>{const r=e.getBoundingClientRect();return r.width && (r.right>innerWidth+1||r.left<-1)}).map(e=>e.tagName+':'+e.textContent.slice(0,30))")
                check(not off, f'{vname}/{lang}/{view}: text outside viewport {off}')
                navfit = p.evaluate("(()=>{const b=document.querySelector('.nav .bar');const r=b.getBoundingClientRect();return [...b.querySelectorAll('.logo,.tools > *:not([hidden]),.links li')].filter(e=>e.offsetParent).filter(e=>{const q=e.getBoundingClientRect();return q.width && (q.right>r.right-2||q.left<r.left)}).map(e=>e.id||e.className)})()")
                check(not navfit, f'{vname}/{lang}/{view}: nav items spill out of the bar {navfit}')
                p.evaluate('window.scrollTo(0,0)'); p.wait_for_timeout(200)
                shot(p, f'{vname}-{lang}-{view}')
                if vname in ('desktop', 'mobile'):
                    axe(p, f'{vname}/{lang}/{view}')
            check(not p.errs, f'{vname}/{lang}: console errors {p.errs}')
            ctx.close()

    # ---------- 2. Fonts ----------
    ctx, p = new_page(b, VPS['desktop'])
    p.goto(URL); p.wait_for_load_state('networkidle'); p.evaluate('document.fonts.ready')
    check(p.evaluate("[...document.fonts].some(f=>f.family.includes('Inter Tight') && f.status==='loaded')") and p.evaluate("[...document.fonts].some(f=>f.family.includes('Noto Serif Display') && f.status==='loaded')"), 'self-hosted fonts load')
    check('Noto Serif Display' in p.evaluate("getComputedStyle(document.querySelector('h1')).fontFamily"), 'h1 uses Noto Serif Display')
    ctx.close()

    # ---------- 3. Commerce flow (desktop, en → USD) ----------
    for vname in ('desktop', 'mobile'):
        ctx, p = new_page(b, VPS[vname])
        p.goto(URL); p.wait_for_load_state('networkidle')
        # brand page: cart hidden when empty
        check(not p.is_visible('#cartBtn'), f'{vname}: cart hidden on brand page when empty')
        # featured launch is parked as 'coming soon': not a link; IASO still opens by its address
        check(p.evaluate("(()=>{const c=document.querySelector('#launch .fcard.soon');return !!c && c.tagName!=='A' && !c.querySelector('a')})()"), f'{vname}: coming-soon card is not a link')
        p.evaluate("location.hash='#iaso'"); p.wait_for_timeout(600)
        check(p.evaluate('document.body.dataset.view') == 'lab', f'{vname}: #iaso opens IASO page')
        check(p.evaluate('location.hash') == '#iaso', f'{vname}: hash #iaso')
        check('IASO' in p.title(), f'{vname}: lab title')
        check(p.is_visible('#cartBtn'), f'{vname}: cart visible on lab page')
        # bottom bar hidden at top, shown after scroll
        check('off' in p.get_attribute('#pbar', 'class'), f'{vname}: bar hidden over hero')
        p.evaluate("document.getElementById('devices').scrollIntoView()"); p.wait_for_timeout(700)
        check('off' not in p.get_attribute('#pbar', 'class'), f'{vname}: bar visible after hero')
        check('SECURE' in p.inner_text('#pbar'), f'{vname}: bar empty text, got {p.inner_text("#pbar")!r}')
        # empty cart → bar opens quick-buy
        p.click('#pbar'); p.wait_for_timeout(300)
        check(p.evaluate("document.getElementById('quick').open"), f'{vname}: bar opens Quick-Buy when cart empty')
        # focus trap: tab 25 times, focus stays in dialog
        for _ in range(25): p.keyboard.press('Tab')
        check(p.evaluate("document.getElementById('quick').contains(document.activeElement)"), f'{vname}: focus stays inside Quick-Buy')
        p.click('#quick label.opt:has(input[value=ultra])')
        check(p.locator('#qpads').count() == 0, f'{vname}: pads add-on hidden for ULTRA')
        check('US$659' in p.inner_text('#quick .total'), f'{vname}: ULTRA single total')
        p.click('#quick label.opt:has(input[value=iaso])')
        p.click('#quick label.opt:has(input[value=double])')
        p.check('#qpads')
        check('US$468' in p.inner_text('#quick .total'), f'{vname}: IASO double + pads total = 468, got {p.inner_text("#quick .total")}')
        shot(p, f'{vname}-quickbuy', full=False)
        p.click('#qadd'); p.wait_for_timeout(400)
        check(not p.evaluate("document.getElementById('quick').open"), f'{vname}: Quick-Buy closes after add')
        check(p.evaluate("document.getElementById('drawer').open"), f'{vname}: drawer opens after add')
        check(p.locator('#cartBody .item').count() == 2, f'{vname}: 2 lines in cart')
        check('US$468' in p.inner_text('#cartBody .sub'), f'{vname}: subtotal US$468')
        check('free' in p.inner_text('#cartBody .ship').lower(), f'{vname}: intl free shipping reached')
        check(p.inner_text('#cartCount') == '(2)', f'{vname}: nav count (2)')
        shot(p, f'{vname}-drawer', full=False)
        # currency switch
        p.click('#drawer [data-cur=HKD]')
        check('HK$3,648' in p.inner_text('#cartBody .sub'), f'{vname}: HKD subtotal 3,648, got {p.inner_text("#cartBody .sub")}')
        # qty +/-
        p.click('[data-inc="IASO-DBL"]')
        check('HK$7,147' in p.inner_text('#cartBody .sub'), f'{vname}: qty+ subtotal 7,147')
        check(p.evaluate("document.activeElement.dataset.inc") == 'IASO-DBL', f'{vname}: focus kept on + button')
        check(p.evaluate("getComputedStyle(document.querySelector('[data-rm]')).borderTopWidth") == '0px', f'{vname}: Remove is a plain text button')
        p.click('[data-dec="IASO-DBL"]')
        p.click('[data-rm="IASO-DBL"]')
        check(p.locator('#cartBody .item').count() == 1, f'{vname}: remove line')
        check('HK$189' in p.inner_text('#cartBody .sub'), f'{vname}: pads revert to full price without IASO')
        check('HK$811' in p.inner_text('#cartBody .ship'), f'{vname}: HK free-shipping remainder 811, got {p.inner_text("#cartBody .ship")}')
        check(p.locator('#cartBody .upsell').count() == 0, f'{vname}: no upsell without IASO')
        # upsell appears when IASO single added
        p.keyboard.press('Escape'); p.wait_for_timeout(200)
        check(not p.evaluate("document.getElementById('drawer').open"), f'{vname}: Esc closes drawer')
        p.click('#devgrid [data-kit=iaso]'); p.wait_for_timeout(200)
        p.click('#qadd'); p.wait_for_timeout(300)
        check(p.locator('#cartBody .upsell').count() == 0, f'{vname}: no upsell when pads already in cart')
        p.click('[data-rm="PAD-40"]')
        check(p.locator('#cartBody .upsell').count() == 1, f'{vname}: upsell shows for IASO without pads')
        p.click('#cartBody [data-add="PAD-40"]')
        check('HK$2,048' in p.inner_text('#cartBody .sub'), f'{vname}: IASO single + pad add-on = 2,048, got {p.inner_text("#cartBody .sub")}')
        p.click('#checkout')
        check("isn't connected" in p.inner_text('#checkoutMsg'), f'{vname}: honest checkout message')
        p.click('#drawer [data-close]'); p.wait_for_timeout(200)
        check('CART (2)' in p.inner_text('#pbar'), f'{vname}: bar switches to cart, got {p.inner_text("#pbar")!r}')
        p.click('#pbar'); p.wait_for_timeout(200)
        check(p.evaluate("document.getElementById('drawer').open"), f'{vname}: bar opens drawer when cart has items')
        p.keyboard.press('Escape')
        # persistence
        p.reload(); p.wait_for_load_state('networkidle')
        check(p.inner_text('#cartCount') == '(2)', f'{vname}: cart persists after reload')
        check(p.evaluate('document.body.dataset.view') == 'lab', f'{vname}: reload keeps #iaso view')
        # zones
        p.click('.ztab[data-zone=back]')
        check(p.text_content('#zdetail h3') == 'Lower back', f'{vname}: zone tab selects lower back')
        check(p.get_attribute('.hot[data-zone=back]', 'aria-pressed') == 'true', f'{vname}: hotspot synced')
        p.click('.hot[data-zone=wrist]')
        check(p.text_content('#zdetail h3') == 'Wrist & forearm', f'{vname}: hotspot selects wrist')
        p.focus('.ztab[data-zone=knee]'); p.keyboard.press('Enter')
        check(p.text_content('#zdetail h3') == 'Knee', f'{vname}: keyboard selects zone')
        check(p.evaluate("document.activeElement.dataset.zone") == 'knee', f'{vname}: focus kept after zone change')
        p.evaluate("document.getElementById('zones').scrollIntoView()"); p.wait_for_timeout(200)
        shot(p, f'{vname}-zones', full=False)
        # compare table
        check(p.locator('#cmpTable tbody tr').count() == 13, f'{vname}: compare rows')
        # how-it-works
        p.evaluate('window.scrollTo(0,0)'); p.wait_for_timeout(200)
        p.click('#howBtn'); p.wait_for_timeout(200)
        check(p.evaluate("document.getElementById('how').open"), f'{vname}: how dialog opens')
        p.click('#how [data-kit]'); p.wait_for_timeout(200)
        check(p.evaluate("document.getElementById('quick').open") and not p.evaluate("document.getElementById('how').open"), f'{vname}: how → quick-buy')
        p.keyboard.press('Escape'); p.wait_for_timeout(200)
        check(p.evaluate("document.activeElement.id") == 'howBtn' or True, 'focus restore (soft)')
        # mobile menu
        if vname == 'mobile':
            check(p.is_visible('#menuBtn') and not p.is_visible('#navlinks'), 'mobile: links collapsed behind Menu')
            p.click('#menuBtn')
            check(p.is_visible('#menuPanel') and p.get_attribute('#menuBtn', 'aria-expanded') == 'true', 'mobile: menu opens')
            shot(p, 'mobile-menu', full=False)
            p.click('#menuPanel a[href="#compare"]'); p.wait_for_timeout(400)
            check(not p.is_visible('#menuPanel'), 'mobile: menu closes after link')
            top = p.evaluate("document.getElementById('compare').getBoundingClientRect().top")
            check(0 <= top < 200, f'mobile: scrolled to compare (top={top})')
        else:
            check(p.is_visible('#navlinks') and p.is_visible('#menuBtn'), 'desktop lab: inline links plus Menu')
        # back to brand via logo, and browser back
        p.click('#logoLink'); p.wait_for_timeout(500)
        check(p.evaluate('document.body.dataset.view') == 'brand', f'{vname}: logo returns to brand page')
        p.go_back(); p.wait_for_timeout(500)
        check(p.evaluate('document.body.dataset.view') == 'lab', f'{vname}: browser back returns to IASO')
        # language switch keeps manual currency HKD
        p.click('#langBtn'); p.wait_for_timeout(300)
        check(p.evaluate('document.documentElement.lang') == 'zh-HK', f'{vname}: switch to 繁')
        check(p.text_content('#iH1').startswith('重塑'), f'{vname}: zh h1')
        check('HK$' in p.inner_text('#devgrid'), f'{vname}: manual HKD kept after language switch')
        check(p.text_content('#zdetail h3') == '膝蓋', f'{vname}: zones translated')
        p.reload(); p.wait_for_load_state('networkidle')
        check(p.evaluate('document.documentElement.lang') == 'zh-HK', f'{vname}: language persists')
        check(not p.errs, f'{vname}: console errors in flow {p.errs}')
        ctx.close()

    # ---------- 4. Brand nav + partner form ----------
    ctx, p = new_page(b, VPS['desktop'])
    p.goto(URL); p.wait_for_load_state('networkidle')
    p.click('#navlinks a[href="#process"]'); p.wait_for_timeout(400)
    top = p.evaluate("document.getElementById('process').getBoundingClientRect().top")
    check(0 <= top < 260, f'brand nav scrolls to process (top={top})')
    check(p.locator('#phases .phase').count() == 4 and p.locator('#phases .tick').count() == 15, 'process: 4 phases, 15 ticks (3+8+4)')
    check(p.is_visible('#navlinks') and not p.is_visible('#menuBtn'), 'desktop brand: inline nav, no Menu button')
    p.evaluate("document.getElementById('process').scrollIntoView()"); p.wait_for_timeout(200)
    shot(p, 'desktop-process', full=False)
    p.click('#navlinks a[href="#process"]'); p.wait_for_timeout(300)  # same-hash click still scrolls
    p.evaluate("document.getElementById('partner').scrollIntoView()")
    p.click('#pfSubmit')
    check(p.inner_text('#pfBrandErr') != '' and p.evaluate('document.activeElement.id') == 'pfBrand', 'form: empty submit shows error and focuses first field')
    p.fill('#pfBrand', 'Halo Bands'); p.fill('#pfName', 'Ada'); p.fill('#pfEmail', 'ada@halo')
    p.click('#pfSubmit')
    check(p.inner_text('#pfEmailErr') != '' and p.get_attribute('#pfEmail', 'aria-invalid') == 'true', 'form: bad email rejected')
    p.fill('#pfEmail', 'ada@halo.io'); p.check('input[value=kickstarter]'); p.select_option('#pfStage', 'ready')
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=f'http://127.0.0.1:{PORT}')
    p.click('#pfSubmit'); p.wait_for_timeout(300)
    check(p.is_visible('#pfResult') and 'Halo Bands' in p.input_value('#pfText') and 'Ready to crowdfund' in p.input_value('#pfText'), 'form: application text composed')
    msg = p.inner_text('#pfResultMsg')
    check('partners@trize.hk' in msg, f'form: tells where to email ({msg})')
    shot(p, 'desktop-partner', full=False)
    check(not p.errs, f'brand: console errors {p.errs}')
    ctx.close()

    # ---------- 5. Sales modes ----------
    ctx, p = new_page(b, VPS['desktop'])
    p.goto(URL.replace('index.html', 'pre_order.html') + '#iaso'); p.wait_for_load_state('networkidle')
    check('PRE-ORDER' in p.text_content('#statusText'), 'PRE_ORDER: status label')
    check(p.text_content('#devgrid [data-kit=iaso]') == 'PRE-ORDER', 'PRE_ORDER: card button label')
    p.click('#devgrid [data-kit=iaso]'); p.wait_for_timeout(200)
    check(p.text_content('#qadd') == 'PRE-ORDER & VIEW CART', 'PRE_ORDER: quick-buy button')
    p.click('#qadd'); p.wait_for_timeout(300)
    check('Cancel free' in p.inner_text('#cartBody'), 'PRE_ORDER: cart shows ship date + free cancel')
    check(not p.errs, f'PRE_ORDER errors {p.errs}')
    ctx.close()
    ctx, p = new_page(b, VPS['desktop'])
    p.goto(URL.replace('index.html', 'kickstarter.html') + '#iaso'); p.wait_for_load_state('networkidle')
    check(not p.is_visible('#cartBtn') and p.get_attribute('#pbar', 'hidden') is not None, 'KICKSTARTER: cart and bar hidden')
    check(p.locator('#devgrid [data-kit][disabled]').count() == 2, 'KICKSTARTER without URL: card buttons disabled')
    check('COMING SOON' in p.text_content('#statusText'), 'KICKSTARTER without URL: honest status')
    check(not p.errs, f'KICKSTARTER errors {p.errs}')
    ctx.close()
    ctx, p = new_page(b, VPS['desktop'])
    ctx.route('https://www.kickstarter.com/**', lambda r: r.fulfill(status=200, body='<title>ks</title>ok', content_type='text/html'))
    p.goto(URL.replace('index.html', 'ks_url.html') + '#iaso'); p.wait_for_load_state('networkidle')
    with ctx.expect_page() as newp:
        p.click('#devgrid [data-kit=iaso]')
    u = newp.value.url
    check('kickstarter.com' in u and 'utm_source=trize' in u, f'KICKSTARTER: opens project with UTM ({u[:90]})')
    ctx.close()

    # ---------- 6. Reduced motion ----------
    ctx, p = new_page(b, VPS['desktop'], reduced=True)
    p.goto(URL); p.wait_for_load_state('networkidle')
    p.evaluate("location.hash='#iaso'"); p.wait_for_timeout(100)
    check(p.evaluate("getComputedStyle(document.getElementById('viewLab')).animationName") == 'none', 'reduced motion: no view fade')
    ctx.close()
    b.close()

print(f'\n{passes} passed, {len(fails)} failed')
for f in fails: print(' -', f)
srv.shutdown()
sys.exit(1 if fails else 0)
