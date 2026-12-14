#!/usr/bin/env python3
"""Brand logos for the 'Now incubating' carousel -> site/img/brands/*.webp (transparent, trimmed, 2x the shown height).
usage: make_brand_logos.py <daydaynew.png> <bannixue.png>"""
import os, sys, cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site', 'img', 'brands')
H = 160  # px tall: sharp at up to 80 css px on 2x screens

def save(rgba, name):
    ys, xs = np.where(rgba[:, :, 3] > 8)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    w = round(rgba.shape[1] * H / rgba.shape[0])
    rgba = cv2.resize(rgba, (w, H), interpolation=cv2.INTER_AREA)
    path = os.path.join(OUT, name)
    cv2.imwrite(path, rgba, [cv2.IMWRITE_WEBP_QUALITY, 92])
    print(name, rgba.shape[1], 'x', rgba.shape[0], os.path.getsize(path), 'bytes')

# Daydaynew: round badge on white. Flood-fill the white from the edges, keep everything inside the red ring.
img = cv2.imread(sys.argv[1], cv2.IMREAD_COLOR)
h, w = img.shape[:2]
white = (img.min(axis=2) > 225).astype(np.uint8)
mask = np.zeros((h + 2, w + 2), np.uint8)
bg = white.copy()
for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
    if bg[seed[1], seed[0]] == 1:
        cv2.floodFill(bg, mask, seed, 2)
alpha = np.where(bg == 2, 0, 255).astype(np.uint8)
alpha = cv2.GaussianBlur(cv2.erode(alpha, np.ones((3, 3), np.uint8)), (3, 3), 0)
save(np.dstack([img, alpha]), 'daydaynew.webp')

# 伴你學: already transparent; keep only the mascot + wordmark (drops the generator watermark in the top corner).
img = cv2.imread(sys.argv[2], cv2.IMREAD_UNCHANGED)
a = (img[:, :, 3] > 8).astype(np.uint8)
n, lab, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(a, np.ones((61, 61), np.uint8)))
drop = [i for i in range(1, n) if stats[i, cv2.CC_STAT_TOP] + stats[i, cv2.CC_STAT_HEIGHT] < img.shape[0] * 0.12]  # watermark sits in the top strip
print('watermark parts dropped:', len(drop), 'kept:', n - 1 - len(drop))
img[:, :, 3] = np.where(np.isin(lab, drop), 0, img[:, :, 3])
save(img, 'bannixue.webp')
