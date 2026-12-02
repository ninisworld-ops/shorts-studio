"""Original synthesized score + sound design + 3-voice narration mix for the Lily monster short."""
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
SS_ = {k: (0.0 if i == 0 else starts[k] - 0.2) for i, k in enumerate(order)}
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


# ======================================================== MUSIC
music = np.zeros(N)
mb = np.zeros(N)
t_closet, t_scream, t_unexp, t_roar = SS_['closet'], SS_['scream'], SS_['unexpected'], SS_['roar']
t_vanish, t_saved, t_friend, t_morning, t_gone, t_tonight = SS_['vanish'], SS_['saved'], SS_['friend'], SS_['morning'], SS_['gone'], SS_['tonight']

# 1) creepy-cute intro: D2 drone + detuned music box (D minor) until the closet
add(music, pad(midi(38), t_closet - 0.5, 0.15, 0.2, a=2.0, r=1.5), 0.0, 0.5)
add(music, pad(midi(45), t_closet - 0.5, 0.2, 0.25, a=3.0, r=1.5), 0.0, 0.22)
motif = [74, 77, 81, 77, 73, 76, 81, 76, 74, 77, 82, 77, 81, 77, 76, 73]
step = 60 / 66 / 2
k = 0
t = 0.4
while t < t_closet - 0.6:
    sc = 'discover' if SS_['discover'] <= t < SS_['whisper'] else 'x'
    vel = 0.75 if k % 2 == 0 else 0.5
    add(mb, mbox(midi(motif[k % 16] - (0 if sc == 'x' else -0)), vel, wobble=1.0), t, 0.32)
    k += 1; t += step
# soft sad chords under discovery / crying / whisper
for (t0, ch, d) in [(SS_['discover'], [62, 65, 69], 3.2), (SS_['discover'] + 3.2, [58, 62, 65], 3.0), (SS_['crying'] + 0.6, [55, 58, 62], 3.0), (SS_['whisper'] + 1.0, [57, 61, 64], 3.5)]:
    for m in ch:
        add(music, pad(midi(m - 12), d, 0.35), t0, 0.12)

# 2) closet tension: heartbeat + rising dissonant cluster
hb_end = t_unexp + 2.0
t = t_closet + 0.2
bpm = 62
while t < hb_end:
    for off, g in ((0, 1.0), (0.22, 0.7)):
        n = int(0.25 * SR); tt = np.arange(n) / SR
        thump = np.sin(2 * np.pi * (55 - 20 * tt) * tt) * np.exp(-tt * 18)
        add(music, thump, t + off, 0.55 * g)
    bpm = min(110, bpm + 4.5)
    t += 60 / bpm
dur = t_scream - t_closet + 0.3
for m in (50, 51, 56, 57):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = pad(midi(m), dur, 0.5, 0.3, vib=1.0, a=dur * 0.9, r=0.2)[:n] * (tt / dur) ** 1.5
    add(music, s, t_closet, 0.35)

# 3) scream stinger
n = int(2.5 * SR); tt = np.arange(n) / SR
boom = np.sin(2 * np.pi * (60 * np.exp(-tt * 1.2)) * tt) * np.exp(-tt * 2.2)
sting = sum(pad(midi(m), 0.4, 0.8, 0.3, a=0.01, r=2.0)[:n] for m in (62, 63, 68, 69, 74))
add(music, boom, t_scream - 0.05, 0.5)
add(music, sting, t_scream - 0.05, 0.3)

# 4) "unexpected": quiet low riser
dur = t_roar - t_unexp + 1.6
n = int(dur * SR); tt = np.arange(n) / SR
f = 50 * 2 ** (tt / dur * 1.0)
riser = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / dur) ** 2 + bp(noise(n), 300, 3000) * (tt / dur) ** 3 * 0.3
add(music, riser, t_unexp + 0.5, 0.35)

# 5) roar: epic hit + drums + brass-ish chords
hit_t = LS_['roar']['start'] + LS_['roar']['dur'] * 0.64
add(music, boom, hit_t, 0.6)
for i, ch in enumerate(([50, 57, 62, 65], [46, 53, 58, 62])):
    for m in ch:
        add(music, pad(midi(m), 1.6, 0.85, 0.15, a=0.05, r=1.2), hit_t + i * 1.6, 0.25)
for b in range(10):
    n = int(0.4 * SR); tt = np.arange(n) / SR
    tom = np.sin(2 * np.pi * (110 - 50 * tt) * tt) * np.exp(-tt * 9) + 0.3 * bp(noise(n), 100, 800) * np.exp(-tt * 25)
    add(music, tom, hit_t + b * 0.4, 0.45 if b % 2 == 0 else 0.3)

# 6) vanish -> resolve, saved -> friendship theme (warm, F major)
for m in (65, 69, 72):
    add(music, pad(midi(m - 12), 2.2, 0.4, a=0.8), t_vanish + 0.8, 0.13)
prog = [(t_saved, [57, 60, 64]), (t_saved + 1.9, [58, 62, 65]), (t_friend, [65, 69, 72]), (t_friend + 1.7, [58, 62, 65]), (t_friend + 3.2, [60, 64, 67])]
for i, (t0, ch) in enumerate(prog):
    d = (prog[i + 1][0] - t0) if i + 1 < len(prog) else (t_morning - t0)
    for m in ch:
        add(music, pad(midi(m - 12), d, 0.55, vib=1.0, a=0.7), t0, 0.17)
        add(music, pad(midi(m), d, 0.75, vib=1.0, a=0.9), t0, 0.08)
    add(music, pad(midi(ch[0] - 24), d, 0.2, a=0.3), t0, 0.25)
mel = [(0, 81), (0.6, 79), (1.2, 77), (1.9, 74), (2.5, 77), (3.1, 81), (3.6, 84), (4.4, 82), (5.0, 81), (5.6, 79), (6.2, 77), (6.8, 79), (7.4, 81)]
for dt, m in mel:
    if t_saved + dt < t_morning - 0.3:
        add(mb, mbox(midi(m), 0.8), t_saved + dt, 0.3)

# 7) morning: playful plucks in F major
pat = [65, 69, 72, 77, 72, 69, 70, 74, 77, 74, 70, 74, 72, 76, 79, 76]
k = 0; t = t_morning + 0.1
while t < t_gone:
    add(mb, pluck(midi(pat[k % 16]), 0.9 if k % 2 == 0 else 0.6), t, 0.4)
    k += 1; t += 60 / 100 / 2
for m in (53, 57, 60):
    add(music, pad(midi(m), t_gone - t_morning, 0.45, a=0.5, r=0.5), t_morning, 0.08)
# 8) gone: sad chord; 9) tonight: creepy music-box reprise
for m in (50, 53, 57):
    add(music, pad(midi(m), 1.8, 0.3, a=0.2), t_gone, 0.12)
k = 0; t = t_tonight + 0.2
while t < TOTAL - 0.6:
    if LS_['tonight_m']['start'] - 0.2 < t < LS_['tonight_m']['start'] + LS_['tonight_m']['dur']:
        k += 1; t += step * 1.15; continue
    add(mb, mbox(midi(motif[k % 16]), 0.6, wobble=1.5), t, 0.26)
    k += 1; t += step * 1.15
add(mb, mbox(midi(86), 1.0), TOTAL - 1.0, 0.3)
add(music, pad(midi(38), TOTAL - t_tonight, 0.15, 0.25, a=1.0, r=1.0), t_tonight, 0.35)

music = reverb(music, 2.8, 0.38, 2) + reverb(mb, 2.6, 0.5, 3)

# ======================================================== SFX
sfx = np.zeros(N)
night_end = t_morning
night = np.clip(np.minimum(tt_all / 0.5, (night_end - tt_all) / 0.4), 0, 1)
tonight = np.clip((tt_all - t_tonight) / 0.5, 0, 1)
# crickets: trilled chirps
cr = np.zeros(N)
for cf, rate, ph in ((4300, 2.1, 0), (4700, 1.7, 0.6), (3900, 2.6, 1.3)):
    gate = (np.sin(2 * np.pi * rate * tt_all + ph) > 0.55).astype(float)
    trill = 0.5 + 0.5 * np.sin(2 * np.pi * 32 * tt_all)
    cr += np.sin(2 * np.pi * cf * tt_all) * gate * trill
cr = lp(cr, 6000)
sfx += cr * (night + tonight * 0.6) * 0.012
# room tone
sfx += lp(noise(N, 3), 400) * (night + tonight) * 0.01
# clock tick each second during night
for s in np.arange(0.3, night_end, 1.0):
    n = int(0.03 * SR); tt = np.arange(n) / SR
    add(sfx, hp(noise(n), 2500) * np.exp(-tt * 200), s, 0.08)
# scratching under the bed (synced with visual scratch marks)
s0, s1 = SS_['noises'], SS_['courage']
t = s0
while t < s1:
    for j in range(5):
        n = int(0.07 * SR); tt = np.arange(n) / SR
        add(sfx, bp(noise(n), 1500, 6000) * np.sin(np.pi * tt / 0.07) * (0.6 + 0.4 * rng.rand()), t + 0.02 + j * 0.1, 0.12)
    t += 1.7
# flashlight click
n = int(0.04 * SR); tt = np.arange(n) / SR
click = hp(noise(n), 3000) * np.exp(-tt * 250)
add(sfx, click, SS_['courage'] + 1.0, 0.5)
add(sfx, click, SS_['courage'] + 1.06, 0.3)
# little monster chirp on discovery + sobs while crying
def squeak(f0, f1, d, vib=8):
    n = int(d * SR); tt = np.arange(n) / SR
    f = np.linspace(f0, f1, n) * (1 + 0.03 * np.sin(2 * np.pi * vib * tt))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return s * np.sin(np.pi * tt / d) ** 0.7
add(sfx, squeak(700, 1100, 0.25), SS_['discover'] + 2.0, 0.08)
for j in range(4):
    add(sfx, squeak(900, 600, 0.3, 14), SS_['crying'] + 0.2 + j * 0.45, 0.07)
# closet creak: stick-slip pulse train through wooden resonances
cd = 3.3
n = int(cd * SR); tt = np.arange(n) / SR
rate = 35 + 70 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * tt + 1)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * tt))
phase = np.cumsum(rate) / SR
pulses = (np.diff(np.floor(phase), prepend=0) > 0).astype(float)
exc = pulses + 0.15 * noise(n) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * tt))
creak = bp(exc, 300, 500) * 3 + bp(exc, 700, 1100) * 2 + bp(exc, 1500, 2200) * 0.8
creak *= np.minimum(1, tt / 0.15) * np.minimum(1, (cd - tt) / 0.3) * (0.4 + 0.6 * tt / cd)
add(sfx, reverb(creak, 1.2, 0.3), t_closet + 0.3, 0.17)
# low shadow growl when red eyes appear
def growl(d, f0=48, rough=1.0, seed=4):
    n = int(d * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 0.15 * np.sin(2 * np.pi * 0.8 * tt)) * (1 + 0.04 * noise(n, seed).cumsum() / np.sqrt(np.arange(1, n + 1)))
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt) * rough
    s = lp(saw * am, 700) + bp(noise(n, seed + 1), 150, 900) * 0.6 * am
    s = np.tanh(2.5 * s)
    return s * np.minimum(1, tt / 0.25) * np.minimum(1, (d - tt) / 0.5)
add(sfx, growl(2.0, 42), t_closet + 2.0, 0.14)
add(sfx, growl(2.0, 40, seed=7), t_scream + 0.2, 0.12)
# small monster growl on "unexpected"
add(sfx, growl(1.4, 120, 0.7, seed=11), t_unexp + 0.8, 0.22)
# jump whoosh + growing swell + ROAR
def whoosh(d, lo=300, hi=3000, rev=False):
    n = int(d * SR); tt = np.arange(n) / SR
    e = (tt / d) ** 2 if rev else np.sin(np.pi * tt / d) ** 2
    return bp(noise(n), lo, hi) * e
add(sfx, whoosh(0.7, 500, 4000), t_roar, 0.35)
add(sfx, whoosh(1.0, 100, 1500, rev=True), t_roar + 0.65, 0.5)
roar = growl(2.6, 70, 1.0, seed=21) * 1.0 + growl(2.6, 105, 0.8, seed=22) * 0.6
n = len(roar); tt = np.arange(n) / SR
roar += bp(noise(n, 23), 600, 2400) * np.tanh(3 * np.sin(np.pi * tt / 2.6)) * 0.5
roar = reverb(np.tanh(1.6 * roar), 1.8, 0.35)
add(sfx, roar, hit_t, 0.2)
# shadow vanish: reverse whoosh + shimmer
add(sfx, whoosh(1.4, 200, 6000, rev=True)[::-1], t_vanish, 0.35)
def shimmer(d=1.4, f0=1760):
    out = np.zeros(int((d + 2.2) * SR))
    for k_, s_ in enumerate([0, 4, 7, 12, 16, 19, 24]):
        add(out, mbox(f0 * 2 ** (s_ / 12) / 2, 0.5), k_ * d / 7)
    return out
add(sfx, reverb(shimmer(1.2), 2.0, 0.5), t_vanish + 0.4, 0.15)
add(sfx, reverb(shimmer(0.8, 1320), 2.0, 0.5), t_friend + 1.1, 0.2)
# morning birds
for j in range(9):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    f = 3200 + 1500 * np.sin(np.pi * tt / 0.12) * (1 if j % 2 else -0.5)
    add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.12), t_morning + 0.3 + j * 0.55 + 0.1 * (j % 3), 0.05)
add(sfx, reverb(shimmer(0.7, 2093), 2.0, 0.5), t_morning + 2.0, 0.16)
# tonight: eyes-open ting
add(sfx, reverb(mbox(midi(93), 1.0), 2.5, 0.5), t_tonight + 1.0, 0.25)

# ======================================================== VOICES
vo = np.zeros(N)
for l in LINES:
    x, sr = sf.read(f"{D}/vo_{l['key']}.wav")
    x = resample_poly(x, 147, 80)
    g = 1.0
    if l['speaker'] == 'W':
        x = reverb(np.concatenate([x, np.zeros(SR)]), 1.2, 0.18, 5)
        g = 1.3
    if l['speaker'] == 'L':
        g = 1.35
    add(vo, x, l['start'], g)
vo = vo / np.max(np.abs(vo)) * 0.89

e = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
e = np.convolve((e > 0.01).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
music *= (1 - 0.5 * e)
sfx *= (1 - 0.45 * e)
M = music * 0.42
X = sfx * 1.0
L_ = int(TOTAL * SR)
mix = (vo + M + X)[:L_]
fade = int(0.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
peak = np.max(np.abs(vo)) / 0.5
mix = mix / peak
mix = np.where(np.abs(mix) > 0.7, np.sign(mix) * (0.7 + 0.25 * np.tanh((np.abs(mix) - 0.7) / 0.25)), mix)
sf.write(D + '/mix.wav', np.stack([mix, mix], 1), SR)
sf.write(D + '/voice_track.wav', (vo / peak)[:L_], SR)
sf.write(D + '/music_stem.wav', (M / peak * 0.9)[:L_], SR)
sf.write(D + '/sfx_stem.wav', (X / peak * 0.9)[:L_], SR)
print('ok', TOTAL)
