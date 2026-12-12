"""Measure text rows/clusters in the reference and in our render at the same 1752 scale; print both."""
import cv2, numpy as np, sys
REG = {
 'brand': {'ref':'/home/claude/trize/work/light.jpg','me':'/home/claude/trize/shots/cmp-brand.png','dark':True,'r':[
   ('nav text',(330,70,1600,122),'x'),('eyebrow',(150,338,770,370),'x'),('H1',(146,395,1300,650),'y'),('lede',(146,664,1150,800),'y'),
   ('eco label',(146,1160,700,1215),'y'),('card1 text',(170,1525,600,1680),'y'),('feat title',(170,2005,700,2135),'y')]},
 'lab': {'ref':'/home/claude/trize/work/dark.jpg','me':'/home/claude/trize/shots/cmp-lab.png','dark':False,'r':[
   ('nav text',(400,92,1640,136),'x'),('kicker',(146,345,420,398),'y'),('H1',(140,400,820,790),'y'),('lede',(146,795,700,885),'y'),
   ('dev label',(146,1240,500,1292),'y'),('card1 text',(170,1660,620,1840),'y'),('spec label',(146,1925,560,1968),'y'),('chip1 text',(160,2010,480,2100),'y'),('bar text',(440,2195,1310,2252),'x')]}}
def runs(img, box, dark, axis, th=55, gap=22):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)[box[1]:box[3],box[0]:box[2]]
    ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31))
    t=cv2.morphologyEx(g, cv2.MORPH_BLACKHAT if dark else cv2.MORPH_TOPHAT, ker)>th
    if axis=='y':
        on=t.sum(1)>3; out=[]; s=None
        for i,v in enumerate(list(on)+[False]):
            if v and s is None: s=i
            if not v and s is not None:
                if i-s>5:
                    xs=np.where(t[s:i].sum(0)>0)[0]; out.append(f'y{s+box[1]}-{i-1+box[1]}(h{i-s}) x{xs.min()+box[0]}-{xs.max()+box[0]}')
                s=None
        return out
    cols=t.sum(0)>0; out=[]; s=None; last=None
    for i,v in enumerate(list(cols)+[False]*(gap+1)):
        if v:
            if s is None: s=i
            last=i
        elif s is not None and i-last>gap:
            rows=np.where(t[:,s:last+1].sum(1)>0)[0]
            if last-s>6: out.append(f'x{s+box[0]}-{last+box[0]}')
            s=None
    return out
for page in sys.argv[1:] or ['brand','lab']:
    c=REG[page]; R=cv2.imread(c['ref']); M=cv2.imread(c['me'])
    print('=====',page)
    for name,box,axis in c['r']:
        print(f'{name:12s} REF', runs(R,box,c['dark'],axis)); print(f'{"":12s} ME ', runs(M,box,c['dark'],axis))
