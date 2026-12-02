"""Original synthesized score + sound design + 3-voice narration mix for the Forbidden Door short."""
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
SS_ = {k: (0.0 if i == 0 else starts[k] - 0.15) for i, k in enumerate(order)}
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


def chord(notes, t0, d, g=0.15, bright=0.4, vib=0.0, a=0.6, r=1.2, oct_=0):
    for m in notes:
        add(music, pad(midi(m + oct_), d, bright, vib=vib, a=a, r=r), t0, g)


def bass(f, dur):
    n = int((dur + 0.6) * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)
    return s * env(n, 0.05, 0.6) * 0.5


def tom(f=100, d=0.5):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f - 0.5 * f * tt) * tt) * np.exp(-tt * 7) + 0.3 * bp(noise(n), 80, 900) * np.exp(-tt * 25)


def boom_s(d=3.0, f0=70):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 * np.exp(-tt * 1.0) + 25) / SR) * np.exp(-tt * 1.6)


music = np.zeros(N); mb = np.zeros(N)
Am, F_, C_, G_, Dm, E_ = [57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62], [50, 53, 57], [52, 56, 59]

# --- village: lute-like arpeggios, warm
t0, t1 = 0.0, SS_['castle']
for i, ch in enumerate([Am, F_, C_, G_]):
    d = (t1 - t0) / 4
    chord(ch, t0 + i * d, d, 0.07, 0.35)
    for k in range(6):
        add(mb, pluck(midi(ch[k % 3] + 12 + (12 if k == 3 else 0)), 0.8 if k % 3 == 0 else 0.55), t0 + i * d + k * d / 6, 0.32)
# --- mystery: castle -> handle
ms, me = SS_['castle'], SS_['boom']
add(music, pad(midi(33), me - ms, 0.15, 0.2, a=1.5, r=0.3), ms, 0.45)
add(music, pad(midi(40), me - ms, 0.2, 0.25, a=3.0, r=0.3), ms, 0.18)
motif = [69, 72, 76, 75, 74, 72, 71, 68]
t = ms + 0.3; k = 0
while t < SS_['handle']:
    add(mb, mbox(midi(motif[k % 8] + 12), 0.6 if k % 2 else 0.8, wobble=1.0), t, 0.24)
    k += 1; t += 0.43
chord([45, 52, 57, 60], SS_['warning'], END['warning'] - SS_['warning'] + 0.6, 0.11, 0.6, a=1.0)   # ominous swell
# handle: rising tension riser
d = me - SS_['handle']
n = int(d * SR); tt = np.arange(n) / SR
riser = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (tt / d * 1.5)) / SR) * (tt / d) ** 2 + bp(noise(n), 400, 5000) * (tt / d) ** 3 * 0.4
add(music, riser, SS_['handle'], 0.13)
# --- boom: impact
add(music, boom_s(3.5), SS_['boom'] + 0.045, 0.4)
chord([45, 52, 57, 60, 63], SS_['boom'], 0.5, 0.07, 0.9, a=0.01, r=2.5)
# --- reveal / back / whisper: epic low choir & slow drums
rs = SS_['reveal']
chord([38, 45, 50, 53], rs + 0.6, SS_['whisper'] - rs, 0.14, 0.3, a=1.5)
for b in range(6):
    add(music, tom(70, 0.8), rs + 1.2 + b * 0.95, 0.3)
chord([45, 48, 52], SS_['whisper'] + 1.2, END['whisper'] - SS_['whisper'], 0.12, 0.35, vib=1.0)
# --- chain / story: emotional strings Am-F-C-G + sad music box
es = SS_['chain']
prog = [Am, F_, C_, G_, Am, F_]
d = (SS_['key'] - es) / len(prog)
mel = [76, 74, 72, 71, 72, 74, 76, 79, 77, 76, 74, 72]
for i, ch in enumerate(prog):
    chord(ch, es + i * d, d, 0.11, 0.65, vib=1.0, a=0.8)
    chord(ch, es + i * d, d, 0.05, 0.8, vib=1.0, a=1.0, oct_=12)
    add(music, bass(midi(ch[0] - 12), d), es + i * d, 0.3)
for j, m in enumerate(mel):
    if es + j * d / 2 < SS_['key']:
        add(mb, mbox(midi(m), 0.8), es + j * d / 2, 0.26)
# --- key: hopeful rise
ks = SS_['key']
for i, ch in enumerate([F_, G_]):
    chord(ch, ks + i * 1.4, 1.4, 0.12, 0.55, a=0.4)
for j in range(8):
    add(mb, mbox(midi(72 + [0, 4, 7, 12, 7, 12, 16, 19][j]), 0.7), ks + 0.2 + j * 0.33, 0.24)
# --- transform: magical rising arpeggios to big major chord
ts = SS_['transform']; d = END['transform'] - ts
for j in range(int(d / 0.12)):
    add(mb, mbox(midi(60 + [0, 4, 7, 12, 16, 19, 24, 28][j % 8] + 12 * (j // 8 % 2)), 0.55), ts + j * 0.12, 0.2)
chord([48, 55, 60, 64, 67], END['transform'] - 0.3, 1.5, 0.15, 0.85, a=0.05)
# --- shock: suspended chord
chord([50, 55, 60, 62], SS_['shock'], END['shock'] - SS_['shock'], 0.12, 0.6, a=0.3)
# --- prince + final: triumphant
fs = SS_['prince']
tri = [(C_, 1.0), (G_, 1.0), (Am, 1.0), (F_, 1.0)]
t = fs
seq = [C_, G_, Am, F_, C_, G_, F_, C_]
d = (SS_['moral'] - fs) / len(seq)
fan = [72, 76, 79, 84, 83, 79, 81, 77, 76, 79, 84, 88]
for i, ch in enumerate(seq):
    chord(ch, fs + i * d, d, 0.08, 0.8, a=0.1)
    add(music, bass(midi(ch[0] - 12), d), fs + i * d, 0.25)
    add(music, tom(110, 0.4), fs + i * d, 0.22)
    add(music, tom(150, 0.3), fs + i * d + d / 2, 0.14)
for j, m in enumerate(fan):
    add(mb, pluck(midi(m), 1.0), fs + 0.2 + j * d * len(seq) / len(fan) * 0.9, 0.32)
# --- moral: warm resolution
mo = SS_['moral']
for i, ch in enumerate([F_, C_]):
    chord(ch, mo + i * 2.0, 2.0 if i == 0 else TOTAL - mo - 2.0, 0.14, 0.6, vib=1.0, a=0.6, r=1.0)
for j, m in enumerate([72, 74, 76, 79, 77, 76, 72]):
    add(mb, mbox(midi(m), 0.8), mo + 0.3 + j * 0.5, 0.26)
add(mb, mbox(midi(84), 1.0), TOTAL - 1.2, 0.3)
music = reverb(music, 2.8, 0.35, 2) + reverb(mb, 2.5, 0.45, 3)


def growl(d, f0=48, rough=1.0, seed=4):
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 0.15 * np.sin(2 * np.pi * 0.8 * tt)) * (1 + 0.04 * noise(n, seed).cumsum() / np.sqrt(np.arange(1, n + 1)))
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt) * rough
    s = lp(saw * am, 700) + bp(noise(n, seed + 1), 150, 900) * 0.6 * am
    s = np.tanh(2.5 * s)
    return s * np.minimum(1, tt / 0.25) * np.minimum(1, (d - tt) / 0.5)


def shimmer(d=1.4, f0=1760):
    out = np.zeros(int((d + 2.2) * SR))
    for k_, s_ in enumerate([0, 4, 7, 12, 16, 19, 24]):
        add(out, mbox(f0 * 2 ** (s_ / 12) / 2, 0.5), k_ * d / 7)
    return out

# ================================================ SFX
sfx = np.zeros(N)
def span(a, b, fade=0.5):
    return np.clip(np.minimum((tt_all - a) / fade, (b - tt_all) / fade), 0, 1)
village_env = span(0, SS_['castle'] + 0.3) + span(SS_['final'], TOTAL)
castle_env = span(SS_['castle'], SS_['prince'], 0.8)
# castle wind howl
wn = bp(noise(N, 5), 180, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * tt_all)) + bp(noise(N, 6), 500, 1400) * 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * tt_all + 1))
sfx += wn * castle_env * 0.05
# outdoor breeze + birds in village scenes
sfx += lp(noise(N, 7), 900) * village_env * 0.012
for j in range(14):
    tb = 0.5 + j * 0.27 if j < 7 else SS_['final'] + 0.4 + (j - 7) * 0.9
    n = int(0.1 * SR); tt = np.arange(n) / SR
    f = 3400 + 1400 * np.sin(np.pi * tt / 0.1) * (1 if j % 2 else -0.6)
    add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.1), tb + 0.13 * (j % 3), 0.035)
# water drips + torch crackle inside
for j in range(14):
    tdp = SS_['door'] + j * 2.3 + 0.7
    if tdp < SS_['prince']:
        n = int(0.2 * SR); tt = np.arange(n) / SR
        add(sfx, reverb(np.sin(2 * np.pi * (1400 - 2000 * tt) * tt) * np.exp(-tt * 30), 1.5, 0.5), tdp, 0.05)
torch_env = span(SS_['door'], SS_['reveal'], 0.3)
cr = np.zeros(N)
pos = rng.rand(N) < (35 / SR)
cr[pos] = rng.uniform(0.3, 1.0, pos.sum())
cr = bp(np.convolve(cr, np.exp(-np.arange(200) / 30), 'same'), 1200, 7000) + lp(noise(N, 8), 1200) * 0.05
sfx += cr * torch_env * 0.06
# footsteps
def step_snd(stone=True):
    n = int(0.16 * SR); tt = np.arange(n) / SR
    s = (lp(noise(n), 600 if stone else 1500) * np.exp(-tt * 35) + np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 40) * 0.5)
    return reverb(s, 0.9, 0.35) if stone else s
for k in range(int((SS_['castle'] - 0.3) / 0.5)):
    add(sfx, step_snd(False), 0.3 + k * 0.5, 0.15)
for k in range(int((END['castle'] - SS_['castle']) / 0.48)):
    add(sfx, step_snd(True), SS_['castle'] + 0.2 + k * 0.48, 0.22)
for k in range(3):
    add(sfx, step_snd(True), SS_['door'] + 0.1 + k * 0.42, 0.24)
for k in range(3):
    add(sfx, step_snd(True), SS_['back'] + 0.1 + k * 0.38, 0.14)
# handle: metal latch turn + door creak
hs = SS_['handle']
n = int(0.08 * SR); tt = np.arange(n) / SR
clank = bp(noise(n), 1800, 6000) * np.exp(-tt * 50) + np.sin(2 * np.pi * 2100 * tt) * np.exp(-tt * 30) * 0.5
add(sfx, reverb(clank, 1.2, 0.4), hs + 0.3, 0.3)
add(sfx, reverb(clank, 1.2, 0.4), END['handle'] - 0.25, 0.4)
cd = END['handle'] - hs - 0.4
n = int(cd * SR); tt = np.arange(n) / SR
rate = 30 + 60 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * tt + 1))
pulses = (np.diff(np.floor(np.cumsum(rate) / SR), prepend=0) > 0).astype(float)
exc = pulses + 0.12 * noise(n)
creak = (bp(exc, 250, 420) * 3 + bp(exc, 650, 1000) * 2) * np.minimum(1, tt / 0.2) * (0.4 + 0.6 * tt / cd)
add(sfx, reverb(creak, 1.5, 0.35), hs + 0.4, 0.22)
# BOOM: explosion + debris + rumble
bs = SS_['boom']
n = int(4 * SR); tt = np.arange(n) / SR
expl = boom_s(4, 90) * 1.2 + bp(noise(n), 60, 4000) * np.exp(-tt * 3.5) * 0.8 + lp(noise(n), 120) * np.exp(-tt * 0.9) * 0.9
add(sfx, reverb(np.tanh(1.5 * expl), 2.0, 0.3), bs + 0.075, 0.13)
for j in range(16):
    n2 = int(0.2 * SR); t2 = np.arange(n2) / SR
    add(sfx, lp(noise(n2), 500) * np.exp(-t2 * 25) + np.sin(2 * np.pi * 70 * t2) * np.exp(-t2 * 30) * 0.6, bs + 0.4 + rng.uniform(0, 2.2), 0.07)
# dragon breathing (deep, slow) + growls
def breath(d=2.6):
    n = int(d * SR); tt = np.arange(n) / SR
    e = np.sin(np.pi * np.clip(tt / (d * 0.45), 0, 1)) ** 2 * 0.8 + np.sin(np.pi * np.clip((tt - d * 0.5) / (d * 0.48), 0, 1)) ** 2
    return bp(noise(n), 90, 700) * e + lp(noise(n), 160) * e * 0.8
t = SS_['reveal'] + 0.6
while t < SS_['transform']:
    add(sfx, breath(), t, 0.07)
    t += 2.9
add(sfx, growl(2.2, 38, 1.0, seed=31), SS_['reveal'] + 1.6, 0.08)
add(sfx, growl(2.0, 42, 1.0, seed=32), SS_['back'] + 0.2, 0.08)
# chain clinks, key unlock, chain falling
def clink(f=2600):
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 18) + bp(noise(n), 3000, 9000) * np.exp(-tt * 80) * 0.5
for j in range(3):
    add(sfx, clink(2400 + j * 300), SS_['chain'] + 0.4 + j * 1.2, 0.08)
ks = SS_['key']
add(sfx, reverb(shimmer(0.8, 2093), 2.0, 0.5), ks + 0.2, 0.12)
add(sfx, reverb(clank, 1.0, 0.3), ks + 1.4, 0.35)
for j in range(12):
    add(sfx, clink(1800 + rng.uniform(-400, 900)), ks + 1.5 + j * 0.08 + rng.uniform(0, 0.05), 0.08 * (1 - j / 14))
# transformation: rising whoosh + shimmer cascade + bloom
tsd = END['transform'] - SS_['transform']
n = int(tsd * SR); tt = np.arange(n) / SR
whoosh_up = bp(noise(n), 300, 6000) * (tt / tsd) ** 2.2 + np.sin(2 * np.pi * np.cumsum(200 * 2 ** (tt / tsd * 2.5)) / SR) * (tt / tsd) ** 2 * 0.3
add(sfx, whoosh_up, SS_['transform'], 0.08)
add(sfx, reverb(shimmer(1.6, 1760), 2.5, 0.5), SS_['transform'] + 0.3, 0.09)
n = int(3 * SR); tt = np.arange(n) / SR
bloom = (hp(noise(n), 3000) * np.exp(-tt * 1.6) * 0.5 + boom_s(3, 50) * 0.6)
add(sfx, reverb(bloom, 2.5, 0.5), END['transform'] - 0.1, 0.14)
add(sfx, reverb(shimmer(1.0, 2637), 2.0, 0.5), SS_['prince'] + 0.2, 0.15)
# final: celebration bells
for j in range(8):
    add(sfx, reverb(mbox(midi([84, 88, 91, 96][j % 4]), 1.0), 1.5, 0.4), SS_['final'] + 0.6 + j * 0.35, 0.1)

# ================================================ VOICES
vo = np.zeros(N)
for l in LINES:
    x, sr = sf.read(f"{D}/vo_{l['key']}.wav")
    x = resample_poly(x, 147, 80)
    g = {'N': 1.0, 'O': 0.62, 'D': 1.0}[l['speaker']]
    if l['speaker'] == 'D':
        x = reverb(np.concatenate([x, np.zeros(SR)]), 1.6, 0.25, 5) + 0.25 * np.concatenate([lp(x, 180), np.zeros(SR)])
    add(vo, x, l['start'], g)

e = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
e = np.convolve((e > 0.01).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
music *= (1 - 0.72 * e)
sfx *= (1 - 0.68 * e)
M = music * 0.42
X = sfx * 1.0
L_ = int(TOTAL * SR)
mix = (vo + M + X)[:L_]
fade = int(0.45 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
peak = np.max(np.abs(vo)) / 0.5
mix = mix / peak
mix = np.where(np.abs(mix) > 0.7, np.sign(mix) * (0.7 + 0.25 * np.tanh((np.abs(mix) - 0.7) / 0.25)), mix)
sf.write(D + '/mix.wav', np.stack([mix, mix], 1), SR)
sf.write(D + '/voice_track.wav', (vo / peak)[:L_], SR)
sf.write(D + '/music_stem.wav', (M / peak)[:L_], SR)
sf.write(D + '/sfx_stem.wav', (X / peak)[:L_], SR)
print('ok', TOTAL)
