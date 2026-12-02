"""Original synthesized score + sound design + 3-voice narration mix for Noah's story."""
import json, math
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, fftconvolve, butter, sosfilt

SR = 44100
D = __import__('os').environ.get('JOB', '.')
TL = json.load(open(D + '/timeline.json'))
TOTAL, LINES = TL['total'], TL['lines']
N = int((TOTAL + 2) * SR)
rng = np.random.RandomState(9)
tt_all = np.arange(N) / SR

order = []
for l in LINES:
    if l['scene'] not in order:
        order.append(l['scene'])
starts = {k: min(l['start'] for l in LINES if l['scene'] == k) for k in order}
SS_ = {k: (0.0 if i == 0 else starts[k] - 0.18) for i, k in enumerate(order)}
LS_ = {l['key']: l for l in LINES}


def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
def sos(kind, f, order=2): return butter(order, np.array(f) / (SR / 2), kind, output='sos')
def lp(x, f): return sosfilt(sos('low', f), x)
def hp(x, f): return sosfilt(sos('high', f), x)
def bp(x, lo, hi): return sosfilt(sos('band', [lo, hi]), x)


def add(buf, sig, t0, g=1.0):
    i = int(t0 * SR)
    if i < 0:
        sig = sig[-i:]; i = 0
    j = min(len(buf), i + len(sig))
    if j > i:
        buf[i:j] += sig[:j - i] * g


def env(n, a, r):
    e = np.ones(n)
    A, R = max(1, int(a * SR)), max(1, int(r * SR))
    e[:A] = np.linspace(0, 1, A)[:n]
    e[-R:] *= np.linspace(1, 0, R)
    return e


def pad(f, dur, bright=0.4, det=0.12, vib=0.0, a=1.0, r=1.5):
    n = int((dur + r) * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for dd in (-det, 0, det):
        ff = f * 2 ** (dd / 12) * (1 + vib * 0.004 * np.sin(2 * np.pi * 5 * t))
        ph = 2 * np.pi * np.cumsum(ff) / SR
        for h in range(1, 7):
            s += np.sin(h * ph + dd * h) / h ** (1.7 - bright * 0.7)
    return lp(s, 700 + 2500 * bright) * env(n, a, r) / 6


def mbox(f, vel=1.0, wobble=0.0):
    n = int(2.2 * SR); t = np.arange(n) / SR
    fm = f * (1 + wobble * 0.012 * np.sin(2 * np.pi * 4.5 * t))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    s = np.sin(ph) + 0.35 * np.sin(2 * ph) * np.exp(-t * 6) + 0.18 * np.sin(3.01 * ph) * np.exp(-t * 9) + 0.07 * np.sin(4.2 * ph) * np.exp(-t * 14)
    return s * np.exp(-t * 2.8) * np.minimum(1, t / 0.003) * vel * 0.5


def pluck(f, vel=1.0):
    n = int(0.9 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) * np.exp(-t * 20)
    return lp(s * np.exp(-t * 7) * np.minimum(1, t / 0.002), 3000) * vel * 0.5


def reverb(x, secs=2.5, wet=0.35, seed=1):
    r = np.random.RandomState(seed); n = int(secs * SR); t = np.arange(n) / SR
    ir = lp(r.randn(n) * np.exp(-t * 6.9 / secs), 6000); ir /= np.sqrt(np.sum(ir ** 2))
    return x * (1 - wet) + fftconvolve(x, ir)[:len(x)] * wet * 1.4


def noise(n, seed=None):
    return (np.random.RandomState(seed) if seed is not None else rng).randn(n)


END = {k: (SS_[order[i + 1]] if i + 1 < len(order) else TOTAL) for i, k in enumerate(order)}


def bass(f, dur):
    n = int((dur + 0.4) * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * env(n, 0.02, 0.4) * 0.5


def chord(buf, notes, t0, d, g=0.12, bright=0.45, vib=0.0, a=0.4, r=1.0, oct_=0):
    for m in notes:
        add(buf, pad(midi(m + oct_), d, bright, vib=vib, a=a, r=r), t0, g)


def kick():
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (120 * np.exp(-tt * 20) + 45) * tt) * np.exp(-tt * 14)


def shaker():
    n = int(0.08 * SR); tt = np.arange(n) / SR
    return hp(noise(n), 5000) * np.exp(-tt * 60) * 0.5


def shimmer(d=1.4, f0=1760):
    out = np.zeros(int((d + 2.2) * SR))
    for k_, s_ in enumerate([0, 4, 7, 12, 16, 19, 24]):
        add(out, mbox(f0 * 2 ** (s_ / 12) / 2, 0.5), k_ * d / 7)
    return out


# ------------------------------------------------ formant voice synth for puppy + kitten
def formant_voice(f0, formants, amp, noise_amt=0.05, nh=40):
    """f0: array Hz per sample; formants: list of (Fcurve, bw); amp: envelope array."""
    n = len(f0)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    out = np.zeros(n)
    for k in range(1, nh + 1):
        fk = f0 * k
        g = np.zeros(n)
        for Fc, bw in formants:
            g += 1.0 / (1 + ((fk - Fc) / bw) ** 2)
        g *= (fk < 9000)
        out += np.sin(k * ph) * g / k ** 0.6
    out += bp(noise(n), 1500, 7000) * noise_amt * 3
    return out * amp / (np.max(np.abs(out)) + 1e-9)


def yip(pitch=1.0, d=0.16):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
    f0 = pitch * (780 + 420 * np.sin(np.pi * np.minimum(u * 1.6, 1)) - 300 * u)
    F1 = np.full(n, 900.0) + 400 * np.sin(np.pi * u); F2 = np.full(n, 1900.0); F3 = np.full(n, 3200.0)
    a = np.minimum(1, tt / 0.008) * np.exp(-np.maximum(0, tt - 0.03) * 22)
    return formant_voice(f0, [(F1, 160), (F2, 250), (F3, 400)], a, 0.08)


def bark(pitch=1.0, d=0.22):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
    f0 = pitch * (520 + 180 * np.sin(np.pi * np.minimum(u * 2, 1)) - 200 * u) * (1 + 0.03 * noise(n, 2))
    a = np.minimum(1, tt / 0.006) * np.exp(-np.maximum(0, tt - 0.04) * 16)
    return np.tanh(2.0 * formant_voice(f0, [(np.full(n, 750.0), 180), (np.full(n, 1500.0), 260), (np.full(n, 2600.0), 400)], a, 0.15))


def whimper(d=0.5):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
    f0 = 900 + 250 * np.sin(np.pi * u) * (1 + 0.04 * np.sin(2 * np.pi * 9 * tt))
    a = np.sin(np.pi * u) ** 0.8
    return formant_voice(f0, [(np.full(n, 1000.0), 150), (np.full(n, 2400.0), 300)], a, 0.04)


def meow(pitch=1.0, d=0.6, sad=False):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
    if sad:
        f0 = pitch * (620 + 120 * np.sin(np.pi * u) - 180 * u)
    else:
        f0 = pitch * (560 + 260 * np.sin(np.pi * np.minimum(u * 1.3, 1)) - 120 * u)
    f0 = f0 * (1 + 0.015 * np.sin(2 * np.pi * 6 * tt))
    # vowel glide  i -> a -> u  ("mi-a-ow")
    F1 = np.interp(u, [0, 0.35, 0.8, 1], [350, 950, 700, 400])
    F2 = np.interp(u, [0, 0.35, 0.8, 1], [2500, 1700, 1100, 900])
    a = np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.12) ** 1.2
    return formant_voice(f0, [(F1, 130), (F2, 200), (np.full(n, 3300.0), 400)], a, 0.03)


def splash():
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return bp(noise(n), 800, 5000) * np.exp(-tt * 18) * 0.6 + lp(noise(n), 400) * np.exp(-tt * 25) * 0.3



def piano(f, vel=1.0, dur=2.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = np.zeros(n)
    for h, (a, dec) in enumerate([(1.0, 1.6), (0.45, 2.4), (0.22, 3.2), (0.12, 4.5), (0.06, 6.0), (0.03, 8.0)], start=1):
        inh = 1 + 0.0004 * h * h
        s += a * np.sin(2 * np.pi * f * h * inh * tt + 0.3 * h) * np.exp(-tt * dec * (1 + f / 1200))
    ham = bp(noise(n), 800, 4000) * np.exp(-tt * 120) * 0.08
    return lp((s + ham) * np.minimum(1, tt / 0.004), 5000) * vel * 0.35



def formant_voice(f0, formants, amp, noise_amt=0.05, nh=40):
    """f0: array Hz per sample; formants: list of (Fcurve, bw); amp: envelope array."""
    n = len(f0)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    out = np.zeros(n)
    for k in range(1, nh + 1):
        fk = f0 * k
        g = np.zeros(n)
        for Fc, bw in formants:
            g += 1.0 / (1 + ((fk - Fc) / bw) ** 2)
        g *= (fk < 9000)
        out += np.sin(k * ph) * g / k ** 0.6
    out += bp(noise(n), 1500, 7000) * noise_amt * 3
    return out * amp / (np.max(np.abs(out)) + 1e-9)


def yip(pitch=1.0, d=0.16):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
    f0 = pitch * (780 + 420 * np.sin(np.pi * np.minimum(u * 1.6, 1)) - 300 * u)
    F1 = np.full(n, 900.0) + 400 * np.sin(np.pi * u); F2 = np.full(n, 1900.0); F3 = np.full(n, 3200.0)
    a = np.minimum(1, tt / 0.008) * np.exp(-np.maximum(0, tt - 0.03) * 22)
    return formant_voice(f0, [(F1, 160), (F2, 250), (F3, 400)], a, 0.08)



# ================================================ MUSIC
music = np.zeros(N); pn = np.zeros(N)
C, G, Am, F, Em, Dm = [60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60], [52, 55, 59], [50, 53, 57]
beat = 60 / 108


def bouncy(t0, t1, prog, g=1.0, mel=None):
    t = t0; i = 0
    while t < t1 - 0.05:
        ch = prog[i % len(prog)]
        for b in range(4):
            tb = t + b * beat
            if tb >= t1: break
            add(pn, piano(midi(ch[0] - 24 + (7 if b % 2 else 0)), 0.7 * g, 1.5), tb, 1.0)
            add(pn, piano(midi(ch[(b + 1) % 3]), 0.45 * g, 1.2), tb + beat / 2, 1.0)
            n = int(0.05 * SR); tt = np.arange(n) / SR
            add(music, hp(noise(n), 6000) * np.exp(-tt * 80), tb + beat / 2, 0.05 * g)
        if mel:
            for j, m in enumerate(mel[i % len(mel)]):
                if m and t + j * beat / 2 < t1:
                    add(pn, mbox(midi(m), 0.9), t + j * beat / 2, 0.28 * g)
        t += beat * 4; i += 1


theme = [[72, None, 76, 79, 76, None, 72, None], [74, None, 77, 81, 79, None, 74, None], [76, 79, 84, None, 81, 79, 76, None], [74, 72, 71, 72, None, None, None, None]]
bouncy(0.0, SS_['dark'], [C, Am, F, G], 0.9, theme)
# dark + storm + shiver: low drone + tension pulses
ds = SS_['dark']; de = SS_['door']
add(music, pad(midi(38), de - ds + 0.5, 0.2, 0.25, a=1.0, r=0.8), ds, 0.28)
add(music, pad(midi(45), de - ds + 0.5, 0.25, 0.3, a=1.5, r=0.8), ds, 0.14)
t = SS_['storm']
while t < de:
    add(pn, piano(midi(45), 0.6, 1.0), t, 1.0); add(pn, piano(midi(46), 0.4, 1.0), t + beat, 1.0)
    t += beat * 2
# door: warm swell, then inside/huddle: tender piano
for m in (60, 64, 67, 72):
    add(music, pad(midi(m - 12), 2.5, 0.6, vib=1.0, a=0.8), SS_['door'] + 0.6, 0.1)
seq = [F, C, G, Am, F, C]
ts = SS_['inside']; te = SS_['morning']; d = (te - ts) / len(seq)
mel2 = [76, 74, 72, 74, 76, 79, 77, 76, 74, 72, 74, 72]
for i, ch in enumerate(seq):
    add(pn, piano(midi(ch[0] - 24), 0.8, 3.0), ts + i * d, 1.0)
    for j, m in enumerate([ch[0] - 12, ch[1] - 12, ch[2] - 12, ch[1] - 12]):
        add(pn, piano(midi(m), 0.4, 2.0), ts + i * d + j * d / 4, 1.0)
    add(pn, piano(midi(mel2[(2 * i) % 12]), 0.75, 2.5), ts + i * d, 1.0)
    add(pn, piano(midi(mel2[(2 * i + 1) % 12]), 0.6, 2.5), ts + i * d + d / 2, 1.0)
    for m in ch:
        add(music, pad(midi(m), d, 0.7, vib=1.0, a=0.5), ts + i * d, 0.05)
# morning + moral: uplifting reprise
bouncy(SS_['morning'], TOTAL - 1.4, [F, C, G, C, F, G, C, C], 1.0, theme)
for m in (72, 76, 79, 84):
    add(pn, piano(midi(m), 0.9, 3.0), TOTAL - 1.3, 0.8)
music = reverb(music, 2.2, 0.3, 2) + reverb(pn, 2.2, 0.32, 3)

# ================================================ SFX
sfx = np.zeros(N)
def span(a, b, fade=0.5):
    return np.clip(np.minimum((tt_all - a) / fade, (b - tt_all) / fade), 0, 1)
# polar breeze (day) and blizzard (night)
wind_lo = bp(noise(N, 5), 150, 900); wind_hi = bp(noise(N, 6), 600, 2500)
mod = 0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * tt_all) * np.sin(2 * np.pi * 0.07 * tt_all + 1)
storm = span(SS_['dark'] + 0.5, SS_['inside'], 0.6)
inside = span(SS_['inside'], SS_['morning'], 0.3)
sfx += wind_lo * mod * (0.03 + 0.5 * storm + 0.06 * inside) * 0.4
sfx += wind_hi * mod * (0.01 + 0.3 * storm) * 0.35
sfx += lp(noise(N, 7), 500) * span(0, SS_['dark'], 0.5) * 0.008

def chatter(pitch=1.0, n=4):
    out = np.zeros(int(0.9 * SR))
    for k in range(n):
        d = 0.09; nn = int(d * SR); tt = np.arange(nn) / SR; u = tt / d
        f0 = pitch * (900 + 300 * np.sin(np.pi * u)) * (1.0 + 0.15 * k % 2)
        a = np.sin(np.pi * u) ** 0.7
        add(out, formant_voice(f0, [(np.full(nn, 1100.0), 180), (np.full(nn, 2500.0), 300)], a, 0.05), k * 0.13)
    return out

def thunk():
    n = int(0.3 * SR); tt = np.arange(n) / SR
    return lp(noise(n), 400) * np.exp(-tt * 25) + np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 18) * 0.5 + bp(noise(n), 2000, 6000) * np.exp(-tt * 60) * 0.2

def whoosh(d=0.6):
    n = int(d * SR); tt = np.arange(n) / SR
    return bp(noise(n), 800, 5000) * np.sin(np.pi * tt / d) ** 2

def creak(d=0.8):
    n = int(d * SR); tt = np.arange(n) / SR
    rate = 40 + 50 * np.sin(np.pi * tt / d)
    pulses = (np.diff(np.floor(np.cumsum(rate) / SR), prepend=0) > 0).astype(float) + 0.1 * noise(n)
    return (bp(pulses, 300, 500) * 3 + bp(pulses, 800, 1200)) * np.sin(np.pi * tt / d)

LK = {l['key']: l for l in LINES}
def after(key, dt=0.02):
    return LK[key]['start'] + LK[key]['dur'] + dt

add(sfx, chatter(1.0, 5), after('laugh', 0.0), 0.12)
add(sfx, chatter(1.15, 4), SS_['laugh'] + 0.05, 0.06)
for k in range(3):
    add(sfx, whoosh(0.7), SS_['blocks'] + 0.3 + k * 1.1, 0.05)
add(sfx, thunk(), SS_['smile'] + 1.0, 0.25)
for k in range(5):
    add(sfx, thunk(), SS_['grow'] + 0.2 + k * 0.5, 0.15)
add(sfx, chatter(1.2, 6), SS_['giggle'] + 0.1, 0.08)
add(sfx, chatter(1.1, 4), after('giggle_g', 0.0), 0.12)
add(sfx, whoosh(2.0) * 1.5, SS_['storm'] - 0.45, 0.18)
add(sfx, creak(0.7), SS_['door'] + 0.05, 0.2)
add(sfx, chatter(1.3, 3), after('door_p', 0.0), 0.12)
add(sfx, chatter(1.2, 5), after('morning', 0.0), 0.1)
for k in range(4):
    add(sfx, thunk(), SS_['morning'] + 0.4 + k * 0.9, 0.08)
def shimmer(d=1.0, f0=1760):
    out = np.zeros(int((d + 2.2) * SR))
    for k_, s_ in enumerate([0, 4, 7, 12, 16, 19, 24]):
        add(out, mbox(f0 * 2 ** (s_ / 12) / 2, 0.5), k_ * d / 7)
    return out
add(sfx, reverb(shimmer(1.0, 1760), 2.0, 0.5), SS_['smile'] + 1.0, 0.1)
add(sfx, reverb(shimmer(1.2, 2093), 2.0, 0.5), SS_['huddle'] + 0.3, 0.1)
sfx = reverb(sfx, 1.0, 0.12, 4)

# ================================================ VOICES + MIX
vo = np.zeros(N)
for l in LINES:
    x, sr = sf.read(f"{D}/vo_{l['key']}.wav")
    x = resample_poly(x, 147, 80)
    add(vo, x, l['start'], {'N': 1.0, 'P': 1.05, 'G': 1.0}[l['speaker']])
e = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
e = np.convolve((e > 0.01).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
music *= (1 - 0.72 * e); sfx *= (1 - 0.7 * e)
M = music * 0.45; X = sfx * 1.0
L_ = int(TOTAL * SR)
mix = (vo + M + X)[:L_]
fade = int(0.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
peak = np.max(np.abs(vo)) / 0.5
mix = mix / peak
mix = np.where(np.abs(mix) > 0.7, np.sign(mix) * (0.7 + 0.25 * np.tanh((np.abs(mix) - 0.7) / 0.25)), mix)
sf.write(D + '/mix.wav', np.stack([mix, mix], 1), SR)
sf.write(D + '/voice_track.wav', (vo / peak)[:L_], SR)
sf.write(D + '/music_stem.wav', (M / peak)[:L_], SR)
sf.write(D + '/sfx_stem.wav', (X / peak)[:L_], SR)
print('ok', TOTAL)
