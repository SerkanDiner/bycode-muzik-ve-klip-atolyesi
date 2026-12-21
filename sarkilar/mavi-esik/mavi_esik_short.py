"""Render the first sung chorus as a vertical Short using its aligned word times."""
import json
import math
from pathlib import Path
import subprocess
import tempfile

from PIL import Image
from mavi_esik_klip import artwork, ass_time
from mavi_esik_tam import CHORUS

ROOT = Path(__file__).resolve().parent
FPS = 30
# Portrait camera centres in the original illustrated plates.
SHOTS = [('stairs', 580, 690), ('door', 765, 806),
         ('street', 390, 475), ('sun', 765, 821)]


def captions(lines, windows, cut_in, duration):
    entries = [r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Lyric,Georgia,100,&H00E1EEFA,&H00FFFFFF,&H721C1E20,&H601E1916,-1,0,0,0,100,100,0,0,1,2,2,8,0,0,0,1
Style: Title,Georgia,51,&H00BBD6ED,&H00FFFFFF,&H661E1D1B,&H801E1D1B,0,-1,0,0,100,100,0,0,1,1,1,7,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"""]

    def add(start, end, style, text):
        entries.append(f'Dialogue: 0,{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{text}')

    add(0, duration, 'Title', r'{\pos(90,201)}Mavi Eşik')
    for words, times in zip(lines, windows, strict=True):
        pairs = list(zip(words, times, strict=True))
        edges = sorted({t for _, span in pairs for t in span})
        for a, b in zip(edges, edges[1:]):
            # Keep the phrase readable across a rest, with the glow released.
            styled = []
            for word, (start, end) in pairs:
                if start <= a < end:
                    word = (r'{\1c&H67D5FF&\3c&H3989CE&\bord5\blur2.6'
                            r'\t(0,160,\bord2\blur0.7)}' + word + r'{\rLyric}')
                styled.append(word)
            block = ' '.join(styled[:2]) + r'\N' + ' '.join(styled[2:])
            add(a-cut_in, b-cut_in, 'Lyric', r'{\pos(496,1160)}' + block)
    return '\n'.join(entries) + '\n'


def render():
    windows = json.loads((ROOT/'Mavi Esik - Kelime Zamanlari.json').read_text(encoding='utf-8'))[6:10]
    words = [phrase.text.split() for phrase in CHORUS]
    cut_in = windows[0][0][0] - .16
    frames = math.ceil((windows[-1][-1][1] + .70 - cut_in)*FPS)
    duration = frames/FPS
    cuts = [0] + [round((row[0][0] - cut_in - .11)*FPS) for row in windows[1:]] + [frames]
    output = ROOT/'Mavi Esik - Nakarat Shorts.mp4'
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp,'chorus.ass').write_text(captions(words,windows,cut_in,duration), encoding='utf-8-sig')
        cmd = ['ffmpeg','-n','-nostdin','-loglevel','error','-filter_threads','2',
               '-f','rawvideo','-pixel_format','rgb24','-video_size','720x1280','-framerate',str(FPS),
               '-i','pipe:0','-ss',str(cut_in),'-t',str(duration),'-i',str(ROOT/'Mavi Esik - vidIQ.mp3'),
               '-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos,setsar=1,ass=chorus.ass,format=yuv420p',
               '-af',f'afade=t=in:d=0.04,afade=t=out:st={duration-.4}:d=0.4',
               '-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-g','60',
               '-c:a','aac','-b:a','256k','-movflags','+faststart',str(output)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=tmp) as encoder:
            try:
                for i,(name,x1,x2) in enumerate(SHOTS):
                    plate = artwork(name,10+4*i)
                    length = cuts[i+1]-cuts[i]
                    for k in range(length):
                        t = k / max(1,length-1)
                        u = t*t*(3-2*t)
                        h = 709 - 28*u
                        w = h*9/16
                        x = x1 + (x2-x1)*u
                        y = 6 + 12*u
                        frame = plate.transform((720,1280),Image.Transform.EXTENT,
                                  (x-w/2,y,x+w/2,y+h),Image.Resampling.BICUBIC)
                        encoder.stdin.write(frame.tobytes())
            finally:
                encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError('FFmpeg failed to render the Short')


if __name__ == '__main__':
    render()
