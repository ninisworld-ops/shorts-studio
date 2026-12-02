"""Scenes, lighting and compositor for 'The Boy Who Opened a Forbidden Door'."""
import json, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys; sys.path.insert(0, '/home/claude/shorts-studio/studio'); from kit_castle import *

FPS = 30
W, H = 1080, 1920
D = __import__('os').environ.get('JOB', '.')
FONT_CAP = '/home/claude/shorts-studio/assets/fonts/fredoka-latin-600-normal.ttf'
FONT_TITLE = '/home/claude/shorts-studio/assets/fonts/baloo-2-latin-700-normal.ttf'
TL = json.load(open(D + '/timeline.json'))
TOTAL, LINES = TL['total'], TL['lines']
LK = {l['key']: l for l in LINES}


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def blinking(t, seed=0):
    return (t + seed * 1.3) % 3.1 < 0.11


@functools.lru_cache(None)
def BG(key):
    return {'village': village, 'castle': lambda: castle_ext(False), 'castle_day': lambda: castle_ext(True),
            'corridor': corridor, 'chamber': chamber}[key]()


def put(canvas, sp, x, y):
    img, ax, ay = sp
    px, py = int(round(x - ax)), int(round(y - ay))
    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(canvas.width, px + img.width), min(canvas.height, py + img.height)
    if x1 > x0 and y1 > y0:
        canvas.alpha_composite(img.crop((x0 - px, y0 - py, x1 - px, y1 - py)), (x0, y0))


@functools.lru_cache(maxsize=64)
def dragon_c(s, tq, expr, head, jaw, chain, fall, lock_open):
    return dragon(s, tq, -1, expr, head=head, jaw=jaw, chain=chain, chain_fall=fall, lock_open=lock_open)


def put_dragon(c, x, y, s, t, expr='fierce', head=(0, 0), jaw=0.0, chain=1.0, fall=0.0, lock_open=False):
    q = lambda v, st: round(v / st) * st
    (sp, info) = dragon_c(s, q(t % 4.0, 0.25), expr, (q(head[0], 0.02), q(head[1], 0.02)), q(jaw, 0.1), chain, q(fall, 0.05), lock_open)
    img, ax, ay = sp
    br = 1 + 0.008 * math.sin(t * 1.7)
    put(c, (img, ax, ay), x, y + (1 - br) * 300)
    return {k: (x + v[0], y + v[1]) for k, v in info.items()}


def ov(c, fn):
    o = Image.new('RGBA', c.size, (0, 0, 0, 0))
    fn(Pen(o, 1))
    c.alpha_composite(o)


# ------------------------------------------------------------- lighting (as in the Lily short)
LS = 4
lw, lh = BW // LS, BH // LS
GY, GX = (np.mgrid[0:lh, 0:lw].astype(np.float32) + 0.5) * LS
C_TORCH = np.array([1.0, 0.62, 0.3], np.float32)
C_GOLD = np.array([1.0, 0.82, 0.4], np.float32)
C_BLUE = np.array([0.35, 0.8, 1.0], np.float32)
C_MOON = np.array([0.6, 0.68, 1.0], np.float32)
C_RED = np.array([1.0, 0.2, 0.2], np.float32)
C_WHITE = np.array([1.0, 0.97, 0.88], np.float32)


def field(lights, base):
    L = np.zeros((lh, lw, 3), np.float32) + np.array(base, np.float32)
    for l in lights:
        if l[0] == 'pt':
            _, x, y, r, I, col = l
            L += np.exp(-((GX - x) ** 2 + (GY - y) ** 2) / (r * r))[..., None] * (I * col)
        elif l[0] == 'cone':
            _, x, y, ang, spread, length, I, col = l
            dx, dy = GX - x, GY - y
            d = np.sqrt(dx * dx + dy * dy) + 1e-3
            da = np.abs((np.arctan2(dy, dx) - ang + np.pi) % (2 * np.pi) - np.pi)
            m = np.clip((spread - da) / (spread * 0.45), 0, 1) * np.clip(1 - d / length, 0, 1) ** 0.8
            L += m[..., None] * (I * col)
    return L


def upscale(L):
    return np.stack([np.asarray(Image.fromarray(L[..., k]).resize((BW, BH), Image.BILINEAR)) for k in range(3)], -1)


def apply_light(c, amb, lights, glows):
    arr = np.asarray(c.convert('RGB')).astype(np.float32)
    arr *= upscale(field(lights, amb))
    if glows:
        E = upscale(field([('pt',) + g for g in glows], (0, 0, 0)))
        arr = 255 - (255 - np.clip(arr, 0, 255)) * np.clip(1 - E, 0, 1)
    return np.clip(arr, 0, 255)


def torches(c, t, xs=(130, 1080), y=880):
    lights, glows = [], []
    for i, x in enumerate(xs):
        fl = 0.85 + 0.15 * math.sin(t * 13 + i * 2) + 0.08 * math.sin(t * 31 + i)
        def flame(p, x=x, fl=fl):
            h = 70 * fl
            p.poly([(x - 24, y), (x - 10, y - h * 0.6), (x, y - h), (x + 12, y - h * 0.55), (x + 24, y)], fill=(255, 150, 40, 255))
            p.poly([(x - 12, y), (x, y - h * 0.6), (x + 12, y)], fill=(255, 235, 140, 255))
        ov(c, flame)
        lights.append(('pt', x, y - 30, 380, 1.1 * fl, C_TORCH))
        glows.append((x, y - 30, 70, 0.6 * fl, C_TORCH))
    return lights, glows


def sparkles(c, t, cx, cy, r, n=8, col=(255, 236, 160), size=18, seed=0):
    def f(p):
        for i in range(n):
            ph = (t * 0.6 + i / n + seed * 0.13) % 1
            a = 2 * math.pi * i / n + t * 0.8
            x, y = cx + math.cos(a) * r * (0.5 + ph), cy + math.sin(a) * r * (0.5 + ph) - ph * 120
            sparkle(p, x, y, size * (1 - ph) + 3, col + (int(240 * math.sin(math.pi * ph)),))
    ov(c, f)


def rays(c, cx, cy, t, a=1.0, n=14, col=(255, 230, 150)):
    def f(p):
        for i in range(n):
            ang = 2 * math.pi * i / n + t * 0.15
            w = 0.09
            L = 2600
            p.poly([(cx, cy), (cx + L * math.cos(ang - w), cy + L * math.sin(ang - w)), (cx + L * math.cos(ang + w), cy + L * math.sin(ang + w))], fill=col + (int(70 * a),))
    ov(c, f)


# ------------------------------------------------------------- scenes
def sc_village(c, t, T):
    put(c, oliver(380, t, 1, 'curious' if t < 1.2 else 'happy', pose='wave', bob=-0.02 * abs(math.sin(t * 6)), blink=blinking(t)), lerp(480, 620, t / T), 1830)
    return dict(amb=(1.0, 0.95, 0.92), lights=[('pt', 840, 1180, 500, 0.35, C_GOLD)], glows=[(840, 1180, 200, 0.3, C_GOLD)])


def sc_castle(c, t, T):
    u = t / T
    put(c, oliver(lerp(300, 240, u), t, 1, 'curious', pose='down', bob=-0.02 * abs(math.sin(t * 6)), look=(0.01, -0.02)), lerp(330, 520, u), 1800)
    return dict(amb=(0.55, 0.5, 0.75), lights=[('pt', 250, 330, 500, 0.4, C_MOON), ('pt', 605, 1450, 260, 0.5, C_GOLD)], glows=[(250, 330, 120, 0.4, C_MOON), (605, 1420, 120, 0.45, C_GOLD)])


def door_glow(t, I=1.0):
    k = 0.85 + 0.15 * math.sin(t * 2.3)
    return [('pt', 605, 1180, 480, 0.38 * I * k, C_GOLD)], [(605, 1150, 240, 0.14 * I * k, C_GOLD)]


def sc_door(c, t, T):
    p = Pen(c, 1)
    golden_door(c, p, 0.0, t)
    put(c, oliver(420, t, 1, 'curious' if t < 1.0 else 'surprised', pose='down', bob=-0.02 * abs(math.sin(t * 5)) if t < 1.2 else 0, look=(0.015, -0.01)), lerp(160, 260, ease(t / 1.2)), 1850)
    L1, G1 = torches(c, t)
    L2, G2 = door_glow(t)
    return dict(amb=(0.26, 0.23, 0.36), lights=L1 + L2, glows=G1 + G2)


def sc_warning(c, t, T):
    p = Pen(c, 1)
    golden_door(c, p, 0.0, t, text_glow=0.5 + 0.5 * math.sin(t * 4))
    L1, G1 = torches(c, t)
    L2, G2 = door_glow(t)
    return dict(amb=(0.3, 0.26, 0.38), lights=L1 + L2 + [('pt', 605, 900, 260, 0.6 * (0.6 + 0.4 * math.sin(t * 4)), C_RED)], glows=G1 + G2)


def sc_crying(c, t, T):
    p = Pen(c, 1)
    golden_door(c, p, 0.0, t)
    def sob(pp):
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1
            y = 1150 + k * 60
            pp.line([(700 + ph * 120 + 12 * j, y + 8 * math.sin(j * 1.8 + t * 8)) for j in range(7)], (200, 220, 255, int(200 * (1 - ph))), 4)
    ov(c, sob)
    put(c, oliver(560, t, 1, 'listen' if t < 2.0 else 'worried', pose='ear', look=(0.015, 0), blink=blinking(t, 2)), 330, 1880)
    L1, G1 = torches(c, t)
    L2, G2 = door_glow(t)
    return dict(amb=(0.26, 0.23, 0.36), lights=L1 + L2, glows=G1 + G2)


def sc_handle(c, t, T):
    p = Pen(c, 1)
    turn = ease((t - 0.3) / (T - 0.5))
    golden_door(c, p, 0.0, t, handle_turn=turn)
    hx, hy = 665, 1300
    ex, ey = hx + 70 * math.cos(turn * 1.4), hy + 70 * math.sin(turn * 1.4)
    s = 600
    put(c, oliver(s, t, 1, 'worried' if t < 0.8 else 'determined', pose='reach', look=(0.015, 0), blink=blinking(t, 1)), ex - 0.36 * s, ey + 0.5 * s)
    L2, G2 = door_glow(t, 1.2)
    L1, G1 = torches(c, t)
    shake = 3 * math.sin(t * 40) * ease((t - 1.2) / 0.3)
    return dict(amb=(0.24, 0.21, 0.33), lights=L1 + L2 + [('pt', ex, ey - 200, 300, 0.3, C_GOLD)], glows=G1 + G2, shake=shake)


def debris(c, t, n=40, seed=3):
    rng = np.random.RandomState(seed)
    def f(p):
        for i in range(n):
            x0, v, sz = rng.uniform(0, BW), rng.uniform(600, 1400), rng.uniform(8, 26)
            t0 = rng.uniform(0, 1.0)
            if t > t0:
                y = (t - t0) * v + 0.5 * 1800 * (t - t0) ** 2 - 50
                if y < BH:
                    p.poly(ell_pts(x0 + 30 * math.sin(i), y, sz, sz * 0.7, i, 0.2, i), fill=(110, 100, 130, 255))
    ov(c, f)


def sc_boom(c, t, T):
    p = Pen(c, 1)
    f = ease(t / 0.35)
    golden_door(c, p, f, t)
    put(c, oliver(420, t, 1, 'shock', pose='back', lean=-0.12, tear=False), 240 - 60 * ease(t / 0.4), 1860)
    debris(c, t)
    flash = math.exp(-max(0, t - 0.1) * 2.2) if t > 0.1 else 0
    L1, G1 = torches(c, t)
    lights = L1 + [('pt', 605, 1200, 700, 3.5 * flash + 0.6, C_WHITE)]
    glows = G1 + [(605, 1200, 500, 0.95 * flash, C_WHITE), (605, 1250, 300, 0.5, C_GOLD)]
    return dict(amb=(0.25 + 0.6 * flash, 0.23 + 0.55 * flash, 0.32 + 0.4 * flash), lights=lights, glows=glows, shake=26 * math.exp(-t * 1.0))


DR = (985, 1830, 950)


def sc_reveal(c, t, T):
    lit = ease((t - 1.2) / 1.2)
    put(c, oliver(260, t, 1, 'scared', pose='back', lean=-0.1), 150, 1860)
    info = put_dragon(c, *DR, t, 'fierce')
    ex, ey = info['eye']
    return dict(amb=(0.06 + 0.42 * lit, 0.05 + 0.36 * lit, 0.1 + 0.32 * lit),
                lights=[('pt', ex, ey, 40, 2.0, C_BLUE), ('pt', 380, 700, 600, 0.6 * lit, C_MOON), ('pt', 760, 1200, 700, 0.8 * lit, C_GOLD)],
                glows=[(ex, ey, 70, 0.8, C_BLUE)])


def sc_back(c, t, T):
    u = ease(t / 1.2)
    put(c, oliver(330, t, 1, 'scared', pose='back', lean=-0.12, tear=True), lerp(300, 160, u), 1860)
    info = put_dragon(c, *DR, t, 'fierce', head=(0.1 * u, 0.22 * u), jaw=0.35 + 0.15 * math.sin(t * 5))
    nx, ny = info['nose']
    def smoke(p):
        for k in range(4):
            ph = (t * 0.7 + k / 4) % 1
            p.poly(ell_pts(nx - ph * 90, ny - ph * 140, 18 + ph * 40, 14 + ph * 30, 0, 0.1, k), fill=(200, 200, 210, int(150 * (1 - ph))))
    ov(c, smoke)
    ex, ey = info['eye']
    return dict(amb=(0.48, 0.41, 0.42), lights=[('pt', ex, ey, 40, 1.6, C_BLUE), ('pt', 760, 1200, 700, 0.6, C_GOLD)], glows=[(ex, ey, 70, 0.6, C_BLUE)], shake=3 * math.sin(t * 20) * (t < 1.5))


def talking(key, t, scene_start):
    l = LK[key]
    tt = scene_start + t
    if l['start'] < tt < l['start'] + l['dur']:
        return abs(math.sin((tt - l['start']) * 11)) * 0.35
    return 0.0


def sc_whisper(c, t, T):
    st = SCN_START['whisper']
    soft = ease((t - 0.5) / 1.2)
    put(c, oliver(330, t, 1, 'surprised' if t < 2.5 else 'gentle', pose='down', look=(0.01, -0.02), blink=blinking(t, 3)), 170, 1860)
    info = put_dragon(c, *DR, t, 'fierce' if t < 0.6 else ('sad' if t < 3.0 else 'gentle'), head=(0.12, 0.25 + 0.05 * soft), jaw=talking('whisper_d', t, st))
    ex, ey = info['eye']
    return dict(amb=(0.48, 0.41, 0.44), lights=[('pt', ex, ey, 40, 1.4, C_BLUE), ('pt', 760, 1200, 700, 0.6, C_GOLD)], glows=[(ex, ey, 60, 0.5, C_BLUE)])


def sc_chain(c, t, T):
    info = put_dragon(c, *DR, t, 'gentle', head=(0.12, 0.3))
    lx, ly = info['lock']
    if (t % 1.2) < 0.5:
        sparkles(c, t, lx, ly, 60, n=3, size=26)
    put(c, oliver(330, t, 1, 'curious', look=(0.015, -0.03)), 170, 1860)
    return dict(amb=(0.46, 0.4, 0.44), lights=[('pt', lx, ly, 200, 0.6, C_MOON), ('pt', 760, 1200, 700, 0.5, C_GOLD)], glows=[], cam_target=(lx, ly))


def sc_story(c, t, T):
    p = Pen(c, 1)
    ov(c, lambda pp: king_silhouette(pp, 330 + 20 * math.sin(t), 1950, 1.35, ease(t / 0.8)))
    def chains(pp):
        for k in range(10):
            a = k / 9
            x0, y0 = 1210, 900 + a * 700
            pp.line([(x0, y0), (760 + 80 * math.sin(a * 6), 1300 + a * 200)], (60, 55, 70, 230), 10)
    info = put_dragon(c, 900, 1950, 900, t, 'sad', head=(0.15, 0.3))
    ov(c, chains)
    ex, ey = info['eye']
    return dict(amb=(0.5, 0.38, 0.32), lights=[('pt', 470, 690, 200, 1.2, C_RED), ('pt', ex, ey, 30, 1.0, C_BLUE)],
                glows=[(470, 690, 70, 0.8, C_RED), (ex, ey, 50, 0.4, C_BLUE)], grade='sepia')


def sc_key(c, t, T):
    unlock = t > 1.4
    fall = ease((t - 1.5) / 1.0)
    info = put_dragon(c, *DR, t, 'gentle', head=(0.12, 0.3), chain=1.0, fall=fall, lock_open=unlock)
    put(c, oliver(360, t, 1, 'determined' if t < 1.4 else 'joy', pose='key'), 250, 1860)
    kx, ky = 250 + 0.28 * 360, 1860 - (0.72 + 0.24) * 360
    lx, ly = info['lock']
    sparkles(c, t, kx, ky, 40, n=5, col=(170, 230, 255), size=16)
    if unlock and t < 2.6:
        sparkles(c, t, lx, ly, 70, n=8, size=24, seed=2)
    return dict(amb=(0.45, 0.4, 0.46), lights=[('pt', kx, ky, 160, 1.4, C_BLUE), ('pt', 760, 1200, 700, 0.6, C_GOLD)], glows=[(kx, ky, 60, 0.7, C_BLUE)])


def sc_transform(c, t, T):
    g = ease(t / T)
    info = put_dragon(c, *DR, t, 'closed', head=(0.12, 0.3), chain=0.0)
    put(c, oliver(320, t, 1, 'shock', pose='back', lean=-0.08), 200, 1860)
    def spiral(p):
        for i in range(36):
            ph = (t * 0.5 + i / 36) % 1
            a = i * 0.9 + t * 3
            r = 520 * (1 - ph)
            x, y = 760 + math.cos(a) * r, 1250 + math.sin(a) * r * 0.8 - ph * 300
            sparkle(p, x, y, 10 + 18 * g, (255, 230, 150, int(240 * g * math.sin(math.pi * ph))))
    ov(c, spiral)
    return dict(amb=(0.45 + 0.3 * g, 0.4 + 0.3 * g, 0.42 + 0.15 * g), lights=[('pt', 760, 1250, 650, 3.0 * g, C_GOLD)], glows=[(760, 1250, 600, 0.95 * g ** 1.5, C_GOLD)])


def sc_shock(c, t, T):
    put(c, oliver(950, t, 1, 'shock', pose='down', look=(0.015, -0.01), blink=False), 520, 2400)
    sparkles(c, t, 900, 1100, 300, n=10, size=22)
    return dict(amb=(0.55, 0.48, 0.45), lights=[('pt', 1100, 1200, 700, 1.4, C_GOLD)], glows=[(1150, 1100, 300, 0.4, C_GOLD)])


def sc_prince(c, t, T):
    rays(c, 760, 1250, t, 0.8)
    appear = ease(t / 0.8)
    put(c, prince(560, t, -1, 'joy' if t > 1.5 else 'gentle', blink=blinking(t, 4)), 760, 1850)
    put(c, oliver(330, t, 1, 'shock' if t < 1.2 else 'joy', pose='down' if t < 1.2 else 'cheer'), 260, 1860)
    sparkles(c, t, 760, 1300, 260, n=10, size=20)
    return dict(amb=(0.75, 0.68, 0.6), lights=[('pt', 760, 1250, 700, 1.6 * (1.3 - 0.3 * appear), C_GOLD)], glows=[(760, 1150, 350, 0.5 * (1.2 - 0.4 * appear), C_GOLD)])


def sc_final(c, t, T):
    rays(c, 605, 1250, t, 1.0, n=16)
    def gate(p):
        o = ease(t / 1.2)
        for side in (-1, 1):
            w = 150 * (1 - o)
            x0 = 605 + side * 150
            p.poly([(x0, 1560), (x0, 1300), (x0 - side * w, 1300), (x0 - side * w, 1560)], fill=(120, 80, 40, 255))
    ov(c, gate)
    rng = np.random.RandomState(1)
    def confetti(p):
        cols = [(255, 90, 90), (255, 210, 80), (90, 200, 120), (90, 160, 255), (240, 120, 220)]
        for i in range(70):
            x0 = rng.uniform(0, BW); v = rng.uniform(250, 500); t0 = rng.uniform(0.6, 2.0)
            if t > t0:
                y = (t - t0) * v + rng.uniform(-200, 400)
                x = x0 + 40 * math.sin(t * 3 + i)
                a = t * 4 + i
                p.poly([(x + 10 * math.cos(a), y + 6 * math.sin(a)), (x - 10 * math.cos(a), y - 6 * math.sin(a)), (x - 10 * math.cos(a) + 4, y - 6 * math.sin(a) + 10), (x + 10 * math.cos(a) + 4, y + 6 * math.sin(a) + 10)], fill=cols[i % 5] + (255,))
    put(c, prince(420, t, 1, 'joy'), 760, 1900)
    put(c, oliver(420, t, 1, 'joy', pose='cheer', bob=-0.04 * abs(math.sin(t * 5))), 460, 1920)
    ov(c, confetti)
    return dict(amb=(1.0, 0.95, 0.85), lights=[('pt', 605, 1400, 600, 0.8, C_GOLD)], glows=[(605, 1420, 260, 0.6, C_GOLD)])


def sc_moral(c, t, T):
    rays(c, 840, 1180, t, 0.6, n=12)
    put(c, oliver(250, t, 1, 'joy', pose='wave'), 520, 1820)
    return dict(amb=(1.0, 0.93, 0.88), lights=[('pt', 840, 1180, 600, 0.5, C_GOLD)], glows=[(840, 1180, 260, 0.45, C_GOLD)])


SC = {
    'village': (sc_village, 'village', ((605, 1000, 1.05), (605, 1240, 1.0))),
    'castle': (sc_castle, 'castle', ((605, 1150, 1.0), (560, 1300, 1.15))),
    'door': (sc_door, 'corridor', ((605, 1250, 1.0), (560, 1220, 1.08))),
    'warning': (sc_warning, 'corridor', ((605, 1080, 1.5), (605, 1060, 1.7))),
    'crying': (sc_crying, 'corridor', ((560, 1300, 1.12), (520, 1320, 1.2))),
    'handle': (sc_handle, 'corridor', ((560, 1400, 1.2), (600, 1380, 1.35))),
    'boom': (sc_boom, 'corridor', ((605, 1230, 1.15), (605, 1200, 1.0))),
    'reveal': (sc_reveal, 'chamber', ((605, 1500, 1.12), (605, 1100, 1.0))),
    'back': (sc_back, 'chamber', ((560, 1300, 1.0), (520, 1350, 1.06))),
    'whisper': (sc_whisper, 'chamber', ((540, 1300, 1.05), (520, 1260, 1.12))),
    'chain': (sc_chain, 'chamber', ((560, 1300, 1.1), (560, 1250, 1.5))),
    'story': (sc_story, 'castle', ((605, 1250, 1.05), (605, 1200, 1.12))),
    'key': (sc_key, 'chamber', ((520, 1350, 1.05), (520, 1330, 1.12))),
    'transform': (sc_transform, 'chamber', ((620, 1300, 1.0), (680, 1250, 1.1))),
    'shock': (sc_shock, 'chamber', ((560, 1400, 1.1), (560, 1400, 1.2))),
    'prince': (sc_prince, 'chamber', ((560, 1350, 1.05), (560, 1350, 1.0))),
    'final': (sc_final, 'castle_day', ((605, 1250, 1.12), (605, 1150, 1.0))),
    'moral': (sc_moral, 'village', ((605, 1100, 1.0), (680, 1050, 1.1))),
}

order = []
for l in LINES:
    if l['scene'] not in order:
        order.append(l['scene'])
starts = {k: min(l['start'] for l in LINES if l['scene'] == k) for k in order}
SCN = []
for i, k in enumerate(order):
    st = 0.0 if i == 0 else starts[k] - 0.15
    en = (starts[order[i + 1]] - 0.15) if i + 1 < len(order) else TOTAL
    SCN.append(dict(key=k, start=st, end=en))
SCN_START = {s['key']: s['start'] for s in SCN}

CAP_COL = {'N': ((255, 255, 255, 255), (30, 20, 40, 255)), 'O': ((150, 230, 140, 255), (20, 50, 25, 255)), 'D': ((130, 215, 255, 255), (20, 30, 70, 255))}


def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        test = (cur + ' ' + w_).strip()
        if font.getlength(test) <= maxw:
            cur = test
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    return lines


@functools.lru_cache(None)
def text_block(text, size, fontpath, fill, stroke, sw, maxw=900, glow=None):
    font = ImageFont.truetype(fontpath, size)
    lines = wrap(text, font, maxw)
    lh = int(size * 1.15)
    img = Image.new('RGBA', (W, lh * len(lines) + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        d.text((W / 2, 40 + i * lh), ln, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor='ma')
    back = Image.new('RGBA', img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(back)
    gc = glow or (5, 0, 15, 170)
    for i, ln in enumerate(lines):
        bd.text((W / 2, 40 + i * lh), ln, font=font, fill=gc, stroke_width=sw + (10 if glow else 3), stroke_fill=gc, anchor='ma')
    back = back.filter(ImageFilter.GaussianBlur(14 if glow else 6))
    back.alpha_composite(img)
    return back


def with_alpha(img, a):
    if a >= 0.999:
        return img
    arr = np.asarray(img).copy()
    arr[..., 3] = (arr[..., 3] * a).astype(np.uint8)
    return Image.fromarray(arr)


CAPS = [dict(text=(l['text'] if l['speaker'] == 'N' else '“' + l['text'] + '”'), sp=l['speaker'], start=l['start'] - 0.05, end=l['start'] + l['dur'] + 0.15) for l in LINES]
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.42 * np.clip((((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2) - 0.3, 0, 1) ** 1.1).astype(np.float32)[..., None]
GRAIN = [np.random.RandomState(i).normal(0, 3.5, (H, W, 1)).astype(np.float32) for i in range(4)]
del yy, xx
SEPIA = np.array([[0.393, 0.769, 0.189], [0.349, 0.686, 0.168], [0.272, 0.534, 0.131]], np.float32)


def render_scene(key, t):
    fn, bgk, cam = SC[key]
    info = next(s for s in SCN if s['key'] == key)
    T = info['end'] - info['start']
    c = BG(bgk).convert('RGBA')
    L = fn(c, t, T)
    arr = apply_light(c, L['amb'], L['lights'], L['glows'])
    if L.get('grade') == 'sepia':
        sep = arr @ SEPIA.T
        arr = np.clip(sep * np.array([1.0, 0.82, 0.7], np.float32), 0, 255)
    img = Image.fromarray(arr.astype(np.uint8))
    (cx0, cy0, z0), (cx1, cy1, z1) = cam
    if 'cam_target' in L:
        cx1, cy1 = L['cam_target']
    u = ease(t / T)
    cx, cy, z = lerp(cx0, cx1, u), lerp(cy0, cy1, u), lerp(z0, z1, u)
    if L.get('shake'):
        cx += L['shake'] * math.sin(t * 31); cy += L['shake'] * math.sin(t * 27 + 1)
    cw, ch = W / z, H / z
    cx = min(max(cx, cw / 2), BW - cw / 2); cy = min(max(cy, ch / 2), BH - ch / 2)
    fr = img.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    return np.asarray(fr).astype(np.float32)


def render_frame(i):
    T = i / FPS
    h = 0.2
    parts = [s for s in SCN if (T >= s['start'] - h or s['start'] == 0) and (T < s['end'] + h or s['end'] >= TOTAL) and T >= s['start'] - h and T < s['end'] + h]
    hard = {'boom'}  # hard cut into the explosion
    if len(parts) == 2 and parts[1]['key'] in hard:
        parts = [parts[0]] if T < parts[1]['start'] else [parts[1]]
    if len(parts) == 1:
        arr = render_scene(parts[0]['key'], T - parts[0]['start'])
    else:
        a, b = parts[0], parts[1]
        u = ease((T - (b['start'] - h)) / (2 * h))
        arr = render_scene(a['key'], T - a['start']) * (1 - u) + render_scene(b['key'], T - b['start']) * u
    arr = arr * VIG + GRAIN[i % 4]
    fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    if T < 3.3:
        a = ease(T / 0.5) * (1 - ease((T - 2.8) / 0.5))
        tb = text_block('The Boy Who Opened a Forbidden Door', 104, FONT_TITLE, (255, 222, 120, 255), (70, 30, 10, 255), 8, maxw=900, glow=(255, 170, 60, 150))
        fr.alpha_composite(with_alpha(tb, a), (0, 210))
    for cp in CAPS:
        if cp['start'] - 0.1 <= T < cp['end'] + 0.1 and not (T < 3.3 and cp is CAPS[0]):
            a = ease((T - cp['start'] + 0.1) / 0.15) * (1 - ease((T - cp['end']) / 0.1))
            fill, stroke = CAP_COL[cp['sp']]
            img = text_block(cp['text'], 62 if cp['sp'] == 'N' else 70, FONT_CAP, fill, stroke, 7, maxw=900)
            fr.alpha_composite(with_alpha(img, a), (0, 330 - img.height // 2 + 40))
    if T > TOTAL - 1.0:
        a = ease((T - (TOTAL - 1.0)) / 0.4)
        tb = text_block('THE END', 110, FONT_TITLE, (255, 222, 120, 255), (70, 30, 10, 255), 8, glow=(255, 170, 60, 150))
        fr.alpha_composite(with_alpha(tb, a), (0, 900))
    if T > TOTAL - 0.45:
        k = 1 - ease((T - (TOTAL - 0.45)) / 0.45) * 0.9
        fr = Image.fromarray((np.asarray(fr.convert('RGB')).astype(np.float32) * k).astype(np.uint8)).convert('RGBA')
    return fr.convert('RGB')
