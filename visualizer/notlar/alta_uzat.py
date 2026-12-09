import sys, numpy as np, cv2
from PIL import Image
# The painted layers stop a little above the canvas bottom (a strip of sky is left under them).
# Stretch their last rows down to the bottom edge, so the cloth and the land flow on.
START=780
def stretch(path):
    im=Image.open(path).convert('RGBA'); a=np.asarray(im).copy()
    h,w=a.shape[:2]; al=a[...,3]
    lasts=[]
    for x in range(w):
        c=np.nonzero(al[START:,x]>128)[0]
        if len(c): lasts.append(START+int(c.max())+1)
    lasts=np.array(lasts); L=int(np.percentile(lasts,90))
    if L>=h-2: return f'{path}: already reaches the bottom ({L})'
    ys=np.arange(h,dtype=np.float32)
    src=np.where(ys<START,ys,START+(ys-START)*(L-START)/(h-START))
    mapy=np.repeat(src[:,None],w,1).astype(np.float32)
    mapx=np.repeat(np.arange(w,dtype=np.float32)[None,:],h,0)
    out=cv2.remap(a,mapx,mapy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    Image.fromarray(out,'RGBA').save(path); return f'{path}: stretched rows {START}..{L} to {h}'
for p in sys.argv[1:]: print(stretch(p))
