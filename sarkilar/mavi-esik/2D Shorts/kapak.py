from pathlib import Path
import runpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops

p=Path(__file__).resolve().parent
r=runpy.run_path(str(p/"animasyon.py"))
g=r["doorway"].__globals__
g["S"]=2.4
im=r["gradient"]("#527c88","#e9bd8e").resize((1080,1920), Image.Resampling.LANCZOS)
r["doorway"](r["Pen"](ImageDraw.Draw(im)),2.55)
# Preserve the paper-grain finish of the animated shots.
rng=np.random.default_rng(610)
grain=rng.normal(0,3.3,(1920,1080))+rng.normal(0,.85,(1920,1))
paper=Image.fromarray(np.uint8(np.clip(128+grain,0,255))).convert("RGB")
im=ImageChops.add(im,paper,offset=-128).convert("RGBA")
mask=Image.new("RGBA",im.size)
md=ImageDraw.Draw(mask)
for y in range(965,1920):
    u=max(0,min(1,(y-965)/535))
    md.line((0,y,1080,y),fill=(14,43,53,round(213*u*u*(3-2*u))))
im=Image.alpha_composite(im,mask)
d=ImageDraw.Draw(im)
fonts=Path("C:/Windows/Fonts")
def font(file,size):
    return ImageFont.truetype(str(fonts/file),size)
# Print the two words on one baseline so the title reads in a single glance.
base=1430
d.text((84,base),"Mavi",font=font("georgiai.ttf",150),anchor="ls",fill="#ffda99",stroke_width=1,stroke_fill="#675d49")
d.text((478,base),"EŞİK",font=font("impact.ttf",221),anchor="ls",fill="#fff0ce",stroke_width=1,stroke_fill="#395157")
logo=Image.open(p.parents[2]/"marka"/"by-code.png").convert("RGBA")
logo=logo.crop(logo.getbbox())
logo.thumbnail((98,98),Image.Resampling.LANCZOS)
im.alpha_composite(logo,(92,1525))
d=ImageDraw.Draw(im)
d.text((210,1534),"BY CODE",font=font("segoeuib.ttf",39),anchor="lt",fill="#fff0cf")
d.text((210,1584),"KODLA 2D ANİMASYON",font=font("seguisb.ttf",29),anchor="lt",fill="#ebcf99")
out=p/"Mavi Esik - Dikey Shorts Kapagi.jpg"
im.convert("RGB").save(out,quality=94,optimize=True,subsampling=0)
with Image.open(out) as saved: print(saved.size,out.stat().st_size)

