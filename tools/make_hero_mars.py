#!/usr/bin/env python3
"""Homepage hero: the empty studio (site/img/hero-room.webp) and a silver planet Mars (site/img/hero-mars.webp).
usage: make_hero_mars.py <light-hero.png|webp with the man> <mars-2048.webp>
Mars map: NASA / JPL / USGS Viking MDIM 2.1 colour mosaic (public domain), 2048px copy from github.com/johnmorrisdotca/wakusei-planets."""
import os, sys, cv2, numpy as np
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site', 'img')
src = cv2.imread(sys.argv[1], cv2.IMREAD_COLOR).astype(np.float32)
H, W = src.shape[:2]
rng = np.random.default_rng(4)

# ---------- 1. the room without the man ----------
X0, X1 = 1270, 1452              # columns rebuilt around him
Y0, Y1 = 380, 912
room = src.copy()
# below the window sill: blend each row between the clean columns on his left and right, following the floor's slight slope
xs = np.arange(X0, X1)
t = ((xs - X0) / (X1 - 1 - X0))[None, :, None]; t = t * t * (3 - 2 * t)
L = src[Y0:Y1, X0 - 10:X0].mean(1); R = src[Y0:Y1, X1:X1 + 8].mean(1)
L = cv2.GaussianBlur(L[:, None], (1, 7), 0)[:, 0]; R = cv2.GaussianBlur(R[:, None], (1, 7), 0)[:, 0]
sm = np.clip((np.arange(Y0, Y1) - 640) / 12, 0, 1) * np.clip((782 - np.arange(Y0, Y1)) / 14, 0, 1)   # plain wall under the sill: no streaks
L += (cv2.GaussianBlur(L[:, None], (1, 61), 0)[:, 0] - L) * sm[:, None]; R += (cv2.GaussianBlur(R[:, None], (1, 61), 0)[:, 0] - R) * sm[:, None]
patch = L[:, None] * (1 - t) + R[:, None] * t
# the window: glass, frame, crossbar and sill redrawn where he stood, in the colours of the part still visible
glass = np.median(src[480:600, 1428:1440].reshape(-1, 3), 0); frame = np.median(src[470:620, 1446:1451].reshape(-1, 3), 0)
wall = np.median(src[400:640, 1292:1304].reshape(-1, 3), 0)
win = np.zeros((H, W, 3), np.float32); S = 4
def poly(img, pts, c): cv2.fillPoly(img, [np.round(np.array(pts, np.float32) * 16).astype(np.int32)], [float(v) for v in c], cv2.LINE_AA, 4)
win[:] = wall
poly(win, [(1312, 380), (1460, 330), (1460, 646), (1312, 640)], frame)
for a in ([(1318, 380), (1342, 370), (1342, 457), (1318, 463)], [(1351, 366), (1441, 336), (1441, 429), (1351, 454)],
          [(1318, 474), (1342, 468), (1342, 634), (1318, 632)], [(1351, 465), (1441, 440), (1441, 640), (1351, 635)]):
    poly(win, a, glass)
win = cv2.GaussianBlur(win, (0, 0), 1.6)
wm = np.zeros((H, W), np.float32); poly(wm3 := np.zeros((H, W, 3), np.float32), [(1300, 300), (1460, 300), (1460, 650), (1300, 644)], (1, 1, 1)); wm = cv2.GaussianBlur(wm3, (0, 0), 3)
full = src.copy(); full[Y0:Y1, X0:X1] = patch
full = full * (1 - wm) + win * wm
# soft edge mask of the man (+ the red neck glow), wide enough to leave no outline
m = np.zeros((H, W), np.uint8)
man = [(1338, 420), (1336, 402), (1360, 394), (1395, 394), (1402, 412), (1398, 470), (1424, 492), (1432, 640), (1428, 672), (1418, 720), (1410, 838), (1440, 868), (1440, 886),
       (1400, 890), (1368, 880), (1352, 896), (1306, 896), (1304, 690), (1290, 640), (1284, 610), (1288, 500), (1304, 482), (1344, 468)]
cv2.fillPoly(m, [np.array(man, np.int32)], 255)
m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
m = cv2.GaussianBlur(m, (0, 0), 3.2).astype(np.float32)[..., None] / 255
room = src * (1 - m) + full * m
# his long shadow on the floor: replace by the floor above and below it
sh = np.zeros((H, W), np.uint8); cv2.fillPoly(sh, [np.array([(930, 925), (1310, 872), (1345, 886), (1345, 905), (930, 962)], np.int32)], 255)
sh = cv2.GaussianBlur(sh, (0, 0), 9).astype(np.float32)[..., None] / 255
soft = cv2.GaussianBlur(cv2.inpaint(np.clip(room, 0, 255).astype(np.uint8), (sh[..., 0] > .15).astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA), (0, 0), 7).astype(np.float32)
room = room * (1 - sh) + soft * sh
# a little mist where he stood, as in the rest of the photo, plus the soft shadow of the floating planet
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
mist = .34 * np.exp(-(((xx - 1350) / 150) ** 2 + ((yy - 700) / 150) ** 2))[..., None]
room = room * (1 - mist) + np.array([238, 236, 233], np.float32) * mist
shade = .17 * np.exp(-(((xx - 1440) / 190) ** 2 + ((yy - 905) / 24) ** 2) ** .9)[..., None]
room = room * (1 - shade)
room += rng.normal(0, .8, (H, W, 1)).astype(np.float32) * m
cv2.imwrite(os.path.join(OUT, 'hero-room.webp'), np.clip(room, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 84])

# ---------- 2. Mars in the site's silver ----------
tex = cv2.imread(sys.argv[2], cv2.IMREAD_COLOR); th, tw = tex.shape[:2]
N, PAD = 880, 60; T = N + 2 * PAD; r = N / 2; c = T / 2 - .5
Y, X = np.mgrid[0:T, 0:T].astype(np.float32); X = (X - c) / r; Y = (Y - c) / r
d = np.sqrt(X * X + Y * Y); Z = np.sqrt(np.clip(1 - d * d, 0, 1))
tilt, lat0, lon0 = np.radians(-16), np.radians(12), np.radians(-52)   # Valles Marineris and the dark northern plain face the viewer, north cap on top
u = X * np.cos(tilt) - Y * np.sin(tilt); v = -(X * np.sin(tilt) + Y * np.cos(tilt))
lat = np.arcsin(np.clip(v * np.cos(lat0) + Z * np.sin(lat0), -1, 1)); lon = lon0 + np.arctan2(u, Z * np.cos(lat0) - v * np.sin(lat0))
mx = ((lon / (2 * np.pi) + .5) % 1 * tw).astype(np.float32); my = ((.5 - lat / np.pi) * th).astype(np.float32)
g = (.45 * tex[..., 1] + .35 * tex[..., 2] + .2 * tex[..., 0]).astype(np.float32)
fine = g - cv2.GaussianBlur(g, (0, 0), 3); broad = cv2.GaussianBlur(g, (0, 0), 1.2) - cv2.GaussianBlur(g[th // 6:-th // 6], (0, 0), 90).mean()
alb = cv2.remap(np.clip(broad * 1.9, -88, 90) + fine * .85, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
light = np.array([.62, -.52, .59]); light /= np.linalg.norm(light)     # from the windows, upper right
lam = np.clip(X * light[0] + Y * light[1] + Z * light[2], -1, 1); lit = np.clip((lam + .30) / 1.30, 0, 1) ** 1.25
val = 52 + 168 * lit + alb * (.22 + .80 * lit)
fres = (1 - Z) ** 3
val = val * (1 - .55 * fres) + (150 + 100 * lit) * .55 * fres          # thin bright air at the limb
spec = np.clip(X * .42 + Y * -.36 + Z * .83, 0, 1) ** 26; val += 22 * spec   # satin metal sheen
val = np.clip(val, 0, 255) / 255
dark, mid, hi = np.array([92, 82, 72.]), np.array([176, 168, 159.]), np.array([252, 250, 248.])  # BGR cool silver ramp
v3 = np.maximum(val, .22)[..., None]; rgb = np.where(v3 < .55, dark + (mid - dark) * (v3 - .22) / .33, mid + (hi - mid) * (v3 - .55) / .45)
rgb = np.clip(rgb, 46, 255)
mistp = (.30 * np.clip((Y + .1 - .35 * X) / 1.1, 0, 1) ** 1.6)[..., None]; rgb = rgb * (1 - mistp) + np.array([236, 233, 229.]) * mistp  # sinks into the haze, lower left
disc = np.clip((1 - d) * r + .5, 0, 1)
halo = np.where(d >= 1, .5 * np.exp(-(d - 1) / .035) * np.clip(.35 + .75 * (X * .62 - Y * .52) / np.maximum(d, 1e-3), 0, 1), 0)
halo *= np.clip((T / 2 / r - d) / .05, 0, 1)
A = disc + (1 - disc) * halo; col_ = (rgb * disc[..., None] + 255 * ((1 - disc) * halo)[..., None]) / np.maximum(A, 1e-4)[..., None]
out = np.dstack([np.clip(col_, 0, 255), A * 255]).astype(np.uint8)
out = cv2.resize(out, (900, 900), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(OUT, 'hero-mars.webp'), out, [cv2.IMWRITE_WEBP_QUALITY, 80])
for f in ('hero-room.webp', 'hero-mars.webp'): print(f, os.path.getsize(os.path.join(OUT, f)))
