"""Mavi Eşik • six animated paper-cut scenes driven by the sung word timings.
Run with Pillow, NumPy, FFmpeg and the song files in the parent directory.
"""
import json
import argparse
import math
from pathlib import Path
from functools import lru_cache
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from mavi_esik_tam import CHORUS

W, H, FPS = 720, 1280, 30
S = W / 450
INK, NIGHT, BLUE, SEA = '#173040', '#213e50', '#345b6b', '#548787'
MINT, CREAM, SUN, RUST = '#93b2a4', '#ffe8b9', '#efb86d', '#b75f4e'
SKIN, SKINHI = '#cf926b', '#e9b38c'
sin, cos, pi = math.sin, math.cos, math.pi
def smooth(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

class Pen:
    def __init__(self,draw,x=0,y=0,scale=1,angle=0):
        self.d,self.x,self.y,self.s,self.a=draw,x,y,scale,angle
        self.c,self.n=cos(angle),sin(angle)
    def xy(self,x,y):
        return (self.x+self.s*(self.c*x-self.n*y),self.y+self.s*(self.n*x+self.c*y))
    def points(self,pts):
        return [(x*S,y*S) for x,y in (self.xy(*p) for p in pts)]
    def at(self,x,y,s=1,a=0):
        return Pen(self.d,*self.xy(x,y),self.s*s,self.a+a)
    def poly(self,c,*pts):
        self.d.polygon(self.points(pts),fill=c)
    def line(self,c,w,*pts):
        self.d.line(self.points(pts),fill=c,width=max(1,round(w*self.s*S)),joint='curve')
    def box(self,c,x,y,r,b):
        self.poly(c,(x,y),(r,y),(r,b),(x,b))
    def oval(self,c,x,y,rx,ry):
        if not self.a:
            a,b=self.points([(x-rx,y-ry),(x+rx,y+ry)])
            self.d.ellipse((a,b),fill=c)
        else:
            self.poly(c,*[(x+rx*cos(i*pi/20),y+ry*sin(i*pi/20)) for i in range(40)])

def bird(p,x,y,scale,t):
    u=p.at(x,y,scale)
    flap=sin(t*5)
    u.poly(NIGHT,(-20,-1-9*flap),(-10,-2-7*flap),(0,2),(9,-3-7*flap),(18,-1-9*flap),(9,1-3*flap),(1,5),(-3,4),(-12,1-3*flap))

@lru_cache(None)
def gradient(high,low):
    def rgb(v):
        return tuple(bytes.fromhex(v[1:]))
    a,b=rgb(high),rgb(low)
    row=np.linspace(a,b,H,dtype=np.uint8)
    return Image.fromarray(np.repeat(row[:,None,:],W,axis=1))

def skyline(p,drift=0,horizon=387):
    # Parallax rooftops, fishing boats and a low sun over the water.
    for j,(base,color,stride) in enumerate([(-66,'#939b91',49),(-40,'#748d89',38),(0,'#486d75',56)]):
        for i in range(-2,16):
            x=i*stride-((drift*(j+1)*.30)%(3*stride))
            h=18+((i%3)*19+(i%4)*12+j*13)%66
            y=horizon+base-h
            p.box(color,x,y,x+stride+1,horizon)
            p.poly(color,(x-2,y),(x+stride*.36,y-7-(i%3)*3),(x+stride+2,y))
            if i%3==1:
                p.box(color,x+5,y-13,x+8,y)
            if j==2:
                for k in range(3):
                    for l in range(3):
                        if (i+k+l)%3:
                            p.box('#a9aa93',x+9+k*13,y+9+l*15,x+12+k*13,y+14+l*15)
    p.box('#5e8887',0,horizon,450,800)
    for i in range(95):
        x=(i*87.31+3*sin(drift*.05+i))%480-18
        y=horizon+3+(i*19.07)%140
        p.line(('#acc0a4','#89a79b','#729895')[i%3],.8,(x,y),(x+5+(i%8)*2.1,y))
    bx=310-drift*.16
    p.poly(NIGHT,(bx,horizon+23),(bx+40,horizon+23),(bx+33,horizon+29),(bx+7,horizon+29))
    p.box(CREAM,bx+10,horizon+17,bx+27,horizon+22)
    p.line(BLUE,1,(bx+24,horizon+17),(bx+24,horizon+4))

def sun(p,x,y,r):
    p.oval('#e1ad73',x,y,r+3,r+3)
    p.oval('#f3c27f',x,y,r,r)
    for j in range(7):
        yy=y-r*.7+j*r*.21
        for k in range(2):
            xx=x-r*.48+k*r*.55+(j%2)*4
            p.line('#edb878',.7,(xx,yy),(xx+7+(j%3)*3,yy))
def light_dust(p,t,x=0,width=450):
    for i in range(27):
        xx=x+((i*48.53+t*(1+i%4))%width)
        yy=105+((i*57.8-6*t)%435)
        if sin(t*1.8+i)>.1:
            p.oval('#eed6a5',xx,yy,.65+(i%2)*.35,.65+(i%2)*.35)

def key(p,t):
    q=p.at(0,0,1,.25*sin(t*3))
    q.oval('#704f3d',0,0,5.2,6.4)
    q.oval(SUN,-.6,-.7,4.9,5.4)
    q.oval('#66706b',-.6,-.7,2.6,3.0)
    q.poly(SUN,(-1.6,4),(1.5,4),(1.5,13),(5.8,13),(5.8,16),(3.4,16),(3.4,18),(0,18),(-1.6,17))
    q.line(CREAM,.6,(-.7,5),(-.7,15))

def limb(p,hip,knee,ankle,color,light):
    x,y=hip
    a,b=knee
    c,d=ankle
    p.poly(color,(x-11,y),(x+12,y-1),(a+10,b),(c+7,d-1),(c-8,d),(a-12,b+2))
    p.poly(light,(x-9,y+5),(a-7,b+2),(c-5,d-3),(c-8,d),(a-11,b+1))
    p.line('#758687',.8,(x+3,y+3),(a+3,b),(c+2,d-4))
    p.poly('#d2bb93',(c-7,d-4),(c+7,d-5),(c+8,d),(c-7,d+1))
    p.poly('#573f3c',(c-8,d-1),(c+7,d-2),(c+12,d+2),(c+19,d+3),(c+20,d+7),(c-10,d+8))
    p.line('#d8a270',1.4,(c-10,d+8),(c+6,d+7.7),(c+20,d+7))

def woman(p,t,walk=1,reach=0,sit=0,lit=0,drink=0):
    phase=t*pi/0.63
    swing=sin(phase)*walk
    pose=p.at(0,-abs(swing)*2)
    for side,col,edge in [(-1,'#536a70','#657c7a'),(1,'#94a399','#b7b8a0')]:
        v=side*swing
        fx=24*v
        lift=max(0,side*cos(phase))*walk*10
        hip=(side*4,-77)
        if sit:
            knee=(28+side*6,-67+side*3)
            foot=(28+side*9,-17+side*3)
        else:
            knee=(5+v*10+lift*.62,-40-lift*.64)
            foot=(fx,-7-lift)
        limb(pose,hip,knee,foot,col,edge)
    q=pose
    coat='#54827d' if lit else '#466e73'
    q.poly(coat,(-14,-126),(-3,-135),(11,-130),(16,-119),(14,-99),(19,-75),(15,-70),(-22,-69),(-18,-100))
    q.poly('#315762',(-14,-125),(-7,-120),(-12,-85),(-13,-71),(-22,-69),(-18,-101))
    q.line('#9aaaa0',1.3,(10,-123),(9,-106),(13,-83),(14,-74))
    q.line('#b0b6a1',1.1,(-18,-73),(0,-74),(15,-75))
    q.poly(SKIN,(-5,-131),(-4,-145),(6,-146),(7,-132),(1,-126))
    q.poly(SKINHI,(-11,-152),(-6,-162),(4,-164),(11,-159),(12,-153),(16,-148),(12,-147),(12,-143),(8,-139),(0,-140),(-6,-144))
    q.poly('#283b46',(-13,-147),(-14,-155),(-11,-164),(-4,-169),(6,-168),(12,-164),(13,-158),(7,-159),(3,-156),(1,-149),(-4,-146),(-7,-139),(-15,-141))
    q.oval('#283b46',-13,-157,7,7)
    q.line('#797972',1,(-12,-163),(-6,-166),(1,-166),(6,-165))
    q.line('#795447',.75,(8,-152),(11,-152))
    q.oval(SUN,0,-147,1.6,1.9)
    q.poly(RUST,(-8,-134),(1,-130),(9,-135),(11,-130),(2,-123),(-11,-128))
    q.poly('#ca7960',(-8,-132),(-13,-127),(-17+2*sin(4*t),-113),(-10,-119),(-5,-128))
    q.line('#d0a275',3,(-9,-127),(-4,-110),(5,-93),(13,-80))
    q.poly('#a16d4e',(4,-94),(17,-96),(25,-85),(22,-77),(8,-77),(3,-83))
    q.line('#dfad78',1,(6,-92),(12,-86),(22,-88))
    # Articulated elbow and wrist. The same hand extends a key and lifts a tea glass.
    elbow=(3+8*swing+11*reach+8*drink, -106-3*reach-1*drink)
    hand=(7+17*swing+32*reach-1*drink,-88-34*reach-43*drink)
    a,b=elbow
    c,d=hand
    q.poly(coat,(-12,-124),(-4,-126),(2,-118),(a+4,b-3),(c+1,d-5),(c-5,d+1),(a-5,b+5),(-8,-110))
    q.line('#81948c',1.2,(-8,-123),(-5,-114),(a-3,b+2),(c-6,d))
    q.poly(SKINHI,(c-4,d),(c+1,d-5),(c+6,d-6),(c+8,d-4),(c+4,d),(c+1,d+3))
    if reach>.01:
        key(q.at(c+6,d-4,.66),t)
    if sit:
        glass(q.at(c+8,d-8,.38))

def glass(p):
    p.oval('#c7c2a4',0,22,15,3)
    p.poly('#eed6ae',(-12,-19),(12,-19),(8,-7),(6,0),(10,14),(8,20),(-7,20),(-10,14),(-6,1),(-8,-8))
    p.poly('#ac5640',(-9,-12),(9,-12),(5,0),(8,14),(6,17),(-6,17),(-8,13),(-4,1))
    p.oval('#754838',0,-12,9,2)
    p.line('#ffdfab',1.1,(-10,-16),(-6,-4),(-5,1))
    p.line('#f8c990',.8,(7,8),(8,14),(6,16))

def floor(p,y=445):
    p.box('#446775',0,y,450,800)
    for i in range(-7,10):
        x=i*58
        p.line('#70878a',1,(150+(x-150)*.26,y),(x,800))
    for j in [17,40,77,126,194,289]:
        p.line('#74908d',1,(0,y+j),(450,y+j-3))
    p.poly('#84948a',(170,y),(255,y),(450,y+118),(450,y+251),(123,y+31))
    p.line(SUN,2,(170,y),(450,y+223))

def opening(p,t):
    p.box(BLUE,0,0,450,800)
    p.poly('#4e747d',(0,0),(339,0),(305,330),(0,381))
    for i in range(6):
        p.line('#63828a',.7,(46+i*54,0),(26+i*53,347))
    p.poly('#9fa896',(194,0),(342,0),(231,305),(105,331))
    p.poly('#4b6c77',(251,0),(259,0),(149,316),(141,318))
    p.poly('#4b6c77',(126,255),(255,228),(251,238),(122,266))
    p.poly(NIGHT,(0,363),(450,296),(450,325),(0,400))
    floor(p,397)
    for i in range(9):
        y=475+i*30
        p.poly('#708584',(0,y+5),(450,y-79),(450,y-75),(0,y+9))
    x=146+t*21
    p.oval('#345967',x+10,479,103,11)
    woman(p.at(x,475,4.16),t+.3,walk=.87)
    light_dust(p,t,85,280)

def view(p,t):
    sun(p,330,207-1.3*t,90)
    skyline(p,t*3,370)
    for j in range(3):
        bird(p,445-14*t+j*29,152+j*12+5*sin(t+j),.35+.12*j,t+j)

def hinged_door(p,amount):
    # Perspective rotation around the left jamb.
    x,y,b=82,105,474
    wid=277*(1-.88*amount)
    tip=y+48*amount
    foot=b+31*amount
    p.poly(NIGHT,(x-10,y-9),(x+285,y-9),(x+285,b+8),(x+272,b+8),(x+272,y+2),(x,y+2),(x,b+7),(x-10,b+8))
    p.poly('#2c5663',(x,y),(x+wid,tip),(x+wid,foot),(x,b))
    p.poly('#528784',(x+4,y+3),(x+wid-4,tip+4),(x+wid-4,foot-5),(x+4,b-3))
    for v1,v2 in [(.09,.54),(.61,.88)]:
        def proj(f,g):
            return (x+wid*f, y+48*amount*f+(b-y-17*amount*f)*g)
        p.line('#9bb2a3',1.8,proj(.12,v1),proj(.88,v1),proj(.88,v2),proj(.12,v2),proj(.12,v1))
    p.oval('#705f4c',x+wid*.84,tip+210,5.3,7.2)
    p.oval(SUN,x+wid*.84,tip+208,4.8,5)
    p.poly('#e2b37b',(x,b),(x+274,b),(x+280,b+8),(x-7,b+10))

def doorway(p,t):
    view(p,t)
    p.box(BLUE,0,0,74,500)
    p.box('#345562',357,0,450,500)
    p.box(BLUE,0,0,450,99)
    floor(p,475)
    u=smooth((t-.35)/3.5)
    p.poly('#c5aa83',(80+265*(1-u),474),(357,474),(450,583+170*u),(430-251*u,621+100*u))
    hinged_door(p,u)
    woman(p.at(59+60*u,504,1.6),t,walk=.17*(1-u),reach=.78-.48*u)
    light_dust(p,t,155,169)

def stairs(p,t):
    view(p,t)
    # Graphic side elevation of the stairs, a second flight in the foreground.
    p.poly('#719599',(0,120),(99,83),(99,409),(0,469))
    for k in range(5):
        p.line('#94a9a1',1,(13+k*20,125),(13+k*20,416))
    for k in range(-2,10):
        x=k*62-15
        y=388+k*17
        p.box('#396574',x,y,x+63,800)
        p.box('#acaa91',x,y,x+62,y+5)
        p.box('#648481',x,y+5,x+62,y+14)
        for j in range(4):
            p.line('#456c75',1,(x+7+j*11,y+24),(x+2+j*11,y+31))
    x=70+t*51
    y=394+17*(x+15)/62
    p.poly('#2c515e',(x-71,y+10),(x-49,y+3),(x+13,y-3),(x+20,y+1))
    woman(p.at(x,y,1.2),t,walk=1,lit=.3)
    for k in range(5):
        x=k*115-30
        p.line(NIGHT,4,(x,454+k*30),(x,820))
    p.line('#314f59',7,(-22,448),(465,578))
    p.line('#d2a475',2,(-22,445),(465,575))

def street(p,t):
    view(p,t)
    p.poly('#baa285',(0,488),(450,421),(450,800),(0,800))
    for k in range(10):
        y=495+k*37
        p.line('#a28f79',1,(0,y),(450,y-57-k*3))
    for j in range(2):
        bx=(-39 if j==0 else 441)-t*(3 if j==0 else 8)
        width=113 if j==0 else 133
        p.poly(SEA,(bx,44),(bx+width,79),(bx+width,420),(bx,492))
        p.poly(BLUE,(bx+width-24,83),(bx+width,79),(bx+width,420),(bx+width-24,431))
        for k in range(3):
            y=126+k*94
            p.box(NIGHT,bx+20,y,bx+59,y+51)
            p.box('#acb7a9',bx+24,y+4,bx+54,y+45)
            p.line(BLUE,2,(bx+37,y+4),(bx+37,y+45))
            p.box('#607f80',bx+16,y+48,bx+63,y+54)
    p.poly('#85958c',(0,471),(136,437),(450,591),(450,642),(0,511))
    x=67+58*t
    p.poly('#748883',(x-61,504),(x-36,499),(x+5,494),(x+8,500))
    woman(p.at(x,498,1.51),t+.1,walk=.98,lit=1)
    # Passing portico in the near plane marks the instant of leaving the shade.
    xx=333-91*t
    p.poly(NIGHT,(0,0),(450,0),(450,12),(0,38))
    p.poly(NIGHT,(xx,-5),(xx+32,-5),(xx+38,497),(xx+5,513))
    p.line('#86a19b',2,(xx+32,3),(xx+38,496))

def awning(p,offset,t):
    for j in range(-2,8):
        x=j*74+offset
        col=RUST if j%2 else '#efd3a4'
        y=76+j*1.1+2.0*sin(t*2.4+j*.59)
        p.poly(col,(x+17,-5),(x+92,-5),(x+74,y),(x,y))
        p.poly(col,(x,y-2),(x+74,y-2),(x+73,y+9),(x+61,y+14),(x+12,y+14),(x+1,y+10))

def coast(p,t):
    view(p,t)
    p.box('#a29d86',0,455,450,800)
    p.poly('#cfb18a',(0,472),(450,448),(450,529),(0,583))
    for i in range(-1,7):
        x=(i*103-t*22)%680-110
        p.line('#688181',4,(x,417),(x,459))
    p.line('#66837f',3,(0,417),(450,410))
    for i in range(8):
        x=(i*111-t*34)%800-150
        p.line('#a68f7b',1,(x,527),(x+48,646))
    awning(p,-t*13,t)
    x=145+25*t
    p.poly('#82908a',(x-64,488),(x-29,482),(x+12,477),(x+15,484))
    woman(p.at(x,486,1.61),t+.2,walk=1,lit=1)
    for j in range(2):
        x=520-t*83+j*220
        p.box('#3b6269',x,493,x+5,560)
        p.oval('#866e58',x+2,489,48,7)
        p.oval('#be9c74',x+2,486,48,6)
        glass(p.at(x+6,478,.36))

def morning(p,t):
    sun(p,320,174-t*2,98)
    skyline(p,17+t*2,350)
    for j in range(3):
        bird(p,53+25*t+j*36,163-j*8+6*sin(t+j),.5-j*.08,t+.7*j)
    p.box('#81948b',0,437,450,800)
    p.poly('#d4b68d',(0,476),(450,414),(450,565),(0,674))
    for i in range(5):
        p.line('#788985',1,(i*100,474),(i*115-28,740))
    p.oval('#8b9386',152,488,64,5)
    p.oval('#889182',295,529,37,4)
    p.line('#365a62',5,(108,381),(102,488))
    p.poly(RUST,(86,311),(107,306),(121,381),(99,386))
    p.poly('#b78367',(98,382),(165,373),(194,381),(121,394))
    p.line('#395760',6,(121,390),(116,489))
    p.line('#395760',5,(178,385),(187,480))
    u=smooth((t-.24)/1.2)*(1-smooth((t-2.25)/1.13))
    woman(p.at(146,498,1.55),t,walk=0,sit=1,lit=1,drink=u)
    p.box(NIGHT,298,381,307,530)
    p.oval('#87745c',294,381,79,11)
    p.oval('#ccaa7e',294,377,80,9)
    p.oval('#e4c99a',267,375,14,3)
    p.line(CREAM,1.6,(305,377),(326,376))
    awning(p,-23,t)
    light_dust(p,t,225,200)

TIMES=json.loads((ROOT/'Mavi Esik - Kelime Zamanlari.json').read_text(encoding='utf-8'))
CUT=10.100
FIRST=50.425
LAST=141.365
lyrics=[]
for idx,which,offset in [(6,0,-FIRST),(7,1,-FIRST),(22,0,CUT-LAST),(23,1,CUT-LAST),
                         (24,2,CUT-LAST),(25,3,CUT-LAST)]:
    words=CHORUS[which].text.split()
    lyrics.append([(word,a+offset,b+offset) for word,(a,b) in zip(words,TIMES[idx],strict=True)])
scenes=[opening,doorway,stairs,street,coast,morning]
edges=[0,5.04,10.10,15.14,20.20,25.24,30]
fonts=Path('C:/Windows/Fonts')
face=ImageFont.truetype(str(fonts/'georgiab.ttf'),53)
italic=ImageFont.truetype(str(fonts/'georgiai.ttf'),55)
small=ImageFont.truetype(str(fonts/'segoeuib.ttf'),17)

@lru_cache(None)
def words_layer(words,active):
    f=face
    space=f.getlength(' ')
    widths=[f.getlength(w) for w in words]
    x=(660-sum(widths)-(len(words)-1)*space)/2
    tile=Image.new('RGBA',(660,100))
    glow=Image.new('RGBA',tile.size)
    gd=ImageDraw.Draw(glow)
    xx=x
    for i,(w,wd) in enumerate(zip(words,widths)):
        gd.text((xx,65),w,font=f,anchor='ls',stroke_width=4,fill=(18,39,48,224),stroke_fill=(18,39,48,224))
        xx+=wd+space
    tile=glow.filter(ImageFilter.GaussianBlur(4))
    d=ImageDraw.Draw(tile)
    for i,(w,wd) in enumerate(zip(words,widths)):
        d.text((x,63),w,font=f,anchor='ls',fill='#ffd383' if i==active else '#fff0d0',
               stroke_width=1,stroke_fill='#594b40')
        if i==active:
            d.rounded_rectangle((x+2,73,x+max(4,wd-2),76),radius=1,fill='#e7b768')
        x+=wd+space
    return tile

def captions(im,t):
    line=next((r for r in lyrics if r[0][1]<=t<r[-1][2]),None)
    if line:
        # The sung call and its echo each get their own visual phrase.
        if len(line)==4 and line[0][0].lower()=='bir':
            line=line[:2] if t<line[2][1] else line[2:]
        idx=next((i for i,(_,a,b) in enumerate(line) if a<=t<b),-1)
        cel=words_layer(tuple(w for w,_,_ in line),idx)
        im.paste(cel,(14,904),cel)
    if t>28.46:
        alpha=smooth((t-28.46)/.46)
        ov=Image.new('RGBA',(660,130))
        d=ImageDraw.Draw(ov)
        d.text((330,61),'Mavi Eşik',anchor='ms',font=italic,fill=(255,233,190,int(alpha*255)),stroke_width=1,stroke_fill=(40,50,54,int(alpha*255)))
        d.text((330,97),'B Y   C O D E',anchor='ms',font=small,fill=(252,217,161,int(alpha*255)),stroke_width=1,stroke_fill=(65,65,60,int(alpha*215)))
        im.paste(ov,(14,883),ov)

# An ink grain bonded to the stock, with very fine horizontal print striations.
rng=np.random.default_rng(610)
grain=rng.normal(0,3.1,(H,W))+rng.normal(0,.9,(H,1))
paper=Image.fromarray(np.repeat(np.uint8(np.clip(128+grain,0,255))[:,:,None],3,axis=2))

def frame(t):
    k=max(i for i,start in enumerate(edges[:-1]) if t>=start)
    im=gradient('#527c88' if k<4 else '#829c9a','#e9bd8e').copy()
    scenes[k](Pen(ImageDraw.Draw(im)),t-edges[k])
    if k==5:
        push=1+.19*smooth((t-edges[5])/4.3)
        width,height=W/push,H/push
        left,top=.46*(W-width),.40*(H-height)
        im=im.transform((W,H),Image.Transform.EXTENT,(left,top,left+width,top+height),Image.Resampling.BICUBIC)
    im=ImageChops.add(im,paper,offset=-128)
    captions(im,t)
    return im

def render(dest):
    # Overlap only the 40 milliseconds before the final chorus pickup.
    af=(f'[1:a]atrim=start={FIRST}:duration={CUT+.04},asetpts=PTS-STARTPTS[a];'
        f'[1:a]atrim=start={LAST}:duration={30-CUT},asetpts=PTS-STARTPTS[b];'
        '[a][b]acrossfade=d=0.04:c1=tri:c2=tri,afade=t=in:d=0.018,afade=t=out:st=29.57:d=0.43[out]')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24',
         '-s','720x1280','-framerate','30','-i','pipe:0','-i',str(ROOT/'Mavi Esik - vidIQ.mp3'),
         '-filter_complex_threads','1','-filter_complex',af,'-map','0:v','-map','[out]','-t','30',
         '-filter_threads','2','-vf','scale=1080:1920:flags=lanczos,setsar=1','-pix_fmt','yuv420p',
         '-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-c:a','aac','-b:a','256k',
         '-movflags','+faststart',str(dest)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(30*FPS):
            proc.stdin.write(frame(i/FPS).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('FFmpeg could not finish the Short.')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=HERE/'Mavi Esik - Hareketli 2D Shorts.mp4')
    render(parser.parse_args().output)


