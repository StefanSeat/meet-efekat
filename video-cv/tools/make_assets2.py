import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageDraw, ImageEnhance, ImageFont
from rembg import remove, new_session
from scipy import ndimage
PD='../pd/'; OUT='public/'
def torn_mask(W,H,m,rng,edges='tblr'):
    mask=Image.new('L',(W,H),0); d=ImageDraw.Draw(mask); pts=[]; n=70
    j=lambda e: rng.uniform(0,m) if e in edges else 0
    for i in range(n): pts.append((W*i/n, j('t')))
    for i in range(n): pts.append((W-j('r'), H*i/n))
    for i in range(n): pts.append((W-W*i/n, H-j('b')))
    for i in range(n): pts.append((j('l'), H-H*i/n))
    d.polygon(pts,fill=255); return mask.filter(ImageFilter.GaussianBlur(0.7))
def torn_panel(src,name,crop=None,bw=False,maxw=1280,seed=0,tint=None):
    rng=np.random.default_rng(seed)
    im=Image.open(PD+src).convert('RGB')
    if crop: w,h=im.size; im=im.crop((int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)))
    im.thumbnail((maxw,maxw))
    if bw:
        g=ImageOps.autocontrast(ImageOps.grayscale(im),cutoff=1); im=ImageOps.colorize(g,black=(24,22,20),white=tint or (240,236,226))
    else:
        im=ImageEnhance.Color(im).enhance(1.1)
    w,h=im.size; m=int(min(w,h)*0.035)
    # white paper rim behind torn photo
    W,H=w+2*m,h+2*m
    rim=Image.new('RGBA',(W,H),(250,247,240,255)); rim.putalpha(torn_mask(W,H,m*0.9,rng))
    photo=im.convert('RGBA'); photo.putalpha(torn_mask(w,h,m*0.7,rng))
    rim.alpha_composite(photo,(m,m)); rim.save(OUT+'pd/'+name+'.png'); print(name,rim.size)
def paper_strip(name,color,W,H,seed):
    rng=np.random.default_rng(seed)
    base=np.ones((H,W,3))*np.array(color,float)
    base+=rng.normal(0,6,(H,W,1)); im=Image.fromarray(np.clip(base,0,255).astype('uint8')).convert('RGBA')
    im.putalpha(torn_mask(W,H,min(W,H)*0.08,rng)); im.save(OUT+'pd/'+name+'.png')
def largest(im):
    a=np.array(im)[...,3]>100; lab,n=ndimage.label(a)
    keep=lab==(np.argmax(ndimage.sum(a,lab,range(1,n+1)))+1); keep=ndimage.binary_fill_holes(keep)
    arr=np.array(im); arr[...,3]=np.where(keep,arr[...,3],0); im=Image.fromarray(arr); return im.crop(im.getbbox())
def white_cut(src,name,s,crop=None):
    im=Image.open(src).convert('RGB')
    if crop: w,h=im.size; im=im.crop((int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)))
    out=largest(remove(im,session=s)); a=out.split()[3]
    rgb=ImageEnhance.Contrast(ImageEnhance.Color(out.convert('RGB')).enhance(0.92)).enhance(1.08)
    arr=np.array(rgb,float)+np.random.default_rng(2).normal(0,5,(rgb.height,rgb.width,1)); rgb=Image.fromarray(np.clip(arr,0,255).astype('uint8'))
    cut=rgb.convert('RGBA'); cut.putalpha(a)
    r=max(12,int(max(out.size)*0.026)); pad=r+8
    big=Image.new('RGBA',(out.width+pad*2,out.height+pad*2),(0,0,0,0))
    A=Image.new('L',big.size,0); A.paste(a.point(lambda v:255 if v>128 else 0),(pad,pad))
    wb=A.filter(ImageFilter.MaxFilter(r*2+1)).filter(ImageFilter.GaussianBlur(1.2))
    wh=Image.new('RGBA',big.size,(252,250,245,255)); wh.putalpha(wb); big=Image.alpha_composite(big,wh)
    big.alpha_composite(cut,(pad,pad)); big.save(OUT+'cut/'+name+'.png'); print(name,big.size)
torn_panel('plane1.jpg','plane',bw=True,seed=1,tint=(232,240,250))
torn_panel('train_monet.jpg','train',seed=2)
torn_panel('bus2.png','bus',crop=(0,0.12,1,0.95),bw=True,seed=3,tint=(250,236,228))
torn_panel('bg1.jpg','terazije',crop=(0.13,0.2,0.94,0.84),seed=4)
torn_panel('parasol.jpg','sky',crop=(0,0,1,0.55),seed=5)
torn_panel('fruit.jpg','fruit',seed=6)
torn_panel('rainy.jpg','rainy',seed=7)
torn_panel('sunrise.jpg','sunrise',seed=8)
paper_strip('strip_blue',(42,85,196),900,180,1)
paper_strip('strip_red',(224,65,47),900,180,2)
paper_strip('sheet_blue',(42,85,196),700,900,3)
paper_strip('sheet_red',(224,65,47),600,800,4)
s=new_session('u2net_human_seg')
white_cut('/tmp/claude-0/-home-user-Stefan-s-guide/94f7f0d1-b1b1-596f-a712-9a6ca53e86ab/scratchpad/p42crop.jpg','me_autumn_w',s)
white_cut('../ren/p44.jpg','me_art_w',s)
