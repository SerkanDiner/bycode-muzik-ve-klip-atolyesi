import runpy
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
r=runpy.run_path(str(p/'animasyon.py'))
img=Image.new('RGB',(822,1016),'#1c3946')
d=ImageDraw.Draw(img)
f=ImageFont.truetype('C:/Windows/Fonts/georgiai.ttf',21)
for i,(t,label) in enumerate(zip([1.4,8.15,12.3,16.7,23,27.12],['İlk adım','Mavi kapı','Merdiven','Eşiği geçerken','Kıyı yolu','Sabah çayı'])):
 x=10+272*(i%3);y=9+503*(i//3)
 img.paste(r['frame'](t).resize((258,459),Image.Resampling.LANCZOS),(x,y))
 d.text((x+4,y+466),label,font=f,fill='#f1d4a3')
img.save(p/'Mavi Esik - Sahne Plani.jpg',quality=93)
