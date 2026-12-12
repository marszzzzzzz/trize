import cv2, numpy as np, sys
W='/home/claude/trize/work/'; O='/home/claude/trize/plates/'
L=cv2.imread(W+'light.jpg'); D=cv2.imread(W+'dark.jpg')

def smooth_fill(img, mask, f=0.25):
    m=cv2.dilate(mask, np.ones((5,5),np.uint8))
    s=cv2.resize(img,None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
    ms=(cv2.resize(m,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_AREA)>0).astype(np.uint8)*255
    ms=cv2.dilate(ms,np.ones((3,3),np.uint8))
    fs=cv2.inpaint(s,ms,9,cv2.INPAINT_TELEA)
    fs=cv2.GaussianBlur(fs,(0,0),2)
    up=cv2.resize(fs,(img.shape[1],img.shape[0]),interpolation=cv2.INTER_CUBIC)
    a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),4)[...,None]
    out=img.astype(np.float32)*(1-a)+up.astype(np.float32)*a
    # film grain so fills don't look plastic
    g=np.random.default_rng(1).normal(0,2.2,img.shape[:2]).astype(np.float32)[...,None]
    out=out+g*a
    return np.clip(out,0,255).astype(np.uint8)

def nc_fill(img, mask, f=0.25, sigma=45):
    m=cv2.dilate(mask,np.ones((9,9),np.uint8))
    s=cv2.resize(img,None,fx=f,fy=f,interpolation=cv2.INTER_AREA).astype(np.float32)
    w=1-(cv2.resize(m,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_AREA)>0).astype(np.float32)
    num=cv2.GaussianBlur(s*w[...,None],(0,0),sigma); den=cv2.GaussianBlur(w,(0,0),sigma)[...,None]
    fill=num/np.maximum(den,1e-4)
    up=cv2.resize(fill,(img.shape[1],img.shape[0]),interpolation=cv2.INTER_CUBIC)
    a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),10)[...,None]
    g=np.random.default_rng(2).normal(0,2.0,img.shape[:2]).astype(np.float32)[...,None]
    out=img.astype(np.float32)*(1-a)+(up+g)*a
    return np.clip(out,0,255).astype(np.uint8)

def glyph_mask(img, box, light_text, k=31, th=28, dil=4):
    x0,y0,x1,y1=box
    g=cv2.cvtColor(img[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY)
    ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
    t=cv2.morphologyEx(g, cv2.MORPH_TOPHAT if light_text else cv2.MORPH_BLACKHAT, ker)
    m=(t>th).astype(np.uint8)*255
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*dil+1,2*dil+1)))
    full=np.zeros(img.shape[:2],np.uint8); full[y0:y1,x0:x1]=m; return full

def boxes(img, bs):
    m=np.zeros(img.shape[:2],np.uint8)
    for x0,y0,x1,y1 in bs: m[y0:y1,x0:x1]=255
    return m

def kill_vlines(img, xs, y0, y1, half=5):
    img=img.astype(np.float32)
    for x in xs:
        a,b=x-half,x+half
        for xx in range(a+1,b):
            t=(xx-a)/(b-a); img[y0:y1,xx]=img[y0:y1,a]*(1-t)+img[y0:y1,b]*t
    return np.clip(img,0,255).astype(np.uint8)

# ---------- light hero (0..1086) ----------
lh=L[:1086].copy()
big=boxes(lh,[(134,38,1616,158),(136,322,778,388),(132,816,470,912),(472,816,770,912)])
lh=smooth_fill(lh,big)
gm=glyph_mask(lh,(140,392,1296,646),False,th=24,dil=4)|glyph_mask(lh,(140,664,1250,790),False,th=22,dil=3)
lh=cv2.inpaint(lh,gm,7,cv2.INPAINT_TELEA)
lh=smooth_fill(lh,cv2.erode(gm,np.ones((3,3),np.uint8)),f=0.5)  # soften telea streaks inside glyph area
cv2.imwrite(O+'light-hero.png',lh)

# ---------- dark full (grid lines out) ----------
d=kill_vlines(D,(101,488,875,1263,1650),0,2336)
dh=d[:1162].copy()
big=boxes(dh,[(92,54,1660,172),(132,900,400,986),(398,900,662,986)])
dh=smooth_fill(dh,big)
gm=glyph_mask(dh,(140,350,350,392),True,th=30,dil=3)|glyph_mask(dh,(140,404,806,780),True,k=41,th=34,dil=4)|glyph_mask(dh,(140,798,560,880),True,th=26,dil=3)|glyph_mask(dh,(140,1096,220,1134),True,th=20,dil=3)|glyph_mask(dh,(1530,1096,1612,1134),True,th=20,dil=3)
dh=cv2.inpaint(dh,gm,7,cv2.INPAINT_TELEA)
dh=smooth_fill(dh,cv2.erode(gm,np.ones((3,3),np.uint8)),f=0.5)
cv2.imwrite(O+'dark-hero.png',dh)

# ---------- dark lower (1162..2336) ----------
dl=d[1162:].copy(); off=1162
bs=[(130,1232-off,400,1296-off),(100,1270-off,1650,1900-off),(130,1912-off,560,1978-off),(1520,1914-off,1625,1976-off),(100,1960-off,1650,2150-off),(380,2150-off,1380,2300-off),(0,2212-off,1752,2232-off)]
dl=nc_fill(dl,boxes(dl,bs))
cv2.imwrite(O+'dark-lower.png',dl)

# ---------- featured launch card interior + icons (light) ----------
fl=L[1800:2148,152:1598].copy()
fl=smooth_fill(fl,boxes(fl,[(12,206,540,336)]),f=0.5)
cv2.imwrite(O+'launch-card.png',fl)
for name,(x0,y0,x1,y1) in {'icon-globe':(230,1230,540,1500),'icon-rocket':(730,1230,1020,1500),'icon-hk':(1180,1230,1560,1500)}.items():
    ic=L[y0:y1,x0:x1].copy()
    h,w=ic.shape[:2]
    yy,xx=np.mgrid[0:h,0:w]; r=np.sqrt(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)
    a=np.clip((1.0-r)/0.18,0,1)  # feathered ellipse
    # make near-background pixels transparent too, keep the icon's shading
    bgc=np.median(np.concatenate([ic[:6].reshape(-1,3),ic[-6:].reshape(-1,3)]),axis=0)
    diff=np.abs(ic.astype(np.float32)-bgc).max(axis=2)
    a=a*np.clip(diff/22,0,1)**0.7
    rgba=np.dstack([ic,(a*255).astype(np.uint8)])
    cv2.imwrite(O+name+'.png',rgba)
print('done')
