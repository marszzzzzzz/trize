#!/usr/bin/env python3
"""Build the Trize EN and zh globe intros with the globe-story-intro skill, then dress them in the site's
light brand mode: misty photo ground, floating glass pill nav with the chrome Trize logo, hairline grid,
'01 / 04' editorial numbering, glass offer panel and cards, white glossy pill buttons, green LED status."""
import os, re, subprocess, sys
SKILL = os.environ.get('GLOBE_SKILL', '/root/.claude/skills/synced/c6ae0c2c-1398-4314-a18e-dace1399128e_553fae3b-d454-4257-a2ec-dbff5f517089/globe-story-intro')
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(os.path.dirname(HERE), 'site')
LOGO = ('<svg class="tlogo" viewBox="0 0 196 56" aria-hidden="true"><defs><linearGradient id="tchr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C9D0D7"/>'
        '<stop offset=".45" stop-color="#7C8691"/><stop offset=".55" stop-color="#B3BBC4"/><stop offset="1" stop-color="#58626C"/></linearGradient><linearGradient id="tchr2" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#C2C9D0"/><stop offset=".5" stop-color="#6B7580"/><stop offset="1" stop-color="#AEB6BF"/></linearGradient></defs>'
        '<rect x="3" y="5" width="46" height="46" rx="9" fill="none" stroke="url(#tchr2)" stroke-width="2.4"/><ellipse cx="19.5" cy="28" rx="10.5" ry="18.5" fill="none" stroke="url(#tchr2)" stroke-width="3"/>'
        '<ellipse cx="32.5" cy="28" rx="10.5" ry="18.5" fill="none" stroke="url(#tchr2)" stroke-width="3"/><text x="60" y="43" font-family="Inter Tight,Inter,system-ui,sans-serif" font-weight="700" font-size="46" letter-spacing="-1.5" fill="url(#tchr)" stroke="rgba(60,66,72,.35)" stroke-width=".8">trize</text></svg>')
LOOK = """<style id="trize-look">
/* ground: misty film photo under a silver veil, white halation behind the globe */
html{background:linear-gradient(180deg,rgba(244,246,248,.78) 0%,rgba(226,231,236,.86) 100%),url(img/light-hero.webp) 70% 30%/cover fixed #E9EDF0}
body{color:#111315;background:radial-gradient(52% 58% at 72% 44%,rgba(255,255,255,.92) 0%,rgba(255,255,255,.35) 45%,rgba(255,255,255,0) 72%)}
.vlines{position:fixed;inset:0;z-index:1;pointer-events:none}
.vlines div{position:relative;height:100%;width:min(100%,1752px);margin-inline:auto}
.vlines i{position:absolute;top:0;bottom:0;width:1px;background:rgba(17,19,21,.07)}
@media (max-width:719px){.vlines{display:none}}
/* floating frosted pill nav, as on the site */
.nav{top:14px;left:max(14px,calc((100% - 1460px)/2));right:max(14px,calc((100% - 1460px)/2));padding:8px 10px 8px 20px;border-radius:24px;background:rgba(240,243,246,.58);-webkit-backdrop-filter:blur(20px) saturate(140%);backdrop-filter:blur(20px) saturate(140%);border:2px solid rgba(255,255,255,.9);box-shadow:0 0 0 1px rgba(17,19,21,.06),0 12px 32px rgba(17,19,21,.10),inset 0 1px 0 #fff}
.nav.solid{background:rgba(240,243,246,.9)}
.brand{align-items:center}
.tlogo{height:34px;width:auto;filter:drop-shadow(0 1px 0 rgba(255,255,255,.7))}
.loader .tlogo{height:48px}
.brand .zh{color:#3F4750}
.chapters button{color:#56606B}
.chapters button.on{color:#111315}
.chapters button i{background:rgba(17,19,21,.12)}
.chapters button i b{background:#111315}
/* type: condensed uppercase editorial serif, sans UI */
.chap h1,.chap h2,.how-h h2,.faq h2,.end h2{font-family:var(--latin);font-weight:600;font-stretch:72%;text-transform:uppercase;letter-spacing:-.01em;line-height:.98;color:#0E1012}
:lang(zh-HK) .chap h1,:lang(zh-HK) .chap h2,:lang(zh-HK) .how-h h2,:lang(zh-HK) .faq h2,:lang(zh-HK) .end h2{font-weight:600;font-stretch:100%;letter-spacing:.02em;line-height:1.24}
.chap h1{font-size:clamp(38px,4.9vw,70px)}
.chap h2{font-size:clamp(32px,3.9vw,56px)}
:lang(zh-HK) .chap h1{font-size:clamp(30px,3.9vw,54px)}
:lang(zh-HK) .chap h2{font-size:clamp(28px,3.4vw,46px)}
.chap p{color:#2E353C}
.chap .ch-n{font-family:var(--sans);font-weight:600;font-size:15px;letter-spacing:.04em;color:#56606B}
.facts li{text-transform:uppercase;letter-spacing:.04em;color:#111315}
.facts li::before{background:#111315}
.status{color:#111315}
.status i{background:#18B866;box-shadow:none}
/* globe labels: frosted pills */
.mk{border-radius:999px;padding:3px 10px;background:rgba(255,255,255,.72);border-color:rgba(255,255,255,.95);color:#111315;box-shadow:0 2px 8px rgba(17,19,21,.10)}
.mk.hub{background:#111315;border-color:#111315;color:#fff}
/* buttons: white glossy pills / glass outline */
.btn{border-radius:999px;text-transform:uppercase;letter-spacing:.02em;font-weight:600}
.btn-main{background:linear-gradient(180deg,#FFFFFF 0%,#F4F6F8 45%,#E1E5EA 100%);color:#111315;box-shadow:0 0 0 1.5px rgba(17,19,21,.16),0 8px 20px rgba(17,19,21,.16),inset 0 2px 1px #fff,inset 0 -4px 8px rgba(17,19,21,.1)}
.btn-main:hover{background:linear-gradient(180deg,#FFFFFF 0%,#EEF1F4 100%)}
.btn-line{color:#111315;background:rgba(255,255,255,.4);box-shadow:inset 0 0 0 1.5px rgba(17,19,21,.22)}
.btn-line:hover{background:rgba(255,255,255,.7)}
.skip .long{margin-right:.32em}
@media (max-width:899px),(max-aspect-ratio:19/20){.chapters{gap:0}.chapters button{min-width:24px;min-height:24px;padding:14px 3px}}
@media (max-width:479px){.brand .zh{display:none}.nav{gap:8px;padding-left:14px;padding-right:8px}.nav .skip{padding-left:12px;padding-right:12px}.tlogo{height:30px}}
@media (max-width:379px){.chapters{visibility:hidden}}
.chap h1,.chap h2,.how-h h2,.faq h2,.end h2,.qa h3,.steps h3{text-wrap:balance}
.chap p,.steps p,.faq p,.end p{text-wrap:pretty}
/* offer chapter: frosted glass panel */
.chap-last .chap-in{background:rgba(255,255,255,.55);-webkit-backdrop-filter:blur(16px) saturate(120%);backdrop-filter:blur(16px) saturate(120%);border:2px solid rgba(255,255,255,.9);border-radius:28px;box-shadow:0 0 0 1px rgba(17,19,21,.06),0 16px 40px rgba(17,19,21,.10),inset 0 2px 2px #fff}
/* phones: the template drops this panel's padding, so give the glass panel its own inset */
@media (max-width:599px),(max-aspect-ratio:19/20){.chap-last .chap-in{padding:22px 20px 24px}.cta{flex-wrap:wrap;gap:10px}.cta .btn{flex:1 1 auto;padding:0 18px;font-size:14px}}
/* after section: light brand page with glass cards */
.after{background:linear-gradient(180deg,#EEF1F3 0%,#E3E7EB 100%);color:#111315}
.steps li,.faq-list>*{background:rgba(255,255,255,.55);border:2px solid rgba(255,255,255,.9);border-radius:24px;padding:22px 22px 24px;box-shadow:0 0 0 1px rgba(17,19,21,.06),0 12px 30px rgba(17,19,21,.07),inset 0 2px 2px #fff}
.steps::before,.steps li::before{display:none}
.steps{row-gap:16px}
.sn{background:#fff;box-shadow:inset 0 0 0 1.5px #2A3036;color:#111315;font-family:var(--latin)}
.steps h3,.faq h3{text-transform:uppercase;letter-spacing:.02em}
</style>
</head>"""
GRID = '<div class="vlines" aria-hidden="true"><div><i style="left:5.77%"></i><i style="left:27.86%"></i><i style="left:49.94%"></i><i style="left:72.09%"></i><i style="left:94.18%"></i></div></div>'
for lang, out in (('en', 'intro.html'), ('zh', 'intro-zh.html')):
    dst = os.path.join(SITE, out)
    r = subprocess.run([sys.executable, os.path.join(SKILL, 'scripts', 'build_intro.py'), os.path.join(HERE, f'intro.{lang}.json'), '-o', dst], capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[0] if r.stdout.strip() else ''); print(r.stderr.strip(), file=sys.stderr)
    if r.returncode: sys.exit(r.returncode)
    s = open(dst, encoding='utf-8').read()
    assert s.count('</head>') == 1
    links = f'<link rel="canonical" href="https://trize.shop/{out}">\n' + ''.join(
        f'<link rel="alternate" hreflang="{h}" href="https://trize.shop/{f}">\n' for h, f in (('en', 'intro.html'), ('zh-Hant-HK', 'intro-zh.html'), ('x-default', 'intro.html')))
    s = s.replace('</head>', links + LOOK)
    s = s.replace("fill=&#x27;%23111315&#x27;/%3E%3Ctext", "fill=&#x27;%23E9EDF0&#x27;/%3E%3Ctext").replace("fill=&#x27;%232A3036&#x27;%3Et%3C", "fill=&#x27;%23111315&#x27;%3Et%3C")  # light tab icon
    s, n1 = re.subn(r'<a href="((?:index|intro|intro-zh)\.html[^"]*)" target="_blank" rel="noopener">', r'<a data-href="\1" href="\1">', s)
    cnt = iter(range(1, 20))
    def logo(_):
        i = next(cnt)
        return LOGO.replace('tchr2', f'tlB{i}').replace('tchr', f'tlA{i}')
    s, n2 = re.subn(r'<span class="wm">[^<]*</span>', logo, s)
    total = len(re.findall(r'<span class="ch-n" aria-hidden="true">\d+</span>', s))
    s, n3 = re.subn(r'(<span class="ch-n" aria-hidden="true">)(\d+)(</span>)', lambda m: f'{m.group(1)}{m.group(2)} / {total:02d}{m.group(3)}', s)
    s, n4 = re.subn(r'(<canvas id="gl"[^>]*></canvas>)', r'\1' + GRID, s)
    print(f'{out}: look applied; {n1} footer links same-tab, {n2} logos, {n3} chapter indices, {n4} grid')
    open(dst, 'w', encoding='utf-8').write(s)
