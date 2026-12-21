"""Mavi Eşik — full vocal arrangement. Run with Python 3 and NumPy. Outputs two 24-bit WAVs and a timed Turkish lyric sheet beside this file. Pitches are MIDI notes; rhythm positions are eighth notes in 12/8."""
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




from dataclasses import dataclass


@dataclass(frozen=True)
class Phrase:
    syllables: str
    onsets: tuple
    pitches: tuple
    release: float = 20.75

    @property
    def text(self):
        return self.syllables.replace("-", "")

    def notes(self):
        count = len(self.syllables.replace("-", " ").split())
        if count != len(self.onsets) or count != len(self.pitches):
            raise ValueError(f"Syllable / note mismatch: {self.text}")
        ends = (*self.onsets[1:], self.release)
        for pos, stop, pitch in zip(self.onsets, ends, self.pitches):
            if not 0 <= pos < stop <= 24:
                raise ValueError(f"Invalid note position: {self.text}")
            yield pos, (stop - pos) * STEP - .027, pitch


# Each phrase lasts two bars, including its written breath.
VERSE_1 = (
    Phrase("Sa-at al-tı, ev ses-siz.", (0,2,3,5,9,12,15), (50,53,57,55,52,53,50)),
    Phrase("İ-ki fin-can yan ya-na.", (1,2,3,6,9,12,15), (52,55,59,57,55,52,55)),
    Phrase("Se-nin-ki-nin kul-pu kı-rık.", (0,2,3,5,7,9,12,15), (53,55,57,57,60,57,55,52)),
    Phrase("E-lim git-ti, bı-rak-tım.", (1,3,6,8,12,14,15), (55,57,59,57,55,52,57)),
)
VERSE_2 = (
    Phrase("Kö-şe-de bir çay o-ca-ğı.", (0,1.5,3,6,9,12,14,15), (50,53,57,55,57,55,53,50)),
    Phrase("İ-ki çay de-dim yi-ne.", (1,2,3,6,9,12,15), (52,55,59,57,55,52,55)),
    Phrase("Son-ra dön-düm, “Bi-ri kal-sın.”", (0,2,3,5,9,11,12,15), (53,55,57,57,60,57,55,52)),
    Phrase("Bir san-dal-ye çek-tim ca-ma.", (0,2,3,5,6,9,12,15), (55,55,57,55,59,57,55,57)),
)
LIFT_1 = (
    Phrase("A-nah-tar av-cum-da ı-lık.", (0,2,3,6,8,9,12,15), (53,55,57,55,57,59,57,55)),
    Phrase("Çek-tim ka-pı-yı u-sul-ca.", (0,2,4,6,8,12,14,15), (55,57,57,59,60,59,57,57), 19.5),
)
LIFT_2 = (
    Phrase("İlk yu-dum di-li-mi yak-tı.", (0,2,3,6,8,9,12,15), (53,55,57,55,57,59,57,55)),
    Phrase("Ço-cuk gi-bi gül-düm or-da.", (0,2,4,6,8,12,14,15), (55,57,57,59,60,59,57,57), 19.5),
)
HOOK = Phrase("Bir a-dım, bir a-dım.", (0,3,4.5,12,15,16.5), (57,60,62,57,60,62), 21)
CHORUS = (
    HOOK,
    Phrase("Ma-vi e-şi-ği aş-tım.", (0,2,4,6,8,12,15), (60,57,55,57,59,57,55)),
    HOOK,
    Phrase("Bu sa-bah ba-na kal-dı.", (0,2,3,7,9,12,15), (55,57,60,59,57,53,50), 21),
)
BRIDGE = (
    Phrase("Bir iz kal-dı av-cum-da.", (0,3,6,8,12,14,15), (53,57,55,53,52,55,52), 19.5),
    Phrase("Aç-tım e-li-mi, geç-ti.", (0,3,6,8,9,12,15), (52,55,57,55,53,52,50), 18),
)


@dataclass(frozen=True)
class Section:
    name: str
    kind: str
    chords: tuple
    phrases: tuple = ()


VERSE_CHORDS = tuple(range(8))
HOOK_CHORDS = tuple(range(8,16))
FORM = (
    Section("Giriş", "intro", (0,1,2,3)),
    Section("Birinci kıta", "verse", VERSE_CHORDS, VERSE_1),
    Section("Ön nakarat", "lift", (4,5,6,7), LIFT_1),
    Section("Nakarat", "chorus", HOOK_CHORDS, CHORUS),
    Section("Ara saz", "solo", (8,9,10,11)),
    Section("İkinci kıta", "verse2", VERSE_CHORDS, VERSE_2),
    Section("Ön nakarat", "lift", (4,5,6,7), LIFT_2),
    Section("Nakarat", "chorus", HOOK_CHORDS, CHORUS),
    Section("Köprü", "bridge", (4,5,2,7), BRIDGE),
    Section("Son nakarat", "final", HOOK_CHORDS, CHORUS),
    Section("Çıkış", "outro", (12,13,14,15)),
)


def clock(seconds):
    # Centiseconds match the vocal syllable grid more closely than whole seconds.
    n = round(100 * seconds)
    return f"{n//6000}:{n//100%60:02},{n%100:02}"


def vocal_score():
    """One source for the rehearsal tone, lyric entries and breath marks."""
    notes = []
    sheet = [
        "MAVİ EŞİK", "Türkçe sözler ve okuma rehberi",
        "12/8 • Dakikada 96 ana vuruş • Vokal aralığı Re3–Re4",
        "Her ölçü dört ana vuruş: BİR-ki-üç, İKİ-ki-üç, ÜÇ-ki-üç, DÖRT-ki-üç.",
        "Rehberdeki yumuşak sesin her yeni notası bir heceyi gösterir.",
        "İlk sözden önceki dört tık tempoyu verir. İki dosyanın zamanları aynıdır.",
        "Soldaki zaman ilk hecen, sağdaki zaman sesi bırakıp nefes alacağın an.",
        "Nakaratta ‘bir’ kısa, ‘-dım’ uzun. İkinci ‘bir adım’ aynı ezgiyle gelir.",
    ]
    bar = 0
    for section in FORM:
        sheet.extend(("", f"{clock(bar*BAR)}   {section.name}"))
        if section.phrases and len(section.phrases)*2 != len(section.chords):
            raise ValueError(section.name)
        for i, phrase in enumerate(section.phrases):
            base = (bar + i*2)*BAR
            for onset, duration, pitch in phrase.notes():
                notes.append((base + onset*STEP, duration, pitch))
            start = base + phrase.onsets[0]*STEP
            stop = base + phrase.release*STEP
            sheet.append(f"{clock(start)}    {phrase.text:<38} {clock(stop)}  [nefes]")
        if not section.phrases:
            sheet.append("(Enstrümantal)")
        bar += len(section.chords)
    return notes, "\n".join(sheet) + "\n"


def guide_tone(note, duration):
    t = timebase(duration)
    phase = TAU * hz(note) * t
    return gate(t, .018, .040) * (np.sin(phase) + .29*np.sin(2*phase) + .12*np.sin(3*phase))


def write_block(handle, signal):
    pcm = np.rint(np.clip(signal, -1, 1)*(2**23-1)).astype('<i4')
    handle.writeframesraw(pcm.view(np.uint8).reshape(-1,4)[:, :3].tobytes())


def render(folder):
    rng = np.random.default_rng(3417)
    vocal_notes, sheet = vocal_score()
    block = round(BAR * SR)
    tail = round(1.35 * SR)
    carry = np.zeros((tail, 2))
    vocal_carry = np.zeros(tail)
    bar_number = 0
    kick_sound = kick()
    with wave.open(str(folder/'Mavi Esik - Altyapi.wav'), 'wb') as backing, wave.open(
        str(folder/'Mavi Esik - Vokal Rehberi.wav'), 'wb'
    ) as guide:
        for handle in (backing, guide):
            handle.setparams((2,3,SR,0,'NONE','not compressed'))
        for section in FORM:
            for bar, chord_index in enumerate(section.chords):
                kind = section.kind
                root, chord = SCORE[chord_index]
                full = kind in ('chorus', 'final', 'solo')
                last = bar == len(section.chords)-1
                drop = last and kind in ('lift','bridge')
                close = kind == 'outro' and last
                mix = np.zeros((block+tail, 2))
                room = np.zeros_like(mix)
                melody = np.zeros(block+tail)
                mix[:tail] = carry
                melody[:tail] = vocal_carry

                def put(step, sound, gain, pan=0, send=0):
                    start = round(step*STEP*SR)
                    n = min(len(sound), len(mix)-start)
                    angle = (pan+1)*np.pi/4
                    tone = sound[:n,None]*gain*np.array([np.cos(angle),np.sin(angle)])
                    mix[start:start+n] += tone
                    if send:
                        room[start:start+n] += tone*send

                for j, pitch in enumerate(chord):
                    sustain = BAR - (.65 if drop else .08)
                    if close:
                        sustain += .85
                    put(j*.06, velvet(pitch,sustain,(j-1)*3), .077,(j-1)*.55,.29)
                if kind == 'final':
                    put(0,velvet(chord[-1]+12,BAR-.1,2),.030,.63,.42)

                for step, note, accent in CALLS[chord_index%4]:
                    if (drop and step>=8) or (close and step>1):
                        continue
                    vocal_space = section.phrases and step < 8
                    put(step,tine(note,.94,accent),(.085 if vocal_space else .19)*accent,-.38,.47)
                if kind in ('solo','outro') or (kind=='final' and bar%2==1):
                    for step,note,beats in ANSWERS[chord_index]:
                        if kind == 'final' and step < 9:
                            continue
                        put(step,reed(note,beats*STEP),.18,.28,.38)

                if kind != 'intro' or bar:
                    put(0,bass(root,STEP*(5.4 if full else 7.3)),.39 if full else .30)
                if full:
                    put(8,bass(root+7,STEP*2.5),.29)
                if kind in ('verse2','lift','final') and bar%2==1 and not last:
                    next_root = SCORE[section.chords[bar+1]][0]
                    put(11,bass(next_root-2,STEP*.88),.22)
                hits = (0,5,8) if full else (0,7.5)
                if kind == 'bridge' or kind == 'intro' and bar < 2:
                    hits = () if bar==0 else (0,)
                if kind=='outro':
                    hits = (0,) if bar<2 or last else ()
                for step in hits:
                    if not drop or step<7:
                        put(step,kick_sound,.59 if step==0 else .40)
                if not close and kind!='bridge' and (kind!='intro' or bar>=2):
                    for step in ((3,9) if full or kind in ('verse2','lift') else (6,)):
                        if not drop or step<7:
                            put(step+.05,shell(rng,not full),.26,.07,.22)
                if kind not in ('bridge','outro') and (kind!='intro' or bar>=2):
                    ticks = range(12) if full else (2,5,8,11)
                    for step in ticks:
                        if not drop or step<7:
                            put(step+rng.uniform(.006,.04),shaker(rng,.075),.060 if step%3==2 else .033,
                                (-1)**step*.5,.14)
                if kind in ('final','solo') and bar%4==3:
                    for step, gain in ((10,.07),(10.75,.10),(11.5,.14)):
                        put(step,shell(rng,True),gain,-.30,.20)

                for delay,gain in ((.037,.26),(.079,.18),(.142,.10),(STEP*1.5,.29),(STEP*3,.14),(STEP*4.5,.06)):
                    gap = round(delay*SR)
                    mix[gap:] += gain*room[:-gap,::-1]
                bar_start = bar_number*BAR
                for at,duration,pitch in vocal_notes:
                    if bar_start <= at < bar_start+BAR:
                        s = round((at-bar_start)*SR)
                        tone = guide_tone(pitch,duration)
                        melody[s:s+len(tone)] += .36*tone
                if kind=='intro' and last:
                    for beat in range(4):
                        s = round(beat*PULSE*SR)
                        t = timebase(.065)
                        melody[s:s+len(t)] += .18*np.sin(TAU*(1200 if beat==0 else 840)*t)*np.exp(-62*t)*gate(t,.001,.01)
                # Same backing mix in both files; extra headroom for the singer.
                write_block(backing, .76*np.tanh(mix[:block]*1.12))
                write_block(guide, .76*np.tanh(mix[:block]*1.12 + melody[:block,None]))
                carry = mix[block:].copy()
                vocal_carry = melody[block:].copy()
                bar_number += 1
        write_block(backing, .76*np.tanh(carry*1.12))
        write_block(guide, .76*np.tanh(carry*1.12 + vocal_carry[:,None]))
    (folder/'Mavi Esik - Sozler.txt').write_text(sheet,encoding='utf-8-sig')


if __name__ == '__main__':
    render(Path(__file__).resolve().parent)
