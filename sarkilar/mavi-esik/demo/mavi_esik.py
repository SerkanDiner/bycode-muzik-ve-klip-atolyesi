"""Mavi Eşik. Run with Python 3 and NumPy. Writes a stereo 24-bit PCM WAV.

Bar positions below use 12 eighth notes. The dotted quarter is 96 BPM.
Every sound is synthesized here. No samples, soundfonts or MIDI files.
"""
from pathlib import Path
import wave
import numpy as np


SR = 48000
PULSE = 60 / 96
STEP = PULSE / 3
BAR = PULSE * 4
TAU = 2 * np.pi


def timebase(duration):
    return np.arange(round(duration * SR)) / SR


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def gate(t, attack, release):
    return np.minimum(t / attack, 1) * np.minimum((t[-1] - t) / release, 1)


def tine(note, length, touch):
    """A struck metal tongue: short inharmonic attack over a warmer body."""
    t = timebase(length)
    f = hz(note)
    body = np.sin(TAU * f * t + .85 * np.exp(-t * 13) * np.sin(TAU * 2.01 * f * t))
    ring = np.sin(TAU * 2.76 * f * t) + .5 * np.sin(TAU * 5.38 * f * t)
    return gate(t, .004, .14) * (body * np.exp(-2.7*t) + touch*.28*ring*np.exp(-9*t))


def reed(note, length):
    """Breathy answer voice, with a delayed vibrato and a gentle pitch scoop."""
    t = timebase(length)
    pitch = hz(note) * (1 - .016*np.exp(-t*18) + .0026*np.minimum(t*2, 1)*np.sin(TAU*4.9*t))
    phase = TAU * np.cumsum(pitch) / SR
    tone = np.sin(phase) + .24*np.sin(2*phase) + .16*np.sin(3*phase) + .055*np.sin(5*phase)
    return gate(t, .075, .13) * tone * (.92 + .08*np.sin(TAU*3*t))


def bass(note, length):
    t = timebase(length)
    phase = TAU * hz(note) * t
    body = np.sin(phase) + .34*np.sin(2*phase)*np.exp(-2*t) + .10*np.sin(3*phase)
    return gate(t, .014, .09) * (.74+.26*np.exp(-4*t)) * np.tanh(1.35*body)


def velvet(note, length, detune):
    t = timebase(length)
    phase = TAU * hz(note) * t * 2**(detune/1200)
    return gate(t, .34, .37) * (np.sin(phase) + .19*np.sin(2*phase) + .06*np.sin(3*phase))


def kick():
    t = timebase(.38)
    phase = TAU * (48*t + 2.7*(1-np.exp(-t*47)))
    return gate(t, .002, .045) * np.sin(phase) * np.exp(-10*t)


def shell(rng, soft=False):
    t = timebase(.19)
    noise = np.diff(rng.normal(0, 1, len(t)+1))
    body = np.sin(TAU*(187*t+.8*(1-np.exp(-t*40)))) * np.exp(-31*t)
    snap = .25*noise*np.exp(-29*t) if not soft else .06*noise*np.exp(-64*t)
    return gate(t, .001, .024) * (body + snap)


def shaker(rng, duration):
    t = timebase(duration)
    air = np.diff(rng.normal(0, 1, len(t)+1))
    return air * gate(t, .009, .02) * np.exp(-3*t/duration)


# Bass pitch and upper voicing for each bar, in MIDI note numbers.
SCORE = [
    (38, (53,57,64)), (38, (53,60,64)), (35, (55,59,64)), (36, (55,59,62)),
    (41, (53,57,64)), (40, (55,59,62)), (43, (53,59,64)), (45, (55,62,64)),
    (38, (53,60,64)), (43, (55,59,64)), (41, (57,60,64)), (40, (55,59,62)),
    (35, (53,57,62)), (36, (55,59,64)), (43, (55,59,62)), (38, (53,59,64)),
]
# Each tuple holds a subdivision, pitch and accent. Rests shape the phrase.
CALLS = [
    [(1,69,.9),(5,64,.62),(9,67,.75)],
    [(2,65,.72),(6,64,.52),(10,62,.78)],
    [(0,66,.76),(4,69,.63),(8,71,.8)],
    [(1,67,.78),(7,64,.58)],
]
ANSWERS = {
    8: [(0,74,3.7),(5,72,1.8),(8,69,2.8)],
    9: [(2,71,3.0),(7,67,3.7)],
    10: [(0,69,2.0),(3,72,2.8),(8,76,3.1)],
    11: [(1,74,3.2),(6,71,3.0)],
    12: [(0,74,2.2),(4,77,3.4),(9,76,2.0)],
    13: [(1,72,3.7),(7,67,3.9)],
    14: [(2,71,3.0),(8,69,2.6)],
    15: [(0,64,3.5),(5,62,5.5)],
}


def compose():
    rng = np.random.default_rng(3417)
    length = round((len(SCORE)*BAR + 1.35)*SR)
    mix = np.zeros((length, 2))
    room = np.zeros_like(mix)

    def place(seconds, sound, level, pan=0, send=0):
        start = round(seconds * SR)
        size = min(len(sound), length-start)
        angle = (pan+1)*np.pi/4
        stereo = sound[:size,None] * level * np.array([np.cos(angle), np.sin(angle)])
        mix[start:start+size] += stereo
        if send:
            room[start:start+size] += stereo*send

    for bar, (root, chord) in enumerate(SCORE):
        start = bar * BAR
        open_section = 8 <= bar < 14
        for n, note in enumerate(chord):
            pan = (n-1)*.52
            length_s = BAR - (.51 if bar == 7 else .02)
            place(start+n*.019, velvet(note, length_s, (n-1)*3), .078, pan, .30)

        for step, note, accent in CALLS[bar%4]:
            if (bar == 7 and step >= 7) or bar == 15:
                continue
            voice = tine(note, .97, accent)
            place(start+step*STEP, voice, (.16 if open_section else .245)*accent, -.32, .48)
        for step, note, sustain in ANSWERS.get(bar, []):
            place(start+step*STEP, reed(note, sustain*STEP), .235, .13, .37)

        bass_notes = [(0,root,5.4),(8,root+7,2.5)] if open_section else [(0,root,7)]
        if bar in (3,5,9,11,13):
            bass_notes.append((11, SCORE[bar+1][0]-2,.85))
        for step, note, sustain in bass_notes:
            if bar or step:
                place(start+step*STEP, bass(note, sustain*STEP), .40 if open_section else .29)

        if bar == 15:
            place(start,kick(),.40)
            continue
        hits = [0,5,7.5,10] if open_section and bar%2 else [0,5,8] if open_section else [0,7.5]
        if bar < 2:
            hits = [] if bar == 0 else [0]
        for step in hits:
            if bar != 7 or step < 7:
                place(start+step*STEP, kick(), .66 if step==0 else .47)
        for step in ([3,9] if bar >= 4 else [6]):
            if (bar != 7 or step < 7) and bar:
                place(start+step*STEP+.012, shell(rng, bar<4), .31, .03, .24)
        if bar >= 2:
            steps = range(12) if open_section else (2,5,8,11)
            for step in steps:
                if bar == 7 and step >= 7:
                    break
                place(start+step*STEP+rng.uniform(.001,.010), shaker(rng,.087 if step%3==2 else .054),
                      .077 if step%3==2 else .041, (-1)**step*.48, .15)
        if bar in (6,11,13):
            for step,level in ((10,.09),(10.75,.12),(11.5,.16)):
                place(start+step*STEP, shell(rng,True),level,-.26,.20)

    # Stereo early reflections followed by two longer, tempo-related echoes.
    for delay, gain in ((.037,.26),(.079,.18),(.142,.10),(STEP*1.5,.29),(STEP*3,.14),(STEP*4.5,.06)):
        gap = round(delay*SR)
        mix[gap:] += gain*room[:-gap,::-1]
    mix = np.tanh(1.25*mix)
    mix *= .91 / np.max(np.abs(mix))
    return mix


def write_wav(path, audio):
    pcm = np.rint(audio*(2**23-1)).astype('<i4')
    packed = pcm.view(np.uint8).reshape(-1,4)[:, :3].tobytes()
    with wave.open(str(path), 'wb') as wav:
        wav.setparams((2,3,SR,0,'NONE','not compressed'))
        wav.writeframes(packed)


if __name__ == '__main__':
    write_wav(Path(__file__).with_name('Mavi Esik.wav'), compose())
