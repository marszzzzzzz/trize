"""Screenshot the site at the reference width (1752) and blend with the two reference images for a fidelity check."""
import sys, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
ROOT='/home/claude/trize/src'; OUT='/home/claude/trize/shots/'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
refs={'brand':('/home/claude/trize/work/light.jpg',''),'lab':('/home/claude/trize/work/dark.jpg','#iaso')}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--hide-scrollbars'])
    for name,(ref,h) in refs.items():
        p=b.new_page(viewport={'width':1752,'height':2336},locale='en-US')
        p.goto(f'http://127.0.0.1:{port}/index.html{h}'); p.wait_for_load_state('networkidle'); p.evaluate('document.fonts.ready'); p.wait_for_timeout(600)
        if name=='lab': p.evaluate("document.getElementById('pbar').classList.remove('off')")
        p.screenshot(path=OUT+f'cmp-{name}.png',full_page=False)
        a=Image.open(OUT+f'cmp-{name}.png').convert('RGB'); r=Image.open(ref).convert('RGB').resize(a.size)
        Image.blend(r,a,0.5).resize((876,1168)).save(OUT+f'blend-{name}.jpg',quality=80)
        side=Image.new('RGB',(1752,1168)); side.paste(r.resize((876,1168)),(0,0)); side.paste(a.resize((876,1168)),(876,0)); side.save(OUT+f'side-{name}.jpg',quality=80)
    b.close()
srv.shutdown(); print('ok')
