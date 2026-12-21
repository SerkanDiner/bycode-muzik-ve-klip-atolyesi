from pathlib import Path
import runpy
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
r=runpy.run_path(str(p/'animasyon.py'))
frame=r['draw_frame']
frame.__globals__['captions']=lambda im,t: None
im=frame(2.96).resize((1080,1920),Image.Resampling.LANCZOS).convert('RGBA')
shade=Image.new('RGBA',im.size)
d=ImageDraw.Draw(shade)
for y in range(850,1920):
    k=max(0,min(1,(y-900)/570))
    d.line((0,y,1080,y),fill=(9,22,28,round(170*k*k*(3-2*k))))
im=Image.alpha_composite(im,shade)
d=ImageDraw.Draw(im)
def f(name,size): return ImageFont.truetype('C:/Windows/Fonts/'+name,size)
d.text((84,1103),'Sensiz',font=f('georgiai.ttf',138),anchor='lt',fill='#f6c284',stroke_width=1,stroke_fill='#4a3a36')
d.text((78,1247),'ZİNDAN',font=f('impact.ttf',227),anchor='lt',fill='#fff1d5',stroke_width=2,stroke_fill='#403936')
logo=Image.open(p.parents[2]/"marka"/"by-code.png").convert('RGBA')
logo=logo.crop(logo.getbbox()); logo.thumbnail((92,92),Image.Resampling.LANCZOS)
im.alpha_composite(logo,(84,1530))
d=ImageDraw.Draw(im)
d.text((199,1541),'BY CODE',font=f('segoeuib.ttf',38),anchor='lt',fill='#fff0d8')
d.text((199,1589),'ŞARKI VE KLİP KODLA',font=f('seguisb.ttf',27),anchor='lt',fill='#efc697')
out=p/'Sensiz Zindan - Dikey Shorts Kapagi.jpg'
im.convert('RGB').save(out,quality=93,subsampling=0,optimize=True)
with Image.open(out) as saved: print(saved.size,out.stat().st_size)
