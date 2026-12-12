#!/usr/bin/env python3
"""Build the Trize EN and zh intros with the globe-story-intro skill, then apply the site's look on top:
headings in Newsreader, the trize wordmark in Plex Sans, 10px buttons, and relative footer links in the same tab."""
import os, re, subprocess, sys
SKILL = '/root/.claude/skills/synced/c6ae0c2c-1398-4314-a18e-dace1399128e_553fae3b-d454-4257-a2ec-dbff5f517089/globe-story-intro'
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(os.path.dirname(HERE), 'src')
LOOK = """<style id="trize-look">
.chap h1,.chap h2,.how-h h2,.faq h2,.end h2{font-family:var(--latin);font-weight:560;font-stretch:78%;text-transform:uppercase;letter-spacing:-.005em;line-height:.98}
:lang(zh-HK) .chap h1,:lang(zh-HK) .chap h2,:lang(zh-HK) .how-h h2,:lang(zh-HK) .faq h2,:lang(zh-HK) .end h2{font-weight:600;font-stretch:100%;letter-spacing:.02em;line-height:1.24}
.brand .wm,.loader .wm{font-family:var(--sans);font-weight:700;letter-spacing:-.03em;margin-right:0;color:var(--highlight);text-transform:none}
.btn{border-radius:999px;text-transform:uppercase;letter-spacing:.02em;font-weight:600}
.btn-main{background:linear-gradient(180deg,#FFFFFF 0%,#F4F6F8 45%,#E1E5EA 100%);color:#111315;box-shadow:0 0 0 1.5px rgba(17,19,21,.16),0 8px 20px rgba(0,0,0,.25),inset 0 2px 1px #fff,inset 0 -4px 8px rgba(17,19,21,.1)}
.btn-main:hover{background:linear-gradient(180deg,#FFFFFF 0%,#EEF1F4 100%)}
.btn-line{background:rgba(255,255,255,.06);box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.4)}
.chapters button{text-transform:uppercase;letter-spacing:.06em}
.mk{border-radius:999px;padding:3px 10px}
.facts li{text-transform:uppercase;letter-spacing:.04em}
.skip .long{margin-right:.32em}
.chap h1{font-size:clamp(38px,4.9vw,70px)}
.chap h2{font-size:clamp(32px,3.9vw,56px)}
:lang(zh-HK) .chap h1{font-size:clamp(30px,3.9vw,54px)}
:lang(zh-HK) .chap h2{font-size:clamp(28px,3.4vw,46px)}
</style>
</head>"""
for lang, out in (('en', 'intro.html'), ('zh', 'intro-zh.html')):
    dst = os.path.join(SITE, out)
    r = subprocess.run([sys.executable, os.path.join(SKILL, 'scripts', 'build_intro.py'), os.path.join(HERE, f'intro.{lang}.json'), '-o', dst], capture_output=True, text=True)
    print(r.stdout.strip()); print(r.stderr.strip(), file=sys.stderr)
    if r.returncode: sys.exit(r.returncode)
    s = open(dst, encoding='utf-8').read()
    assert s.count('</head>') == 1
    s = s.replace('</head>', LOOK)
    # footer links to sibling pages: same tab, through introLink like the buttons
    s, n = re.subn(r'<a href="((?:index|intro|intro-zh)\.html[^"]*)" target="_blank" rel="noopener">', r'<a data-href="\1" href="\1">', s)
    print(f'{out}: look applied, {n} footer links made same-tab')
    open(dst, 'w', encoding='utf-8').write(s)
