import numpy as np, sys
from PIL import Image, ImageFilter, ImageEnhance
from rembg import remove, new_session
from scipy import ndimage
model=sys.argv[1]
s=new_session(model)
def cut(src,name):
    im=Image.open(src).convert('RGB')
    out=remove(im,session=s)
    a=np.array(out)[...,3]
    lab,n=ndimage.label(a>100); keep=lab==(np.argmax(ndimage.sum(a>100,lab,range(1,n+1)))+1)
    keep=ndimage.binary_fill_holes(keep); keep=ndimage.binary_dilation(keep,iterations=3)
    arr=np.array(out); arr[...,3]=np.where(keep,a,0); out=Image.fromarray(arr); out=out.crop(out.getbbox())
    a=out.split()[3]
    rgb=ImageEnhance.Contrast(ImageEnhance.Color(out.convert('RGB')).enhance(0.92)).enhance(1.08)
    cutim=rgb.convert('RGBA'); cutim.putalpha(a)
    r=max(12,int(max(out.size)*0.024)); pad=r+10
    big=Image.new('RGBA',(out.width+pad*2,out.height+pad*2),(0,0,0,0))
    A=Image.new('L',big.size,0); A.paste(a,(pad,pad))
    # smooth contour: blur the matte heavily, then threshold -> rounded outline that ignores stray hair spikes
    soft=A.filter(ImageFilter.GaussianBlur(r*0.6)).point(lambda v:255 if v>40 else 0)
    wb=soft.filter(ImageFilter.MaxFilter(r|1)).filter(ImageFilter.GaussianBlur(r*0.35)).point(lambda v:255 if v>110 else 0).filter(ImageFilter.GaussianBlur(1.2))
    wh=Image.new('RGBA',big.size,(252,250,245,255)); wh.putalpha(wb); big=Image.alpha_composite(big,wh)
    big.alpha_composite(cutim,(pad,pad)); big.save(f'public/cut/{name}.png'); print(name,big.size)
import sys as _s
if 'art' not in _s.argv: cut('../p42crop.jpg','me_autumn_w')
if 'art' in _s.argv: cut('../ren/p44.jpg','me_art_w')
