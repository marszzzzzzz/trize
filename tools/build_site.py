#!/usr/bin/env python3
"""src/index.src.html -> site/index.html. '<n>_u' means n pixels of the 1752-px reference designs; it becomes calc(var(--u)*n)."""
import os, re
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(root, 'src/index.src.html'), encoding='utf-8').read()
out, n = re.subn(r'(?<![\w.])(-?\d*\.?\d+)_u\b', r'calc(var(--u)*\1)', src)
open(os.path.join(root, 'site/index.html'), 'w', encoding='utf-8').write(out)
print(f'site/index.html built, {n} scaled values')
