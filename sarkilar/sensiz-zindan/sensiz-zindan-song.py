"""'Sensiz Zindan' - original Turkish arabesk trap instrumental, written from scratch with NumPy/SciPy
(same open-source instrument approach as rise-up-song.py). The bar grid and chords follow the vidIQ
vocal stem so the beat sits under the singer.

python3 sensiz-zindan-song.py vocals.mp3 out_mix.wav [out_instrumental.wav]
python3 sensiz-zindan-song.py --instrumental out_instrumental.wav
Needs numpy, scipy and ffmpeg (to read a vocal mp3)."""
import sys, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

args = sys.argv[1:]
instrumental_only = len(args) == 2 and args[0] == '--instrumental'
if not instrumental_only and (len(args) not in (2, 3) or args[0].startswith('-')):
    raise SystemExit(__doc__)

SR = 48000
B = 0.8012            # one beat (74.9 BPM, measured on the vocal track)
BAR = 4 * B
T0 = 0.495            # first downbeat
rng = np.random.default_rng(7)
f = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR
lp = lambda x, c, o=2: sosfilt(butter(o, c, 'low', fs=SR, output='sos'), x, axis=0)
hp = lambda x, c, o=2: sosfilt(butter(o, c, 'high', fs=SR, output='sos'), x, axis=0)
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)

# ---- form: one entry per bar: (chord for 1st half, chord for 2nd half, section) ---------------
# D harmonic minor / A Hicaz:  A Bb C# D E F G
CH = dict(Dm=[62, 65, 69], Gm=[62, 67, 70], A=[61, 64, 69], Bb=[62, 65, 70], C=[60, 64, 67], F=[60, 65, 69])
ROOT = dict(Dm=38, Gm=31, A=33, Bb=34, C=36, F=29)
FORM = (
    [('A', 'A', 'intro'), ('A', 'C', 'intro'), ('Gm', 'Bb', 'intro'), ('C', 'Bb', 'intro'), ('Gm', 'A', 'rise')] +
    [('Dm', 'Dm', 'verse'), ('Dm', 'Dm', 'verse'), ('Gm', 'Dm', 'verse'), ('C', 'C', 'verse'),
     ('A', 'A', 'verse'), ('C', 'C', 'verse')] +
    [('Bb', 'Bb', 'pre'), ('A', 'A', 'pre')] +
    [('Dm', 'Dm', 'chorus'), ('Bb', 'Bb', 'chorus'), ('Gm', 'Gm', 'chorus'), ('Dm', 'A', 'chorus')] +
    [('A', 'A', 'break')] +
    [('Dm', 'Dm', 'verse'), ('Dm', 'A', 'verse'), ('C', 'Dm', 'verse'), ('F', 'A', 'verse'), ('C', 'Dm', 'drop')] +
    [('Bb', 'Bb', 'pre'), ('A', 'A', 'pre')] +
    [('Gm', 'Dm', 'chorus'), ('Bb', 'Bb', 'chorus'), ('C', 'C', 'chorus'), ('A', 'A', 'chorus')] +
    [('Gm', 'Dm', 'bridge'), ('Bb', 'Gm', 'bridge'), ('Gm', 'Bb', 'bridge'), ('A', 'A', 'bridge'), ('Dm', 'Dm', 'bridge2')] +
    [('Bb', 'Bb', 'chorus'), ('C', 'C', 'chorus'), ('A', 'A', 'chorus'), ('Dm', 'A', 'chorus'),
     ('Bb', 'Bb', 'chorus'), ('Gm', 'C', 'chorus'), ('A', 'A', 'last')]
)
END = T0 + len(FORM) * BAR
T = END + 4.0
N = int(SR * T)
dry = np.zeros((N, 2)); wet = np.zeros((N, 2))

def put(x, t, g=1.0, pan=0.0, rv=.25):
    i = int(t * SR)
    if i >= N: return
    x = x[:N - i]
    if x.ndim == 1:
        x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1)
    dry[i:i + len(x)] += x * g; wet[i:i + len(x)] += x * g * rv

# ---- instruments -----------------------------------------------------------------------------
def strings(ms, d, bright=1500, a=.5, r=1.2):           # ensemble saw strings with vibrato
    t = tt(d + r); out = np.zeros((len(t), 2))
    for m in ms:
        for ch in (0, 1):
            for det in (-.09, .05, .12):
                vib = 1 + .003 * np.sin(2 * np.pi * (5 + rng.random()) * t + rng.random() * 6)
                ph = np.cumsum(f(m + det * (1 if ch else -1)) * vib) / SR + rng.random()
                out[:, ch] += 2 * (ph % 1) - 1
    e = np.minimum(t / a, 1) * np.clip((d + r - t) / r, 0, 1)
    return lp(out, bright, 4) * e[:, None] / len(ms) / 3

def violin(m, d, v=1, slide_from=None):                 # solo oriental violin: saw, vibrato, slide-in
    t = tt(d + .3)
    pitch = np.full(len(t), float(m))
    if slide_from is not None:
        k = min(len(t), int(.09 * SR)); pitch[:k] = slide_from + (m - slide_from) * np.linspace(0, 1, k) ** .6
    vib = .18 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(t / .35, 1)
    ph = np.cumsum(f(pitch + vib)) / SR
    x = sum(np.sin(2 * np.pi * k * ph) / k ** 1.1 for k in range(1, 12))
    x = bp(x, 400, 5200) + .4 * bp(x, 2400, 3400)
    e = np.minimum(t / .06, 1) * np.clip((d + .3 - t) / .3, 0, 1)
    return x * e * v

def baglama(m, v=1):                                    # bright plucked saz: metallic decaying partials
    t = tt(1.4); F = f(m); x = 0
    for k in range(1, 14):
        x = x + np.sin(2 * np.pi * F * k * (1 + .0007 * k * k) * t + rng.random()) * np.exp(-t * (2.2 + 1.3 * k)) / k ** .8
    x = x + hp(rng.normal(0, 1, len(t)), 3000) * np.exp(-t * 90) * .25
    return x * np.minimum(t / .002, 1) * v

def piano(m, d=2.6, v=1):
    t = tt(d); F = f(m); x = 0
    for k in range(1, 8):
        x = x + np.sin(2 * np.pi * F * k * np.sqrt(1 + .0004 * k * k) * t) * np.exp(-t * (1.1 + .75 * k)) / k ** 1.25
    return x * np.minimum(t / .004, 1) * v * np.minimum((d - t) / .2, 1)

def b808(m, d, glide_to=None):                          # 808 bass with optional glide into next note
    t = tt(d); p = np.full(len(t), float(m))
    if glide_to is not None:
        k = int(.18 * SR); p[-k:] = m + (glide_to - m) * np.linspace(0, 1, k) ** 2
    ph = np.cumsum(f(p)) / SR
    x = np.sin(2 * np.pi * ph) + .25 * np.sin(4 * np.pi * ph)
    click = np.sin(2 * np.pi * 120 * t) * np.exp(-t * 60) * .6
    x = np.tanh(2.2 * (x + click)) * np.exp(-t * .35)
    return x * np.minimum(t / .004, 1) * np.minimum((d - t) / .04, 1)

def kick():
    t = tt(.4); return np.tanh(2 * np.sin(2 * np.pi * (50 * t + 7 * (1 - np.exp(-t * 35))))) * np.exp(-t * 9)
def clap():
    t = tt(.35); n = bp(rng.normal(0, 1, len(t)), 900, 6000)
    env = sum(np.exp(-np.maximum(t - o, 0) * 60) * (t >= o) for o in (0, .011, .022)) + .6 * np.exp(-t * 14)
    return n * env * .5 + np.sin(2 * np.pi * 200 * t) * np.exp(-t * 35) * .3
def hat(o=False):
    t = tt(.22 if o else .045); return hp(rng.normal(0, 1, len(t)), 8000) * np.exp(-t * (16 if o else 150))
def doum():                                            # darbuka low stroke
    t = tt(.5); return np.sin(2 * np.pi * (95 * t + 12 * (1 - np.exp(-t * 30)))) * np.exp(-t * 7)
def tek():                                             # darbuka rim stroke
    t = tt(.12); return (bp(rng.normal(0, 1, len(t)), 2500, 7000) * .6 + np.sin(2 * np.pi * 620 * t)) * np.exp(-t * 55)
def boom():
    t = tt(3); return np.tanh(1.8 * np.sin(2 * np.pi * (30 * t + 6 * (1 - np.exp(-t * 8))))) * np.exp(-t * 1.3)
def riser(d):
    t = tt(d); return hp(rng.normal(0, 1, len(t)), 1500) * (t / d) ** 2.5

# ---- melodic material (beat, midi, beats) ----------------------------------------------------
# Hicaz violin riff over 2 bars: A Bb A G F E F D | C# D E
RIFF = [(0, 81, .5), (.5, 82, .5), (1, 81, .5), (1.5, 79, .5), (2, 77, 1), (3, 76, .5), (3.5, 77, .5),
        (4, 74, 1.5), (5.5, 73, .5), (6, 74, 1), (7, 76, 1)]
RIFF_B = [(0, 81, 1), (1, 82, .5), (1.5, 81, .5), (2, 79, .5), (2.5, 77, .5), (3, 76, 1),
          (4, 73, .75), (4.75, 74, .25), (5, 76, .5), (5.5, 77, .5), (6, 76, 2)]

def play(t0, notes, v, oct=0, pan=.15):
    prev = None
    for b, m, d in notes:
        put(violin(m + oct, d * B * .97, slide_from=(prev + oct - .6 if prev and m > prev else None)), t0 + b * B, v, pan, .45)
        prev = m

def drums(t, sect):
    full = sect in ('chorus', 'last')
    for k in range(4):
        u = t + k * B
        # kick: beat 1, the "and" of 2 in chorus, beat 3 light
        if k == 0: put(kick(), u, .55, 0, .03)
        if k == 2 and full: put(kick(), u + B / 2, .4, 0, .03)
        if k in (1, 3): put(clap(), u, .32 if full else .24, 0, .2)
        # trap hats: 8ths in verse, 16ths in chorus, triplet roll at the end of every 2nd bar
        steps = 4 if full else 2
        for s in range(steps):
            put(hat(), u + s * B / steps, .07 + .03 * (s == 0), .3, .05)
    if full:
        put(hat(True), t + 3.5 * B, .05, -.3, .15)
    roll0 = t + 3 * B
    if int(round((t - T0) / BAR)) % 2 == 1:
        for s in range(6): put(hat(), roll0 + s * B / 6, .05 + .01 * s, -.3, .05)
    # darbuka groove (maqsum-ish) on top
    for b, kind in ((0, 'd'), (1, 't'), (1.5, 't'), (2, 'd'), (3, 't'), (3.5, 't'), (3.75, 't')):
        put(doum() if kind == 'd' else tek(), t + b * B, .14 if kind == 'd' else .06, -.4 if kind == 't' else .1, .2)

def harmony(t, c, d, sect, energy):
    put(strings([n - 12 for n in CH[c]] + CH[c], d, 900 + 700 * energy, a=.25 if energy else .6), t, .16 + .05 * energy, 0, .5)
    r = ROOT[c] + (12 if ROOT[c] < 33 else 0) - 12
    if energy >= 1:
        # saz arpeggio, 8ths
        arp = [CH[c][0] + 12, CH[c][2] + 12, CH[c][1] + 12, CH[c][2] + 12]
        for i in range(int(round(d / (B / 2)))):
            put(baglama(arp[i % 4], .8 + .2 * (i % 4 == 0)), t + i * B / 2, .05, np.sin(i * 1.3) * .5, .3)
    else:
        for j, m in enumerate(CH[c]): put(piano(m, 3), t + j * .12, .1, -.2 + .2 * j, .55)
    return r

# ---- arrange -----------------------------------------------------------------------------------
bass_notes = []
for i, (c1, c2, sect) in enumerate(FORM):
    t = T0 + i * BAR
    energy = {'intro': 0, 'rise': 0, 'verse': 1, 'pre': 1, 'chorus': 2, 'last': 2, 'break': 0,
              'drop': 0, 'bridge': 0, 'bridge2': 0}[sect]
    for h, c in enumerate((c1, c2)):
        if sect == 'break' or (sect == 'rise' and h == 1): continue
        if c1 == c2 and h == 1: continue
        dur = BAR if c1 == c2 else BAR / 2
        r = harmony(t + h * BAR / 2, c, dur, sect, energy)
        if sect in ('verse', 'pre', 'chorus', 'last', 'bridge2'):
            bass_notes.append((t + h * BAR / 2, r, dur))
    if sect in ('verse', 'chorus', 'last'):
        drums(t, sect)
    if sect == 'pre':
        for k in range(4): put(kick(), t + k * B, .35, 0, .03)
        n = 16 if FORM[i][0] == 'A' else 8
        for k in range(n): put(clap(), t + k * BAR / n, .06 + .14 * k / n, 0, .25)
    if sect in ('bridge', 'bridge2'):
        put(kick(), t, .35, 0, .05)
        for b in (0, 2): put(doum(), t + b * B, .12, .1, .3)
        for b in (1, 1.5, 3, 3.5): put(tek(), t + b * B, .05, -.4, .3)
    if sect in ('chorus', 'last') and FORM[i - 1][2] not in ('chorus',):
        put(boom(), t, .3, 0, .4)
    if sect in ('rise',) or (sect == 'pre' and FORM[i][0] == 'A') or sect == 'bridge2':
        put(riser(BAR), t, .1, 0, .5)
    if sect == 'break':
        put(boom(), t, .25, 0, .7)

# 808 line, gliding into the next root
for j, (t, r, d) in enumerate(bass_notes):
    nxt = bass_notes[j + 1][1] if j + 1 < len(bass_notes) and abs(bass_notes[j + 1][0] - (t + d)) < .01 else None
    put(b808(r, d * .98, glide_to=nxt if nxt is not None and nxt != r and j % 3 == 2 else None), t, .42, 0, .02)

# violin: intro riff, answers between vocal phrases, and the hook in the last chorus
play(T0 + 0 * BAR, RIFF, .07)
play(T0 + 2 * BAR, RIFF_B, .07)
for bar in (9, 20, 27, 31, 39):
    play(T0 + bar * BAR + 2 * B, RIFF[:6], .045, pan=-.2)
play(T0 + 34 * BAR, RIFF, .04, oct=-12, pan=-.3)
play(T0 + 38 * BAR, RIFF_B, .04, oct=-12, pan=-.3)
# ending
put(boom(), END, .35, 0, .6)
put(strings([50, 57, 62, 65, 69], 3.0, 1400, .05, 2.5), END, .28, 0, .6)
put(piano(62, 4), END, .12, 0, .6); put(piano(69, 4), END + .15, .1, .2, .6); put(piano(74, 4), END + .3, .08, -.2, .6)

# ---- reverb & master ---------------------------------------------------------------------------
def reverb(x, secs=2.6, decay=2.2):
    L = int(secs * SR)
    ir = np.stack([lp(hp(rng.normal(0, 1, L), 200), 6000) for _ in (0, 1)], 1) * np.exp(-np.arange(L) / SR * decay)[:, None]
    ir[:int(.025 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
    return np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)

inst = dry + reverb(wet) * .55
inst = hp(inst, 28)
inst /= np.abs(inst).max()

def load_mp3(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float64) / 32768

def master(x, drive=1.5):
    x = x / np.abs(x).max()
    x = x * np.clip((T - np.arange(len(x)) / SR) / 2.5, 0, 1)[:, None]
    return np.tanh(x * drive) / np.tanh(drive) * .94

if instrumental_only:
    wavfile.write(args[1], SR, (master(inst, 1.5) * 32767).astype(np.int16))
    raise SystemExit(0)

vox = load_mp3(sys.argv[1])
v = np.zeros((N, 2)); v[:min(N, len(vox))] = vox[:N]
v = hp(v, 110)
v = v + 1.8 * bp(v, 2500, 6000, 1) * .25                 # a little presence
v = v / (np.abs(v).max() + 1e-9)
vwet = reverb(v, 1.8, 3.0)
vox_bus = v * .95 + vwet * .22
# light sidechain: duck the beat 3 dB under the voice
env = np.convolve(np.abs(v).mean(1), np.ones(int(.08 * SR)) / int(.08 * SR), 'same')
duck = 1 - .3 * np.clip(env / (env.max() * .35), 0, 1)
mix = inst * .62 * duck[:, None] + vox_bus * .78
y = master(mix, 1.6)
print('length', round(T, 1), 's  peak', round(float(np.abs(y).max()), 3), ' rms', round(float(np.sqrt((y ** 2).mean())), 3))
wavfile.write(sys.argv[2], SR, (y * 32767).astype(np.int16))
if len(sys.argv) > 3:
    wavfile.write(sys.argv[3], SR, (master(inst, 1.5) * 32767).astype(np.int16))
