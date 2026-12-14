import functools, http.server, socketserver, threading, sys
from playwright.sync_api import sync_playwright
import os; ROOT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'site')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    for name,w,h,lang in [('wide',1752,1100,'en'),('laptop',1280,800,'en'),('xga',1024,700,'zh'),('mobile',390,844,'zh'),('mobile-en',390,844,'en')]:
        p=b.new_page(viewport={'width':w,'height':h})
        errs=[]; p.on('pageerror',lambda e: errs.append(str(e)))
        p.goto(f'http://127.0.0.1:{port}/index.html?lang={lang}'); p.wait_for_load_state('networkidle'); p.wait_for_timeout(600)
        r=p.evaluate("""()=>{const i=document.querySelector('.incub').getBoundingClientRect(),c=document.querySelector('.hero-b .ctas').getBoundingClientRect(),h=document.querySelector('.hero-b').getBoundingClientRect();
          const li=document.querySelector('.incub li'); return {incTop:Math.round(i.top),incBottom:Math.round(i.bottom),ctaBottom:Math.round(c.bottom),heroBottom:Math.round(h.bottom),
          label:document.querySelector('.incub .ilbl').textContent,font:getComputedStyle(li).fontSize,weight:getComputedStyle(li).fontWeight,color:getComputedStyle(li).color,scrollW:document.documentElement.scrollWidth}}""")
        print(name,lang,r,errs)
        y=max(0,r['incTop']-420) if w>=1024 else max(0,r['incTop']-560)
        p.screenshot(path=f'{name}.png',clip={'x':0,'y':y,'width':w,'height':min(h,620 if w>=1024 else 760)})
    b.close()
