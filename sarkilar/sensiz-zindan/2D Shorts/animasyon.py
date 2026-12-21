"""Sensiz Zindan: 30-second hand-animated vertical edit. Python + Pillow + FFmpeg.
Run with the original song path as the first argument, or use the local song archive.
Camera cues and vocal onsets below are in seconds. Drawing coordinates use a 720 x 1280 canvas.
"""
from pathlib import Path
import argparse
import math
import random
import subprocess
import sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent
W, H, FPS = 720, 1280, 30
START, LENGTH = 102.45, 30
TAU = 2 * math.pi
sin, cos = math.sin, math.cos
PAPER = (204, 64, 42)
INK = (19, 29, 37)
frames = [ImageOps.fit(Image.open(p).convert("RGB"), (900, 1600), method=Image.Resampling.LANCZOS)
          for p in sorted((ROOT / "Sahneler").glob("*.png"))]

def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2*x)

def mix(a,b,k):
    return a + (b-a)*k

def camera(index, zoom, cx, cy):
    w, h = 900/zoom, 1600/zoom
    x = max(0, min(900-w, 900*cx-w/2))
    y = max(0, min(1600-h, 1600*cy-h/2))
    return frames[index].transform((W,H), Image.Transform.EXTENT, (x,y,x+w,y+h),
                                   resample=Image.Resampling.BILINEAR)

def spline(points, steps=5, closed=False):
    pts = list(points)
    p = ([pts[-1]] + pts + [pts[0],pts[1]]) if closed else ([pts[0]]+pts+[pts[-1]])
    out = []
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for n in range(steps):
            u=n/steps
            out.append(tuple(.5*((2*b[j])+(-a[j]+c[j])*u+(2*a[j]-5*b[j]+4*c[j]-d[j])*u*u+
                                 (-a[j]+3*b[j]-3*c[j]+d[j])*u**3) for j in (0,1)))
    out.append(pts[0] if closed else pts[-1])
    return out

def path(d,points,fill,width):
    d.line(spline(points),fill=fill,width=max(1,round(width)),joint="curve")

def poly(d,points,fill,smooth=False):
    d.polygon(spline(points,closed=True) if smooth else points,fill=fill)

class Cel:
    def __init__(self,d,x,y,s,angle=0):
        self.d,self.x,self.y,self.s=d,x,y,s
        self.c,self.n=cos(angle),sin(angle)
    def project(self,points):
        return [(self.x+self.s*(px*self.c-py*self.n),self.y+self.s*(px*self.n+py*self.c)) for px,py in points]
    def shape(self,pts,color,smooth=False):
        poly(self.d,self.project(pts),color,smooth)
    def line(self,pts,color,width):
        path(self.d,self.project(pts),color,width*self.s)

def boat(d,x,y,s,t):
    q=Cel(d,x,y,s,.055*sin(3*t))
    q.shape([(-67,-14),(-26,-9),(0,-41),(18,-13),(70,-29),(44,0),(-34,8)],(33,34,42))
    q.shape([(-64,-12),(-3,-4),(66,-26),(40,-1),(-33,6)],(164,42,36))
    q.shape([(-29,-9),(0,-39),(10,-7)],(239,115,67))
    q.shape([(0,-39),(19,-14),(10,-7)],(129,35,35))
    q.shape([(-64,-12),(-26,-9),(-3,-4),(-32,4)],(228,82,53))
    q.line([(-63,-12),(-4,-3),(63,-24)],(255,160,93),1.7)
    q.line([(0,-35),(-9,-15),(-13,-9)],(255,162,99),1.1)
    q.line([(-33,7),(4,4),(38,0)],(48,29,35),2)

def wake(d,x,y,s,t,bright=False):
    col=(252,175,99,108) if bright else (139,177,172,110)
    for i in range(4):
        p=(t*.65+i*.25)%1
        rx=(14+78*p)*s
        ry=(2+8*p)*s
        d.arc((x-rx-22*p*s,y-ry,x+rx-22*p*s,y+ry),6,147,fill=(*col[:3],int(col[3]*(1-p))),width=max(1,round(2*s)))
    for i in range(3):
        dy=10+i*4
        d.line((x-18*s+i*3*s,y+dy*s,x+(18-i*5)*s,y+dy*s),fill=(215,69,42,105-i*20),width=max(1,round(s*2)))

def hand(d,x,y,s,opening):
    # Near-camera indigo coat cuff and fingertips releasing the folded paper.
    q=Cel(d,x,y,s,-.08-.07*opening)
    q.shape([(-292,-125),(-89,-70),(-40,-53),(-57,-7),(-126,-25),(-290,-68)],(16,30,39))
    q.shape([(-249,-104),(-97,-66),(-65,-47),(-77,-36),(-142,-53)],(43,60,65))
    q.shape([(-91,-73),(-46,-57),(-58,-10),(-107,-26)],(33,45,50))
    q.line([(-51,-55),(-63,-28),(-62,-15)],(173,111,72),2)
    fingers=[(-54,-55),(-28,-49),(-6,-43),(12,-35),(29,-22-10*opening),
             (36,-17-12*opening),(34,-12-10*opening),(23,-14-8*opening),(11,-23-7*opening),
             (1,-22),(12,-11+3*opening),(27,-3+6*opening),(27,2+6*opening),(20,5+5*opening),
             (3,-1),(-11,-8),(-21,-12),(-34,-12),(-58,-20)]
    q.shape(fingers,(169,106,77),True)
    q.line([(-49,-52),(-23,-44),(1,-37),(17,-29-6*opening),(30,-20-10*opening)],(230,164,110),2.5)
    q.line([(-23,-29),(-10,-28),(1,-23)],(107,64,55),2)
    q.line([(-26,-18),(-17,-19),(-7,-13),(9,-5)],(114,64,54),2)

def rain(d,t,strength=1):
    for i in range(int(63*strength)):
        depth=(i%4+1)/4
        x=(i*211.51-t*(57+81*depth))%(W+70)-28
        y=(i*113.63+t*(380+430*depth))%(H+50)-25
        d.line((x,y,x-2-3*depth,y+8+12*depth),fill=(187,197,187,round(26+50*depth)),width=1 if depth<.8 else 2)
    for i in range(11):
        p=(t*(.55+(i%4)*.08)+i*.713)%1
        x=(i*193.4+23)%W
        y=H*(.64+.35*((i*.383)%1))
        rx=5+42*p
        d.arc((x-rx,y-1-6*p,x+rx,y+1+6*p),0,345,fill=(158,184,178,int(99*(1-p))),width=1)

def water(im,t,top,amplitude):
    # Each row of the painted surface gets its own wave phase. The skyline stays fixed.
    mesh=[]
    if top:
        mesh.append(((0,0,W,top),(0,0,0,top,W,top,W,0)))
    def offset(y):
        depth=(y-top)/(H-top)
        return amplitude*depth*(.67*sin(y*.020+2*t)+.33*sin(y*.053-2.7*t))
    for y in range(top,H,12):
        end=min(H,y+12)
        a,b=offset(y),offset(end)
        mesh.append(((0,y,W,end),(5+a,y,5+b,end,W-5+b,end,W-5+a,y)))
    return im.transform((W,H),Image.Transform.MESH,mesh,Image.Resampling.BILINEAR)

def thread(d,pts,t,width=3):
    path(d,[(x+2,y+3) for x,y in pts],(35,22,27,170),width+2)
    path(d,pts,(174,45,39),width)
    path(d,[(x,y-1) for x,y in pts],(246,103,66,155),1)

def steam(d,x,y,t):
    for j in range(3):
        pts=[]
        for i in range(44):
            v=i/43
            pts.append((x+11*j+(6+18*v)*sin(v*7-t*1.7+j*.9)+12*v,y-119*v))
        for i in range(43):
            v=i/43
            alpha=int(75*sin(math.pi*v)**.7)
            d.line((pts[i],pts[i+1]),fill=(255,217,170,alpha),width=2+(j%2))

def gull(d,x,y,s,t):
    q=Cel(d,x,y,s,-.06+.08*sin(t*1.2))
    flap=sin(t*5.1)
    q.shape([(-2,1),(-13,-4-10*flap),(-26,-3-22*flap),(-42,1-29*flap),
             (-22,4-13*flap),(-9,5-4*flap),(0,6),(8,3),(17,5),(12,1),(8,-1)],(39,47,53))
    q.shape([(0,3),(11,-4-9*flap),(21,-2-19*flap),(32,2-26*flap),
             (18,4-12*flap),(8,5),(3,6)],(57,64,66))
    q.line([(-26,-2-21*flap),(-14,-3-10*flap),(-3,1)],(211,183,143),1.65)

def traveler(d,x,y,s,t,walk):
    # Articulated feet, knees, shoulders, profile, braid, hem and two scarf tails.
    stride=sin(t*4.2)*walk
    q=Cel(d,x,y-2*abs(stride)*s,s)
    for side,tone in [(-1,(26,34,43)),(1,(43,48,53))]:
        foot=side*stride*25
        knee=side*stride*9+3
        q.shape([(-10,91),(10,90),(knee+7,116),(foot+4,144),(foot+14,146),
                 (foot+15,150),(foot-6,150),(knee-5,121)],tone)
    hem=4*sin(6*t)
    q.shape([(-12,12),(-22,19),(-24,42),(-29,70),(-41+hem,100),(-24,104),
             (-9,99),(6,103),(22,99),(14,67),(15,29),(6,15)],(27,39,47),True)
    q.shape([(-14,23),(-17,55),(-24,91),(-15,97),(-6,79),(-2,46)],(47,58,62),True)
    q.line([(8,20),(14,36),(12,53),(16,76),(21,97)],(177,113,74),1.3)
    arm=9*stride
    q.shape([(-7,23),(2,21),(9,35),(12+arm,52),(20+arm,62),(16+arm,66),
             (5+arm,58),(-2,43),(-9,33)],(41,50,55),True)
    q.shape([(17+arm,60),(21+arm,61),(25+arm,65),(24+arm,68),(18+arm,66),(16+arm,64)],(161,108,82),True)
    q.shape([(-8,13),(-6,2),(6,0),(7,16),(1,20)],(162,101,72),True)
    q.shape([(-13,-17),(-7,-26),(4,-25),(10,-19),(11,-13),(15,-7),(11,-5),
             (10,0),(7,3),(-1,2),(-9,-4)],(182,122,84),True)
    q.shape([(-16,-11),(-15,-21),(-9,-28),(1,-30),(9,-25),(11,-19),(4,-18),
             (-2,-13),(-5,-5),(-9,0),(-15,-2),(-20,-5)],(26,34,42),True)
    q.shape([(-12,-6),(-16,0),(-14,10),(-20+2*sin(t*3),20),(-13,14),(-10,5)],(40,39,42),True)
    q.line([(-12,-23),(-3,-27),(4,-25),(8,-23)],(137,98,74),1)
    q.line([(6,-13),(9,-13)],(57,46,45),1)
    q.shape([(-12,10),(0,12),(8,9),(8,15),(-4,22),(-16,17)],(175,51,41),True)
    for j in range(2):
        upper=[]
        for i in range(21):
            v=i/20
            upper.append((-10-(59+18*j)*v,14+8*v+j*4+v*(9*sin(t*3.4-6*v+j)+5*sin(t*2-9*v))))
        q.shape(upper+[(a,b+2+4*(1-i/20)) for i,(a,b) in reversed(list(enumerate(upper)))],
                (204,67,48) if j==0 else (141,46,39))
        if j==0:q.line(upper,(238,115,70),.8)

# Every group uses word onsets read from the previous timed karaoke master.
phrases = [
 (["Sen","ağlama,"],[102.475,103.0],104.07),(["sen","ağlama"],[104.07,104.67],105.575),
 (["Yanarım","yanarım,"],[105.575,106.20],106.97),(["kimse","bilmez","halimi"],[106.97,107.37,107.80],108.735),
 (["Kül","oldum","geceye,"],[108.735,109.10,109.37],110.13),(["sen","aldın","canımı"],[110.13,110.47,110.77],111.775),
 (["Gülüşün","zehir","oldu,"],[111.775,112.37,112.87],113.47),(["içtim","her","damlasını"],[113.47,113.8,113.97],114.915),
 (["Sensiz","bu","dünya"],[114.915,115.80,116.20],116.60),(["bana","zindan,"],[116.60,116.97],117.90),
 (["aman","aman"],[117.90,118.30],119.42),(["Sensiz","bu","dünya"],[124.505,125.37,126.17],126.57),
 (["zindan"],[126.57],127.485),(["Aman","aman"],[127.485,127.87],128.545),(["Yanarım"],[128.545],129.810)]
FONT=Path("C:/Windows/Fonts")
@lru_cache(None)
def textcel(words,active):
    size=49
    while True:
        font=ImageFont.truetype(str(FONT/"georgiab.ttf"),size)
        widths=[font.getlength(w) for w in words]
        space=font.getlength(" ")
        total=sum(widths)+space*(len(words)-1)
        if total<582:break
        size-=1
    cel=Image.new("RGBA",(660,108))
    shadow=Image.new("RGBA",cel.size)
    sd=ImageDraw.Draw(shadow)
    x=(660-total)/2
    for w,wd in zip(words,widths):
        sd.text((x,61),w,font=font,anchor="ls",fill=(6,12,19,235),stroke_width=5,stroke_fill=(6,12,19,235))
        x+=wd+space
    cel=shadow.filter(ImageFilter.GaussianBlur(6))
    d=ImageDraw.Draw(cel)
    x=(660-total)/2
    for i,(w,wd) in enumerate(zip(words,widths)):
        d.text((x,58),w,font=font,anchor="ls",fill=(255,194,101) if i==active else (248,240,221),
               stroke_width=1,stroke_fill=(56,39,34))
        x+=wd+space
    return cel

def captions(im,t):
    at=t+START
    for words,onsets,end in phrases:
        if onsets[0]<=at<end:
            active=sum(at>=v for v in onsets)-1
            cel=textcel(tuple(words),active)
            im.paste(cel,(19,903),cel)
            break
    if t>=27.55:
        alpha=ease((t-27.55)/.65)
        overlay=Image.new("RGBA",im.size)
        d=ImageDraw.Draw(overlay)
        for txt,y,font,fill in [("Sensiz Zindan",803,ImageFont.truetype(str(FONT/"georgiai.ttf"),60),(252,228,189)),
                                ("B Y   C O D E",850,ImageFont.truetype(str(FONT/"segoeuib.ttf"),18),(250,183,112))]:
            d.text((350,y),txt,font=font,anchor="ms",fill=(*fill,int(255*alpha)),
                   stroke_width=1,stroke_fill=(21,28,34,int(200*alpha)))
        im.paste(overlay,(0,0),overlay)

def draw_frame(t):
    if t<3.125:
        p=t/3.125
        im=camera(0,1.16+.10*p,.41+.04*p,.62+.025*p)
        im=water(im,t,710,3)
        d=ImageDraw.Draw(im,"RGBA")
        opened=ease((t-.38)/.8)
        bx=266+127*ease((t-.52)/2.55)
        by=592+105*ease((t-.45)/.7)+7*sin(t*3)*opened
        if t>.78:wake(d,bx,by+5,1.12,t)
        boat(d,bx,by,1.13,t)
        hand(d,266-234*ease((t-.6)/1.15),580-116*ease((t-.6)/1.15),2.28,opened)
        rain(d,t)
    elif t<6.285:
        p=(t-3.125)/3.16
        im=water(camera(0,1.62-.20*p,.55+.07*p,.75-.045*p),t,510,4.6)
        d=ImageDraw.Draw(im,"RGBA")
        bx=161+344*p
        by=718-140*p+8*sin(t*3)
        scale=1.7-.72*p
        wake(d,bx,by+6,scale,t)
        boat(d,bx,by,scale,t)
        rain(d,t,.78)
    elif t<9.325:
        p=(t-6.285)/3.04
        z=1.18+.18*p
        im=camera(1,z,.457,.50)
        d=ImageDraw.Draw(im,"RGBA")
        # The hanging thread extends from the painted brass latch.
        x=(.413-.457)*W*z+W/2
        y=(.48-.50)*H*z+H/2
        thread(d,[(x,y),(x-5,y+51),(x+5,y+112),(x-18+8*sin(t*3),y+184),
                  (x-29+17*sin(t*3-.85),y+246),(x-12+23*sin(t*3-1.7),y+283)],t,3)
        for i in range(22):
            xx=22+(i*113.17)%320
            yy=(i*137.9+(t-6.285)*(29+21*(i%3)))%585
            d.line((xx+1,yy-13,xx,yy),fill=(210,216,200,50),width=1)
            d.ellipse((xx-1.5,yy,xx+1.5,yy+5),fill=(228,225,199,116))
    elif t<12.465:
        p=(t-9.325)/3.14
        z=1.09+.11*p
        im=camera(2,z,.49,.48)
        d=ImageDraw.Draw(im,"RGBA")
        x=(.263-.49)*W*z+W/2
        y=(.167-.48)*H*z+H/2
        steam(d,x-15,y+5,t)
        for j in range(3):
            phase=(t*.79+j/3)%1
            rx=9+31*phase
            d.arc((x-rx,y+14-rx*.26,x+rx,y+14+rx*.26),6,154,fill=(255,191,99,round(117*(1-phase))),width=2)
        # A passing shadow grazes the second, empty saucer.
        gull(d,740-290*p,574+75*p,.95,t)
    elif t<16.97:
        p=(t-12.465)/4.505
        im=camera(3,1.045+.105*p,.502,.53)
        d=ImageDraw.Draw(im,"RGBA")
        x=mix(80,352,ease(p))
        y=831-37*p
        move=1-ease((p-.67)/.31)
        d.ellipse((x-65,y+185,x+47,y+200),fill=(21,26,36,91))
        traveler(d,x,y,1.27,t,move)
    elif t<20.7:
        p=(t-16.97)/3.73
        im=camera(3,1.62+.25*p,.53+.035*p,.50-.035*p)
        d=ImageDraw.Draw(im,"RGBA")
        traveler(d,224-49*p,832+17*p,3.65+.16*p,t,0)
        gull(d,745-300*p,317-53*sin(p*3.14),.85,t)
    else:
        # Match the gull across the cut; let the folded note float free.
        p=(t-20.7)/9.3
        if t<25.035:
            u=(t-20.7)/4.335
            im=water(camera(4,1.42-.17*u,.56-.025*u,.57+.025*u),t,455,4.5)
            x,y=126+282*u,718-70*u+8*sin(t*2.7)
            scale=1.72-.58*u
            gx,gy=452-423*u,265+35*u
        else:
            u=(t-25.035)/4.965
            im=water(camera(4,1.13-.115*u,.50,.515),t,487,4.8)
            x,y=405+133*u,664-85*u+5*sin(t*2.8)
            scale=.89-.32*u
            gx,gy=-30,320
        d=ImageDraw.Draw(im,"RGBA")
        wake(d,x,y+3,scale,t,True)
        boat(d,x,y,scale,t)
        gull(d,gx,gy,1.15,t)
        for j in range(3):
            gull(d,770-62*(t-20.7)+61*j,253+40*j-42*sin(p*3+j),.47+.14*j,t+.82*j)
        for i in range(26):
            x0=(i*179.21+5*sin(t*1.2+i))%W
            y0=498+(i*61.3)%587
            intensity=max(0,sin(t*2+i*2.77))**4
            if intensity>.04:
                d.line((x0,y0,x0+3+15*intensity,y0-1),fill=(241,174,95,int(98*intensity)),width=1)
    captions(im,t)
    return im

def render(source,dest):
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-n","-f","rawvideo","-pix_fmt","rgb24",
         "-s","720x1280","-framerate",str(FPS),"-i","pipe:0","-ss",str(START),"-i",str(source),
         "-map","0:v","-map","1:a:0","-t",str(LENGTH),"-filter_threads","2","-vf","scale=1080:1920:flags=lanczos,setsar=1",
         "-af","afade=t=in:st=0:d=0.025,afade=t=out:st=29.48:d=0.52",
         "-c:v","libx264","-preset","veryfast","-crf","18","-threads","3","-pix_fmt","yuv420p",
         "-c:a","aac","-b:a","256k","-movflags","+faststart",str(dest)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for n in range(FPS*LENGTH):
            proc.stdin.write(draw_frame(n/FPS).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg could not finish the video.")

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('song', nargs='?', type=Path, default=ROOT.parent/'ses/sensiz-zindan.mp3')
    parser.add_argument('--output', type=Path, default=ROOT/'Sensiz Zindan - 2D Nakarat Shorts.mp4')
    args = parser.parse_args()
    render(args.song, args.output)
