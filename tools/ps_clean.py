import cv2,glob,os,re,numpy as np
P="output/Ascention/sarangapani-pathala-srinivasan/flow"
for f in sorted(glob.glob(P+"/original/*.jpg")):
    n=re.search(r"ps_(\d\d)",os.path.basename(f)).group(1)
    im=cv2.imread(f);h,w=im.shape[:2]
    cx,cy=w-113,h-113; R=40
    win=im[cy-R:cy+R,cx-R:cx+R].astype(np.float32).mean(2)
    sp=(win>np.median(win)+18).astype(np.uint8)*255
    sp=cv2.dilate(sp,np.ones((7,7),np.uint8))
    box=np.zeros((2*R,2*R),np.uint8);box[R-27:R+27,R-27:R+27]=255
    m=cv2.bitwise_or(sp,box)
    m=cv2.bitwise_and(m,cv2.dilate(box,np.ones((13,13),np.uint8)))
    ring=(cv2.dilate(m,np.ones((9,9),np.uint8))>0)&(m==0)
    cur=im[cy-R:cy+R,cx-R:cx+R].astype(np.float32)
    best=None
    for dx,dy in [(-130,0),(-100,-60),(0,-130),(-170,0),(-60,-100),(-100,60),(-200,-40),(0,-90)]:
        src=im[cy-R+dy:cy+R+dy,cx-R+dx:cx+R+dx].astype(np.float32)
        err=np.abs(src-cur)[ring].mean()
        if best is None or err<best[0]: best=(err,src)
    src=best[1]
    a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),4)[...,None]
    a=np.clip(a*1.6,0,1)
    # colour match: shift patch mean to ring mean
    src=src+(cur[ring].mean(0)-src[ring].mean(0))
    out=im.copy().astype(np.float32)
    out[cy-R:cy+R,cx-R:cx+R]=cur*(1-a)+src*a
    cv2.imwrite(f"{P}/ps_{n}.jpg",np.clip(out,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
