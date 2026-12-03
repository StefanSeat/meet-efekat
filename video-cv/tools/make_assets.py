import numpy as np, random
from PIL import Image, ImageFilter, ImageOps, ImageDraw, ImageFont, ImageEnhance
from rembg import remove, new_session
from scipy import ndimage
P='public/'
YEL=(255,201,40,255)
def largest(im):
    a=np.array(im)[...,3]>100; lab,n=ndimage.label(a)
    if n==0: return im
    keep=lab==(np.argmax(ndimage.sum(a,lab,range(1,n+1)))+1); keep=ndimage.binary_fill_holes(keep)
    arr=np.array(im); arr[...,3]=np.where(keep,arr[...,3],0); im=Image.fromarray(arr); return im.crop(im.getbbox())
def vox_cut(src,name,session):
    im=Image.open(src).convert('RGB')
    out=largest(remove(im,session=session))
    rgb=out.convert('RGB'); a=out.split()[3]
    g=ImageOps.grayscale(rgb); g=ImageOps.autocontrast(g,cutoff=1); g=ImageEnhance.Contrast(g).enhance(1.25)
    # paper-print look: slight warm tone + grain
    arr=np.array(g,float); arr+=np.random.default_rng(1).normal(0,7,arr.shape)
    g=Image.fromarray(np.clip(arr,0,255).astype('uint8'))
    toned=ImageOps.colorize(g,black=(22,20,18),white=(250,246,236)).convert('RGBA'); toned.putalpha(a)
    r=max(10,int(max(out.size)*0.022)); pad=r*2
    big=Image.new('RGBA',(out.width+pad*2,out.height+pad*2),(0,0,0,0))
    A=Image.new('L',big.size,0); A.paste(a.point(lambda v:255 if v>128 else 0),(pad,pad))
    border=A.filter(ImageFilter.MaxFilter(r*2+1)).filter(ImageFilter.GaussianBlur(1.2))
    y=Image.new('RGBA',big.size,YEL); y.putalpha(border); big=Image.alpha_composite(big,y)
    t=Image.new('RGBA',big.size,(0,0,0,0)); t.paste(toned,(pad,pad)); big=Image.alpha_composite(big,t)
    big.save(P+'cut/'+name+'.png'); print(name,big.size)
def torn(src,name,maxw=1100,color=False,seed=0):
    rng=np.random.default_rng(seed)
    im=Image.open(src).convert('RGB'); im.thumbnail((maxw,maxw))
    if not color:
        g=ImageOps.autocontrast(ImageOps.grayscale(im),cutoff=1); im=ImageOps.colorize(g,black=(28,25,22),white=(244,238,224))
    w,h=im.size; m=int(min(w,h)*0.05)
    W,H=w+2*m,h+2*m
    paper=Image.new('RGBA',(W,H),(248,244,234,255)); paper.paste(im,(m,m))
    # torn edge mask
    mask=Image.new('L',(W,H),0); d=ImageDraw.Draw(mask)
    pts=[]
    def edge(x0,y0,x1,y1,n):
        out=[]
        for i in range(n):
            t=i/n; jx=rng.normal(0,m*0.28); out.append((x0+(x1-x0)*t+(jx if y0==y1 else 0)*0, y0+(y1-y0)*t))
        return out
    n=60; j=lambda: rng.uniform(0,m*0.7)
    for i in range(n): pts.append((W*i/n, j()))
    for i in range(n): pts.append((W-j(), H*i/n))
    for i in range(n): pts.append((W-W*i/n, H-j()))
    for i in range(n): pts.append((j(), H-H*i/n))
    d.polygon(pts,fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(0.8))
    paper.putalpha(mask); paper.save(P+'clip/'+name+'.png'); 
import os; os.makedirs(P+'clip',exist_ok=True); os.makedirs(P+'cut',exist_ok=True)
s=new_session('u2net_human_seg')
vox_cut('../ren/p42.jpg','me_autumn',s)
vox_cut('../ren/p44.jpg','me_art',s)
vox_cut('public/photos/me3.jpg','me_wine',s)
for i,p in enumerate(['p01','p02','p03','p09','p17','p23','p25','p26','p27','p28','p29','p16','p22','p47','p49','p05','p15','p31','p19','p21','p12']):
    torn(f'../ren/{p}.jpg',p,seed=i)
