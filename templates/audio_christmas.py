"""Original synthesized score + SFX + narration mix (no samples, no copyrighted material)."""
import json, math
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, fftconvolve, butter, sosfilt

SR = 44100
WORK = __import__('os').environ.get('JOB', '.')
TOTAL = 57.95
N = int(TOTAL * SR) + SR
rng = np.random.RandomState(5)
t_all = np.arange(N) / SR


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_adsr(n, a, d, s, r, total):
    e = np.ones(n) * s
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    e[:A] = np.linspace(0, 1, A) if A else 1
    e[A:A + D] = np.linspace(1, s, len(e[A:A + D]))
    rel_start = max(0, int(total * SR) - R)
    if rel_start < n:
        e[rel_start:] *= np.linspace(1, 0, n - rel_start)
    return e


def add(buf, sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i] * gain


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc / (SR / 2), 'low', output='sos'), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc / (SR / 2), 'high', output='sos'), x)


# ---------------------------------------------------------------- instruments
def pad_note(f, dur, bright=0.5, vib=0.0):
    n = int((dur + 1.5) * SR)
    t = np.arange(n) / SR
    sig = np.zeros(n)
    for det in (-0.12, 0.0, 0.13):
        ff = f * 2 ** (det / 12) * (1 + vib * 0.004 * np.sin(2 * np.pi * 5.0 * t))
        ph = 2 * np.pi * np.cumsum(ff) / SR
        for h in range(1, 7):
            sig += np.sin(h * ph + det * h) / h ** (1.6 - bright * 0.6)
    sig = lp(sig, 900 + 2200 * bright)
    return sig * env_adsr(n, 0.9, 0.5, 0.8, 1.6, dur + 1.5) / 6


def musicbox(f, vel=1.0):
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    sig = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 6)
           + 0.18 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9) + 0.08 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 14))
    e = np.exp(-t * 2.6) * np.minimum(1, t / 0.003)
    return sig * e * vel * 0.5


def bass(f, dur):
    n = int((dur + 0.6) * SR)
    t = np.arange(n) / SR
    sig = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    return sig * env_adsr(n, 0.05, 0.3, 0.7, 0.6, dur + 0.6) * 0.5


def bell(f0=660.0, dur=4.5, bright=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    parts = [(0.56, 1, 1.0), (0.56, 0.67, 0.9), (0.92, 1, 0.65), (0.92, 1.8, 0.55), (1.19, 2.67, 0.55), (1.7, 1.67, 0.45),
             (2.0, 1.46, 0.35), (2.74, 1.33, 0.33), (3.0, 1.33, 0.25), (3.76, 1, 0.2), (4.07, 1.33, 0.25)]
    sig = np.zeros(n)
    for i, (r, a, d) in enumerate(parts):
        det = 1.0 if i != 1 else 1.0 + 1.0 / f0
        sig += a * np.sin(2 * np.pi * (f0 * r * det + (1.7 if i == 1 else 0)) * t) * np.exp(-t / (dur * d * 0.55))
    strike = hp(rng.randn(n), 3000) * np.exp(-t * 60) * 0.4 * bright
    return (sig / 6 + strike) * np.minimum(1, t / 0.002)


def shimmer(dur=1.6, f0=1760.0, up=True):
    out = np.zeros(int((dur + 2.0) * SR))
    notes = [0, 4, 7, 12, 16, 19, 24, 28]
    for k, s in enumerate(notes if up else notes[::-1]):
        add(out, musicbox(f0 * 2 ** (s / 12) / 2, 0.5) * 0.7, k * dur / len(notes))
    return out


def crunch():
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    return bp(rng.randn(n), 900, 5000) * np.exp(-t * 45) * 0.25


def reverb(x, secs=2.6, wet=0.35, seed=1):
    r = np.random.RandomState(seed)
    n = int(secs * SR)
    t = np.arange(n) / SR
    ir = r.randn(n) * np.exp(-t * 6.9 / secs)
    ir = lp(ir, 6000)
    ir /= np.sqrt(np.sum(ir ** 2))
    y = fftconvolve(x, ir)[:len(x)]
    return x * (1 - wet) + y * wet * 1.4


# ---------------------------------------------------------------- timeline
L = json.load(open(WORK + '/timeline.json'))
st = {l['key']: l['start'] for l in L}
du = {l['key']: l['dur'] for l in L}
scene_start = {l['key']: (0.0 if i == 0 else l['start'] - 0.2) for i, l in enumerate(L)}

# chords (midi roots in F major): (time, [notes], bassnote, style)
F, Dm, Bb, C, Am, Gm = [65, 69, 72], [62, 65, 69], [58, 62, 65], [60, 64, 67], [57, 60, 64], [55, 58, 62]
BAR = 60 / 72 * 4  # 3.333 s
prog = []
t = 0.0
for ch in [F, Dm, Bb, C]:                  # 0 - 13.3 intro / find / lost
    prog.append((t, BAR, ch, 'gentle')); t += BAR
prog.append((t, 15.3 - t, F, 'gentle')); t = 15.3
for ch in [Dm, Bb, F, C]:                  # journey 15.3 - 21.6
    d = (21.6 - 15.3) / 4
    prog.append((t, d, ch, 'journey')); t += d
prog.append((21.6, 4.7, Dm, 'storm'))       # storm / give up
prog.append((26.3, 3.6, Bb, 'magic'))       # bell
prog.append((29.9, 3.3, C, 'magic'))        # ring
prog.append((33.2, 2.2, Dm, 'hope'))        # hear
prog.append((35.4, 2.2, C, 'hope'))
t = 37.6
for ch in [F, Am, Bb, C, Dm, Bb]:           # reunion & touch (emotional)
    d = (49.3 - 37.6) / 6
    prog.append((t, d, ch, 'emotion')); t += d
for ch, d in [(F, 2.2), (Bb, 2.2), (Gm, 1.6), (C, 1.8), (F, 4.3)]:   # moral and resolution
    prog.append((t, d, ch, 'end')); t += d

music = np.zeros(N)
strings = np.zeros(N)
mbox = np.zeros(N)
lvl = {'gentle': 0.8, 'journey': 0.85, 'storm': 0.55, 'magic': 0.9, 'hope': 0.95, 'emotion': 1.25, 'end': 1.0}
melody_map = {  # motif (scale degrees offsets from chord root, in 8th notes) per style
    'gentle': [12, 7, 4, 7, 12, 16, 14, 12],
    'journey': [0, 4, 7, 4, 0, 4, 7, 12],
    'magic': [12, 16, 19, 24, 19, 16, 24, 28],
    'hope': [7, 12, 16, 12, 7, 12, 16, 19],
    'emotion': [12, None, 16, 14, 12, None, 7, None],
    'end': [12, 7, 4, None, 7, 12, None, None],
}
for (t0, d, ch, style) in prog:
    g = lvl[style]
    bright = {'storm': 0.15, 'emotion': 0.75, 'magic': 0.6}.get(style, 0.4)
    for m in ch:
        add(music, pad_note(midi(m - 12), d, bright, vib=1.0 if style == 'emotion' else 0.0), t0, 0.22 * g)
    add(music, bass(midi(ch[0] - 24), d), t0, 0.35 * g * (0.6 if style == 'storm' else 1))
    if style == 'emotion' or style == 'end':
        for m in ch:
            add(strings, pad_note(midi(m), d, 0.8, vib=1.0), t0, 0.075 * g)
    if style == 'storm':
        # low tremolo tension
        n = int(d * SR)
        tt = np.arange(n) / SR
        trem = np.sin(2 * np.pi * midi(50) * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tt)) * np.minimum(1, tt / 1.0) * np.minimum(1, (d - tt) / 0.8)
        add(music, lp(trem, 600), t0, 0.12)
        continue
    pattern = melody_map[style]
    step = 60 / 72 / 2
    k = 0
    while k * step < d - 0.05:
        off = pattern[k % len(pattern)]
        if off is not None:
            vel = 0.8 if k % 2 == 0 else 0.55
            add(mbox, musicbox(midi(ch[0] + off), vel), t0 + k * step, 0.33 * g)
        k += 1
# final chord ring-out
for m in [F[0] + 12, F[1] + 12, F[2] + 12, 77]:
    add(mbox, musicbox(midi(m), 0.9), 55.6, 0.3)

music = reverb(music + strings, 3.0, 0.4, 2) + reverb(mbox, 2.4, 0.45, 3)

# ---------------------------------------------------------------- SFX
sfx = np.zeros(N)
# wind bed: filtered noise with slow modulation; storm much stronger
noise = rng.randn(N)
wind_lo = bp(noise, 150, 900)
wind_hi = bp(rng.randn(N), 600, 2500)
mod = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t_all) * np.sin(2 * np.pi * 0.07 * t_all + 1)
def ramp(a, b, fade=0.8):
    return np.clip((t_all - a) / fade, 0, 1) * np.clip((b - t_all) / fade, 0, 1)
storm_env = ramp(21.5, 29.6, 0.5) * (1 - 0.45 * ramp(24.0, 26.4, 0.4)) + 0.45 * ramp(29.4, 31.5, 0.6)
gust = 0.7 + 0.3 * np.sin(2 * np.pi * 0.6 * t_all) * np.sin(2 * np.pi * 0.23 * t_all)
calm = 0.10 + 0.05 * ramp(15.2, 17.4, 0.4)       # darker forest slightly windier
sfx += wind_lo * mod * (calm + 0.6 * storm_env * gust) * 0.35
sfx += wind_hi * mod * (0.035 + 0.22 * storm_env * gust) * 0.35
# gentle snowfall air
sfx += hp(rng.randn(N), 5000) * 0.006
# storm onset whoosh
n = int(2.5 * SR); tt = np.arange(n) / SR
whoosh = bp(rng.randn(n), 200, 3000) * np.sin(np.pi * np.minimum(tt / 2.5, 1)) ** 2
add(sfx, whoosh, 21.4, 0.45)
# footsteps in snow (synced to Snowy's hops: |sin(t*w)| peaks every pi/w)
def steps(t0, t1, w):
    p = math.pi / w
    k = 0
    while t0 + k * p < t1:
        add(sfx, crunch(), t0 + k * p + p / 2 - 0.03, 0.55)
        k += 1
steps(0.0, 2.2, 5.5)
steps(scene_start['find'], scene_start['find'] + 1.6, 5.5)
for key, w in [('forest', 6), ('river', 4.2), ('lights', 6)]:
    steps(scene_start[key], scene_start[key] + 2.2, w)
steps(scene_start['home'], scene_start['home'] + 3.6, 5.5)
# magical shimmer on title and on "golden bell"
add(sfx, shimmer(1.4, 1760), 0.1, 0.25)
gb = st['bell'] + du['bell'] * 0.45
add(sfx, reverb(shimmer(1.2, 1760), 2.0, 0.5), gb - 0.3, 0.35)
add(sfx, bell(990, 3.0, 0.3), gb + 0.4, 0.18)
# bell ringing: strikes on swing extremes (ring scene: RING_T0=0.45, period=0.62)
r0 = scene_start['ring'] + 0.45
strikes = [r0 + 0.155 + n_ * 0.31 for n_ in range(10)]
vo_ring_end = st['ring'] + du['ring']
for k, ts in enumerate(strikes):
    under = ts < vo_ring_end
    add(sfx, bell(660 if k % 2 == 0 else 622, 4.0), ts, 0.09 if under else 0.3)
add(sfx, bell(660, 4.5), vo_ring_end + 0.05, 0.42)       # big final ring in the pause
# far echo of the bell as mother hears it
add(sfx, lp(bell(660, 4.0), 2500), st['hear'] + 0.4, 0.12)
# mother running hoofbeats on snow
h0 = scene_start['hear'] + 1.0
k = 0
while h0 + k * 0.21 < scene_start['reunite']:
    gain = 0.15 + 0.4 * (k * 0.21) / (scene_start['reunite'] - h0)
    add(sfx, lp(crunch(), 1800) * 1.6, h0 + k * 0.21, gain); k += 1
# hearts & touch sparkles
add(sfx, reverb(shimmer(2.0, 1320), 2.5, 0.5), scene_start['reunite'] + 0.6, 0.22)
add(sfx, reverb(shimmer(1.5, 1760), 2.5, 0.5), scene_start['touch'] + 1.2, 0.25)
add(sfx, reverb(shimmer(2.2, 1320, up=False), 2.5, 0.5), 56.2, 0.2)
sfx = reverb(sfx, 1.6, 0.2, 4)

# ---------------------------------------------------------------- narration
vo = np.zeros(N)
for l in L:
    x, sr = sf.read(f"{WORK}/vo_{l['key']}.wav")
    x = resample_poly(x, 147, 80)
    add(vo, x, l['start'])
vo = vo / np.max(np.abs(vo)) * 0.89
sf.write(f'{WORK}/voice_track.wav', vo[:int(TOTAL * SR)], SR)

# duck music + sfx under voice
envv = np.abs(vo)
win = int(0.25 * SR)
envv = np.convolve(envv, np.ones(win) / win, mode='same')
envv = np.convolve((envv > 0.01).astype(float), np.ones(win) / win, mode='same')
duck = 1 - 0.5 * envv          # about -6 dB under speech

music *= 0.9 * duck
sfx *= (1 - 0.55 * envv)
mix = vo * 1.0 + music * 0.45 + sfx * 0.9
# fade tail
mix[int((TOTAL - 0.6) * SR):] *= np.linspace(1, 0, len(mix[int((TOTAL - 0.6) * SR):]))
mix = mix[:int(TOTAL * SR)]
mix /= np.max(np.abs(mix)) / 0.9
stereo = np.stack([mix, mix], 1)
# a touch of width for music/sfx
sw = (lp(music + sfx, 8000)[:len(mix)]) * 0.04
stereo[:, 0] += sw; stereo[:, 1] -= sw
sf.write(f'{WORK}/mix.wav', stereo, SR)
sf.write(f'{WORK}/music_only.wav', (music * 0.45)[:len(mix)], SR)
sf.write(f'{WORK}/sfx_only.wav', (sfx * 0.9)[:len(mix)], SR)
print('ok', len(mix) / SR)
