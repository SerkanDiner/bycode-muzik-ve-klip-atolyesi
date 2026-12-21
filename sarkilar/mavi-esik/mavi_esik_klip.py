"""Render Mavi Eşik using Pillow, NumPy, FFmpeg and the composition beside this file.

Default: score-timed rehearsal video. For a later sung take supply --audio,
--timings and --output. Timings JSON is an array of lines, each containing
one [start_seconds, end_seconds] pair per word in the composition's order.
An empty line array means that the performer omitted that line.
"""
import argparse
import bisect
import json
import math
import random
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import mavi_esik_tam as score


ROOT = Path(__file__).resolve().parent
W, H, FPS = 1280, 720, 24
INK, BLUE, TEAL = '#192c3b', '#31556b', '#60908c'
CREAM, GOLD, RED = '#f8d9a0', '#dfa454', '#bc634f'
ORDER = [
    ['window'], ['clock','cups','crack','cups'], ['key','door'],
    ['stairs','door','stairs','sun'], ['street'],
    ['cafe','tea','tea','chair'], ['tea','window'],
    ['stairs','door','street','sun'], ['key','door'],
    ['stairs','door','street','sun'], ['sun'],
]


def timeline(timings=None):
    lines, shots = [], []
    bar = 0
    for section, drawings in zip(score.FORM, ORDER, strict=True):
        if section.phrases and len(drawings) != len(section.phrases):
            raise ValueError(section.name)
        for j, name in enumerate(drawings):
            shots.append(((bar + 2*j)*score.BAR, name))
        for j, phrase in enumerate(section.phrases):
            base = (bar + 2*j)*score.BAR
            tokens, k = [], 0
            for part in phrase.syllables.split():
                tokens.append([part.replace('-', ''), base + phrase.onsets[k]*score.STEP])
                k += len(part.split('-'))
            end = base + phrase.release*score.STEP
            lines.append([(word, t, tokens[i+1][1] if i+1<len(tokens) else end)
                          for i,(word,t) in enumerate(tokens)])
        bar += len(section.chords)
    if timings:
        groups = json.loads(Path(timings).read_text(encoding='utf-8-sig'))
        old = [0.0]
        new = [0.0]
        last = 0
        skipped = []
        # Vocal lines begin within the first beat of their two-bar scene.
        scene_starts = [t for t,_ in shots]
        for i,(line, group) in enumerate(zip(lines,groups,strict=True)):
            if not group:
                skipped.append(bisect.bisect_right(scene_starts,line[0][1])-1)
                lines[i] = []
                continue
            old.append(line[0][1])
            new.append(group[0][0])
            retimed = []
            for (word,_,_), (a,b) in zip(line,group,strict=True):
                if not 0 <= last <= a < b:
                    raise ValueError(f'Overlapping word timing at {word}')
                retimed.append((word,a,b))
                last = b
            old.append(line[-1][2])
            new.append(last)
            lines[i] = retimed
        lines=[line for line in lines if line]
        shots = [(float(np.interp(t,old,new)) if t<=old[-1] else new[-1]+t-old[-1],s)
                 for j,(t,s) in enumerate(shots) if j not in skipped]
    # Let the long opening and instrumental interlude develop on screen.
    extra=[]
    for (a,name),(b,_) in zip(shots,shots[1:]):
        if b-a>13:
            extra.append(((a+b)/2,'clock' if name=='window' else 'street' if name!='street' else 'cafe'))
    shots=sorted(shots+extra)
    return lines, shots


def rounded_cup(d, x, y, size, body, broken=False):
    def pt(px,py): return (round(x+px*size),round(y+py*size))
    def box(a,b,c,e): return (*pt(a,b),*pt(c,e))
    d.ellipse(box(-104,54,135,88),fill=INK)
    d.ellipse(box(-97,44,112,72),fill='#ad9a75')
    d.arc(box(-95,38,111,69),5,173,fill=CREAM,width=max(1,round(3*size)))
    d.arc(box(47,-36,111,32),235,85 if broken else 132,fill=CREAM,width=round(12*size))
    if broken:
        d.polygon([pt(95,-35),pt(103,-32),pt(100,-24),pt(90,-30)],fill=RED)
    d.rounded_rectangle(box(-68,-44,70,53),radius=round(39*size),fill=body)
    d.ellipse(box(-68,-52,70,-27),fill=CREAM)
    d.ellipse(box(-62,-48,64,-32),fill='#583c36')
    d.arc(box(-52,-36,54,38),20,140,fill='#efd2a4',width=max(1,round(2*size)))
    for k in range(8):
        d.line([pt(-51+k*3,0),pt(-44+k*3,30)],fill='#946f63',width=max(1,round(size)))


def tea_glass(d,x,y,s):
    def pts(coords): return [(x+s*a,y+s*b) for a,b in coords]
    d.ellipse((x-71*s,y+52*s,x+76*s,y+73*s), fill='#d1af82',outline=INK,width=3)
    sides=[(-34,-79),(-36,-62),(-22,-27),(-20,-12),(-34,26),(-31,51),
           (-18,59),(18,59),(31,51),(34,26),(20,-12),(22,-27),(36,-62),(34,-79)]
    d.polygon(pts(sides),fill='#dfbba0',outline=INK,width=3)
    liquid=[(-30,-54),(-17,-25),(-16,-11),(-29,26),(-26,49),(-15,53),
            (16,53),(26,48),(29,26),(16,-11),(17,-25),(30,-54)]
    d.polygon(pts(liquid),fill='#a94935')
    d.ellipse((x-30*s,y-60*s,x+30*s,y-49*s),fill='#783b38')
    d.ellipse((x-34*s,y-84*s,x+34*s,y-75*s),outline=CREAM,width=max(1,round(2*s)))
    d.line(pts([(-26,-62),(-11,-22),(-12,-4)]),fill='#fff1c6',width=max(2,round(3*s)))


def artwork(name,index):
    """One screen-printed plate per shot; the paper texture stays on the ink."""
    rng = np.random.default_rng(184+index)
    r = random.Random(184+index)
    dawn = min(1,.12+index/33)
    yy = np.linspace(0,1,H)[:,None,None]
    top = np.array([39+40*dawn,67+28*dawn,85+15*dawn])
    horizon = np.array([210+25*dawn,144+23*dawn,109+10*dawn])
    pixels = np.broadcast_to(top*(1-yy)+horizon*yy,(H,W,3)).astype(np.uint8).copy()
    im = Image.fromarray(pixels)
    d = ImageDraw.Draw(im)
    sun_x = 805 if name in ('chair','window','sun') else 902
    sun_y = round(266-110*dawn)
    d.ellipse((sun_x-97,sun_y-97,sun_x+97,sun_y+97),fill='#edbd7b')
    for row,(level,color) in enumerate(((322,'#a69789'),(365,'#7b8583'),(418,'#516c72'))):
        x = -40
        while x<W:
            w,h=r.randrange(35,88),r.randrange(18,105)
            y=level-h
            d.rectangle((x,y,x+w,level+25),fill=color)
            d.polygon([(x-3,y),(x+w*.63,y-10),(x+w+3,y)],fill=color)
            if r.random()<.35: d.line((x+12,y-20,x+12,y),fill=color,width=2)
            for j in range(x+8,x+w-4,12):
                for v in range(y+10,level-7,18):
                    if r.random()<.35:d.rectangle((j,v,j+4,v+7),fill='#c6a888')
            x+=w
    d.rectangle((0,419,W,H),fill=BLUE)
    for j in range(125):
        x,y=r.randrange(W),r.randrange(420,530)
        d.line((x,y,x+r.randrange(5,56),y),fill=r.choice([TEAL,'#466b76','#bca382']),width=1)
    if name in ('window','cups','crack','clock','chair','tea','cafe'):
        for x in (-22,284,1004,1260):
            d.rectangle((x,0,x+20,450),fill=INK)
            d.line((x+21,0,x+21,448),fill='#d2a77f',width=3)
        d.rectangle((0,431,W,458),fill=INK)
        d.polygon([(0,458),(1280,444),(1280,650),(0,708)],fill='#9d7864')
        for j in range(45):
            x,y=r.randrange(W),r.randrange(469,643)
            d.line((x,y,x+r.randrange(12,91),y-2),fill='#b68a71')
        if name == 'clock':
            d.rectangle((0,0,505,428),fill=BLUE)
            d.ellipse((90,66,390,366),fill=INK)
            d.ellipse((100,72,380,352),fill='#dcbe94')
            for k in range(60):
                a=k*math.pi/30
                radius=115 if k%5==0 else 124
                d.line((240+radius*math.sin(a),212-radius*math.cos(a),
                        240+129*math.sin(a),212-129*math.cos(a)),fill=INK,width=4 if k%5==0 else 1)
            d.line((240,212,240,293),fill=INK,width=8)
            d.line((240,212,240,101),fill=INK,width=5)
        if name in ('window','cups','clock','crack'):
            rounded_cup(d,435 if name!='clock' else 650,452,1.24,TEAL)
            rounded_cup(d,738,462,1.62 if name=='crack' else 1.23,'#d39074',True)
            if name=='crack':
                d.line([(728,400),(736,418),(731,425),(740,442)],fill=INK,width=3)
        elif name in ('cafe','tea'):
            if name=='cafe':
                for j in range(10):
                    x=j*145-36
                    d.polygon([(x,0),(x+145,0),(x+122,126),(x-22,126)],fill=RED if j%2 else CREAM)
                    d.pieslice((x-23,99,x+122,154),0,180,fill=RED if j%2 else CREAM)
            tea_glass(d,575,420,1.5)
            if index%2==0: tea_glass(d,805,447,1.02)
            d.line((700,510,801,483),fill=CREAM,width=5)
            d.ellipse((782,476,810,486),fill=CREAM)
        else:
            d.rounded_rectangle((344,238,570,399),radius=31,fill=RED,outline=INK,width=6)
            d.polygon([(345,399),(571,394),(617,452),(332,457)],fill='#bd805e')
            for x in (351,564): d.line((x,446,x-14,562),fill=INK,width=13)
            d.ellipse((673,392,1204,473),fill='#aa8167',outline=INK,width=5)
            d.rectangle((913,469,941,582),fill=INK)
            tea_glass(d,920,379,.83)
    elif name in ('door','key'):
        d.rectangle((0,0,615,530),fill='#34586b')
        for j in range(28):
            x=r.randrange(555);y=r.randrange(490)
            d.line((x,y,x+52,y-2),fill='#456677',width=1)
        d.polygon([(583,0),(659,0),(659,491),(583,525)],fill=INK)
        d.polygon([(629,0),(823,65),(823,428),(629,514)],fill='#52878e',outline=INK,width=6)
        d.polygon([(652,62),(799,104),(799,267),(652,279)],outline='#a5aca0',width=4)
        d.ellipse((788,299,801,311),fill=GOLD)
        d.polygon([(635,498),(1089,451),(1280,534),(366,623)],fill='#efb874')
        d.polygon([(377,567),(1054,455),(1074,465),(387,593)],fill=TEAL)
        if name=='key':
            d.polygon([(0,400),(182,337),(268,315),(340,330),(370,353),(405,349),(449,366),
                       (449,386),(404,397),(375,418),(292,450),(93,523),(0,549)],fill='#c58c70',outline=INK,width=5)
            d.ellipse((311,293,391,365),outline=GOLD,width=13)
            d.line((378,345,482,425),fill=GOLD,width=13)
            d.line((448,395,438,413,452,423),fill=GOLD,width=10)
            d.line((467,410,454,428),fill=GOLD,width=11)
    elif name=='stairs':
        for j in range(6):
            y=275+j*54
            d.polygon([(0,y+37),(W,y-103),(W,y-72),(0,y+70)],fill='#a38d79' if j%2 else '#c0a48b')
            d.polygon([(0,y+70),(W,y-72),(W,y-52),(0,y+88)],fill=BLUE)
            d.line((0,y+37,W,y-103),fill=CREAM,width=3)
        for j in range(6):
            x=450+j*63+(28 if j%2 else 0);y=485-j*35
            d.ellipse((x,y,x+20,y+39),fill=INK)
            d.ellipse((x+3,y+39,x+17,y+46),fill=INK)
    elif name=='street':
        d.polygon([(0,0),(204,0),(359,164),(359,459),(0,562)],fill=INK)
        for j in range(3):d.rectangle((27+j*88,151,62+j*88,255),fill=TEAL)
        d.polygon([(0,557),(800,398),(W,415),(W,608),(0,H)],fill='#aa8873')
        for q in (91,157):
            d.line((0,564+q,837,400),fill=INK,width=4)
        d.line((980,0,972,443),fill=INK,width=6)
        for dy in (0,16):d.line((0,45+dy,980,118+dy,W,80+dy),fill=INK,width=2)
    else:
        d.polygon([(0,450),(247,377),(407,418),(640,392),(872,431),(W,400),(W,H),(0,H)],fill=INK)
        for i in range(3):
            x=509+i*50;y=165-12*(i%2)
            d.line((x-13,y-3,x,y+3,x+14,y-7),fill=INK,width=3)
    # Printed stock and a feathered dark lower field keep the words legible.
    a=np.asarray(im,dtype=np.float32)
    shade=(np.clip((np.arange(H)-470)/196,0,1)*.89)[:,None,None]
    a=a*(1-shade)+np.array([18,31,41])*shade+rng.normal(0,2,(H,W,1))
    return Image.fromarray(np.uint8(np.clip(a,0,255)))


def ass_time(t):
    n=round(t*100)
    return f'0:{n//6000:02}:{n//100%60:02}.{n%100:02}'


def subtitles(lines):
    result=['''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Song,Georgia,56,&H00EEE9DC,&H00FFFFFF,&H591D1714,&H901A1616,0,0,0,0,100,100,0,0,1,1,1,2,35,35,71,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text''']
    def add(start,end,text):
        result.append(f'Dialogue: 0,{ass_time(start)},{ass_time(end)},Song,,0,0,0,,{text}')
    add(0,min(4.2,lines[0][0][1]),r'{\fad(800,700)\fs76\i1}Mavi Eşik')
    for line in lines:
        for i,(_,a,b) in enumerate(line):
            words=[]
            for j,(word,_,_) in enumerate(line):
                if i==j:
                    words.append(r'{\1c&H82DDFF&\3c&H3D88DE&\bord2\blur2\t(0,170,\blur0.4\bord1)}'+word+r'{\rSong}')
                else: words.append(word)
            add(a,b,' '.join(words))
    return '\n'.join(result)+'\n'


def render(audio,timings,output):
    lines,shots=timeline(timings)
    duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
                    '-of','csv=p=0',str(audio)],text=True).strip())
    if lines[-1][-1][2]>duration:
        raise ValueError('The audio ends before the last word. Supply timing for this take.')
    cutpoints=[t for t,_ in shots]
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp,'lyrics.ass').write_text(subtitles(lines),encoding='utf-8-sig')
        cmd=['ffmpeg','-nostdin','-n','-v','error','-filter_threads','2','-f','rawvideo','-pixel_format','rgb24',
             '-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-i',str(audio),
             '-map','0:v','-map','1:a','-vf','ass=lyrics.ass,format=yuv420p','-c:v','libx264',
             '-threads','3','-profile:v','main','-g',str(2*FPS),'-preset','veryfast','-crf','18',
             '-c:a','aac','-b:a','256k','-movflags','+faststart',str(output)]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE,cwd=tmp)
        index=-1
        try:
            for n in range(math.ceil(duration*FPS)):
                t=n/FPS
                j=bisect.bisect_right(cutpoints,t)-1
                if j!=index:
                    index=j
                    name=shots[j][1]
                    plate=artwork(name,j)
                    stop=cutpoints[j+1] if j+1<len(shots) else duration
                u=(t-cutpoints[j])/max(.01,stop-cutpoints[j])
                z=1+.045*(u if j%2 else 1-u)
                ww,hh=W/z,H/z
                x=(W-ww)*(.35 if j%2 else .66)
                y=(H-hh)*.5
                frame=plate.transform((W,H),Image.Transform.EXTENT,(x,y,x+ww,y+hh),Image.Resampling.BILINEAR)
                overlay=ImageDraw.Draw(frame,'RGBA')
                if name in ('cups','tea','cafe','window','crack'):
                    sx,sy=(575,300) if name in ('cafe','tea') else (435,392)
                    for k in range(2):
                        pts=[]
                        for m in range(35):
                            xx=sx+15*k+7*math.sin(m/8+t*1.7+k)
                            pts.append(((xx-x)*z,(sy-1.7*m-y)*z))
                        overlay.line(pts,fill=(255,232,188,90),width=2)
                if name in ('door','stairs','sun'):
                    for k in range(18):
                        xx=(732+k*97+t*(3+k%5))%W
                        yy=(298+k*61-t*(5+k%3))%480
                        overlay.ellipse((xx,yy,xx+2,yy+2),fill=(249,215,161,100))
                beat=(t/score.PULSE)%1
                radius=2+2.5*(1-beat)**3
                overlay.ellipse((W/2-radius,674-radius,W/2+radius,674+radius),fill=(253,195,110,190))
                if j and t-cutpoints[j]<.22:
                    overlay.rectangle((0,0,W,H),fill=(31,47,57,round(63*(1-(t-cutpoints[j])/.22))))
                if t>duration-1.4:
                    overlay.rectangle((0,0,W,H),fill=(18,31,41,round(255*min(1,(t-duration+1.4)/1.4))))
                p.stdin.write(frame.tobytes())
        finally:
            p.stdin.close()
            if p.wait(): raise RuntimeError('FFmpeg could not finish the clip')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--audio',type=Path,default=ROOT/'Mavi Esik - Altyapi.wav')
    parser.add_argument('--timings',type=Path)
    parser.add_argument('--output',type=Path,default=ROOT/'Mavi Esik - Ritimli Klip.mp4')
    args=parser.parse_args()
    render(args.audio.resolve(),args.timings,args.output.resolve())
