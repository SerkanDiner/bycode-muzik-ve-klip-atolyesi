import runpy
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
r=runpy.run_path(str(p/'animasyon.py'))
frames=[(.36,'01   SUYA BIRAKIŞ','00:00   /   El yakın plan'),(4.66,'02   RAYLAR','00:03   /   Su hizası'),(7.4,'03   VAPUR','00:06   /   Cam detayı'),(10.6,'04   BOŞ TABAK','00:09   /   Üst açı'),(15.8,'05   KAPALI İSKELE','00:12   /   Genel plan'),(18.7,'06   BEKLEYİŞ','00:17   /   Yakın profil'),(23.4,'07   AKINTI','00:21   /   Kayık takibi'),(29.4,'08   AÇIK SU','00:25   /   Geniş plan')]
sheet=Image.new('RGB',(992,1004),(23,32,38))
d=ImageDraw.Draw(sheet)
font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',14)
meta=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14)
for i,(sec,name,cam) in enumerate(frames):
 x,y=12+(i%4)*245,9+(i//4)*499
 sheet.paste(r['draw_frame'](sec).resize((232,412),Image.Resampling.LANCZOS),(x,y))
 d.text((x+1,y+425),name,font=font,fill=(246,202,139))
 d.text((x+1,y+448),cam,font=meta,fill=(211,208,195))
sheet.save(p/'Sahne-plani.jpg',quality=92)

