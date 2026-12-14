"""Phone/tablet spacing check for every view: text overlapping pictures or other text, pictures crowding the
heading under them (< 12px), and sideways overflow. Usage: python3 tests/collide.py  (CHROME env optional)"""
import functools, http.server, socketserver, threading, os, json
from playwright.sync_api import sync_playwright
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=os.path.join(REPO, 'site'))); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
JS = r"""() => {
  const vis = e => { const s = getComputedStyle(e); if (s.visibility === 'hidden' || s.display === 'none' || +s.opacity === 0) return false;
    for (let a = e; a; a = a.parentElement) { const t = getComputedStyle(a); if (t.position === 'fixed' || a.getAttribute('aria-hidden') === 'true' || a.tagName === 'DIALOG' || a.hidden) return false; } return true; };
  const box = e => { const r = e.getBoundingClientRect(); return {l: r.left, t: r.top + scrollY, r: r.right, b: r.bottom + scrollY}; };
  const ink = e => { const g = document.createRange(); let L = 1e9, T = 1e9, R = -1e9, B = -1e9, n = 0;
    for (const c of e.childNodes) if (c.nodeType === 3 && c.textContent.trim()) { g.selectNodeContents(c); for (const q of g.getClientRects()) { if (q.width < 1) continue; n++; L = Math.min(L, q.left); T = Math.min(T, q.top + scrollY); R = Math.max(R, q.right); B = Math.max(B, q.bottom + scrollY); } }
    return n ? {l: L, t: T, r: R, b: B} : null; };
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '') + (e.textContent.trim() ? ' "' + e.textContent.trim().slice(0, 28) + '"' : (e.alt ? ' [' + e.alt.slice(0, 20) + ']' : ''));
  const texts = [...document.querySelectorAll('body *')].filter(e => vis(e) && [...e.childNodes].some(c => c.nodeType === 3 && c.textContent.trim())).map(e => ({e, b: ink(e)})).filter(x => x.b);
  const imgs = [...document.querySelectorAll('img')].filter(e => vis(e) && e.getBoundingClientRect().width > 24).map(e => ({e, b: box(e)}));
  const hit = (a, b, m = 1) => Math.min(a.r, b.r) - Math.max(a.l, b.l) > m && Math.min(a.b, b.b) - Math.max(a.t, b.t) > m;
  const out = [];
  for (const i of imgs) for (const t of texts) if (!i.e.contains(t.e) && hit(i.b, t.b, 2)) out.push(['text over picture', name(t.e), name(i.e)]);
  const lines = e => { const g = document.createRange(), L = []; for (const c of e.childNodes) if (c.nodeType === 3 && c.textContent.trim()) { g.selectNodeContents(c); for (const q of g.getClientRects()) if (q.width >= 1) L.push({l: q.left, t: q.top + scrollY, r: q.right, b: q.bottom + scrollY}); } return L; };
  for (const t of texts) t.L = lines(t.e);
  for (let x = 0; x < texts.length; x++) for (let y = x + 1; y < texts.length; y++) { const A = texts[x], B = texts[y];
    if (A.e.contains(B.e) || B.e.contains(A.e) || !hit(A.b, B.b, 2)) continue;
    if (A.L.some(a => B.L.some(c => hit(a, c, 2)))) out.push(['text over text', name(A.e), name(B.e)]); }
  // a phrase split across lines inside a short inline label (footer meta, chips)
  for (const t of texts) if (getComputedStyle(t.e).display === 'inline' && t.e.textContent.trim().length < 40 && t.L.length > 1 && new Set(t.L.map(q => Math.round(q.t))).size > 1 && t.e.parentElement && getComputedStyle(t.e.parentElement).display !== 'inline' && t.e.parentElement.children.length > 2) out.push(['phrase split over lines', name(t.e), '']);
  // stacked blocks inside cards that touch (< 8px apart)
  for (const c of document.querySelectorAll('.gcard,.dcard,.fcard,.card')) { if (!vis(c)) continue; const kids = [...c.children].filter(k => vis(k) && getComputedStyle(k).position !== 'absolute').map(k => ({k, b: box(k)})).filter(x => x.b.r - x.b.l > 0);
    for (let i = 0; i + 1 < kids.length; i++) { const g = kids[i + 1].b.t - kids[i].b.b; if (g < 8 && kids[i + 1].b.t > kids[i].b.t + 4 && Math.min(kids[i].b.r, kids[i+1].b.r) > Math.max(kids[i].b.l, kids[i+1].b.l)) out.push(['blocks touch (' + Math.round(g) + 'px)', name(kids[i].k), name(kids[i + 1].k)]); } }
  for (const i of imgs) { const below = texts.filter(t => t.b.t >= i.b.t && t.b.l < i.b.r && t.b.r > i.b.l).sort((p, q) => p.b.t - q.b.t)[0];
    if (below && below.b.t - i.b.b < 12 && below.b.t - i.b.b > -400 && /^H[1-4]$/.test(below.e.tagName)) out.push(['picture crowds heading (' + Math.round(below.b.t - i.b.b) + 'px)', name(i.e), name(below.e)]); }
  const over = document.documentElement.scrollWidth - innerWidth; if (over > 0) out.push(['sideways overflow ' + over + 'px', '', '']);
  return out; }"""
views = [('brand', ''), ('iaso', '#iaso')]
found = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox'])
    for w, h in ((360, 780), (370, 800), (390, 844), (834, 1112), (1024, 768)):
        for lang in ('en', 'zh'):
            for v, hsh in views:
                p = b.new_page(viewport={'width': w, 'height': h})
                p.goto(f'http://127.0.0.1:{port}/index.html?lang={lang}{hsh}'); p.wait_for_load_state('networkidle'); p.wait_for_timeout(500)
                p.evaluate("document.querySelectorAll('.reveal,[data-reveal]').forEach(e=>e.classList.add('in'))")
                p.wait_for_timeout(200)
                r = p.evaluate(JS)
                for x in r: print(f'{w} {lang} {v}: {x[0]} | {x[1]} | {x[2]}')
                found += len(r); p.close()
    b.close()
print('issues:', found)
