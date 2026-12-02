"""Scene choreography, lighting and compositor for the Lily monster short."""
import json, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys; sys.path.insert(0, '/home/claude/shorts-studio/studio'); from kit_bedroom import *

FPS = 30
W, H = 1080, 1920
D = __import__('os').environ.get('JOB', '.')
FONT_CAP = '/home/claude/shorts-studio/assets/fonts/fredoka-latin-600-normal.ttf'
FONT_TITLE = '/home/claude/shorts-studio/assets/fonts/baloo-2-latin-700-normal.ttf'

TL = json.load(open(D + '/timeline.json'))
TOTAL = TL['total']
LINES = TL['lines']


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def blinking(t, seed=0):
    return (t + seed * 1.3) % 2.9 < 0.11


@functools.lru_cache(None)
def BG(key):
    if key == 'night':
        return bedroom(False)
    if key == 'day':
        return bedroom(True)
    if key == 'under':
        return underbed()


def put(canvas, sp, x, y):
    img, ax, ay = sp
    px, py = int(round(x - ax)), int(round(y - ay))
    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(canvas.width, px + img.width), min(canvas.height, py + img.height)
    if x1 > x0 and y1 > y0:
        canvas.alpha_composite(img.crop((x0 - px, y0 - py, x1 - px, y1 - py)), (x0, y0))


def put_monster(c, x, y, s, t, facing=1, **kw):
    (sp, eyes) = monster(s, t, facing, **kw)
    put(c, sp, x, y)
    return [(x + ex, y + ey) for ex, ey in eyes]


def ov(c, fn):
    o = Image.new('RGBA', c.size, (0, 0, 0, 0))
    fn(Pen(o, 1))
    c.alpha_composite(o)


# ------------------------------------------------------------------ lighting
LS = 4
lw, lh = BW // LS, BH // LS
GY, GX = (np.mgrid[0:lh, 0:lw].astype(np.float32) + 0.5) * LS
C_MOON = np.array([0.55, 0.68, 1.0], np.float32)
C_FLASH = np.array([1.0, 0.93, 0.72], np.float32)
C_LIME = np.array([0.72, 1.0, 0.35], np.float32)
C_RED = np.array([1.0, 0.15, 0.2], np.float32)
C_PURP = np.array([0.72, 0.45, 1.0], np.float32)
C_WARM = np.array([1.0, 0.78, 0.55], np.float32)
C_SUN = np.array([1.0, 0.92, 0.7], np.float32)


def field(lights, base):
    L = np.zeros((lh, lw, 3), np.float32) + np.array(base, np.float32)
    for l in lights:
        if l[0] == 'pt':
            _, x, y, r, I, col = l
            g = np.exp(-((GX - x) ** 2 + (GY - y) ** 2) / (r * r))
            L += g[..., None] * (I * col)
        elif l[0] == 'cone':
            _, x, y, ang, spread, length, I, col = l
            dx, dy = GX - x, GY - y
            d = np.sqrt(dx * dx + dy * dy) + 1e-3
            da = np.abs((np.arctan2(dy, dx) - ang + np.pi) % (2 * np.pi) - np.pi)
            m = np.clip((spread - da) / (spread * 0.45), 0, 1) * np.clip(1 - d / length, 0, 1) ** 0.8 * np.clip(d / 30, 0, 1)
            L += m[..., None] * (I * col)
    return L


def upscale(L):
    chans = [np.asarray(Image.fromarray(L[..., k]).resize((BW, BH), Image.BILINEAR)) for k in range(3)]
    return np.stack(chans, -1)


def apply_light(c, amb, lights, glows):
    arr = np.asarray(c.convert('RGB')).astype(np.float32)
    arr *= upscale(field(lights, amb))
    if glows:
        E = upscale(field([('pt',) + g for g in glows], (0, 0, 0)))
        arr = 255 - (255 - np.clip(arr, 0, 255)) * np.clip(1 - E, 0, 1)
    return np.clip(arr, 0, 255)


def eye_lights(eyes, s, I=1.6, glow=0.55, col=C_LIME):
    k = min(1.0, 450.0 / s)
    lights = [('pt', x, y, s * 0.11, I * (0.55 + 0.45 * k), col) for x, y in eyes]
    glows = [(x, y, min(s * 0.2, 95), glow * (0.4 + 0.6 * k), col) for x, y in eyes]
    return lights, glows


AMB_NIGHT = (0.16, 0.17, 0.34)
MOON = ('cone', 760, 420, 1.78, 0.33, 1750, 0.55, C_MOON)


# ------------------------------------------------------------------ scenes (each returns lighting dict)
def sc_noises(c, t, T):
    p = Pen(c, 1)
    pillow(p)
    shake = 4 * math.sin(t * 40) if (t % 1.7) < 0.35 else 0
    look = (0.015 * math.sin(t * 1.6), 0.008)
    put(c, lily(430, t, 1, 'scared' if t > 1.0 else 'curious', look=look, blink=blinking(t)), 860 + shake * 0.3, 1430)
    blanket(p, t, lift=shake)
    if (t % 1.7) < 0.6:
        def scratch(pp):
            for k in range(3):
                x = 700 + k * 110 + 20 * math.sin(t * 9 + k)
                pts = [(x + 10 * j, 1515 + 12 * math.sin(j * 2 + t * 20)) for j in range(6)]
                pp.line(pts, (230, 220, 255, 190), 4)
        ov(c, scratch)
    return dict(amb=AMB_NIGHT, lights=[MOON, ('pt', 860, 1150, 330, 0.35, C_MOON)], glows=[(760, 450, 140, 0.35, C_MOON)])


def flashlight_tip(x, y, s, facing):
    return (x + facing * 0.5 * s, y - 0.44 * s)


def sc_courage(c, t, T):
    p = Pen(c, 1)
    pillow(p); blanket(p, t)
    on = t > 1.0
    crouch = ease((t - 1.6) / 2.0) * 50
    x, y, s = 440, 1720 + crouch, 560
    put(c, lily(s, t, 1, 'scared' if t < 1.0 else 'curious', pose='flashlight', flash_on=on, blink=blinking(t, 1)), x, y)
    lights = [MOON]
    glows = [(760, 450, 140, 0.3, C_MOON)]
    tx, ty = flashlight_tip(x, y, s, 1)
    if on:
        ang = math.atan2(1525 - ty, 950 - tx)
        lights.append(('cone', tx, ty, ang, 0.3, 950, 1.7, C_FLASH))
        glows.append((tx, ty, 40, 0.8, C_FLASH))
    if t > 3.4 and not blinking(t, 2):
        eyes = [(915, 1515), (950, 1515)]
        for (ex, ey) in eyes:
            ov(c, lambda pp, ex=ex, ey=ey: pp.poly(ell_pts(ex, ey, 9, 11, 0, 0, 1), fill=(200, 255, 90, 255)))
        lights += [('pt', ex, ey, 20, 1.5, C_LIME) for ex, ey in eyes]
        glows += [(ex, ey, 40, 0.5, C_LIME) for ex, ey in eyes]
    return dict(amb=AMB_NIGHT, lights=lights, glows=glows)


AMB_UNDER = (0.07, 0.06, 0.12)


def sc_discover(c, t, T):
    s = 430
    eyes = put_monster(c, 605, 1660, s, t, 1, expr='curious', blink=blinking(t, 3), look=(0, 0.01 * math.sin(t * 2)))
    ang = -math.pi / 2 + lerp(-0.55, 0.0, ease(t / 1.6))
    L, G = eye_lights(eyes, s)
    return dict(amb=AMB_UNDER, lights=[('cone', 605, 2300, ang, 0.24, 1500, 1.5, C_FLASH)] + L, glows=G)


def sc_crying(c, t, T):
    s = 640
    sob = 6 * math.sin(t * 14)
    eyes = put_monster(c, 605, 1770 + sob, s, t, 1, expr='cry', tear=True, squash=0.02 * math.sin(t * 14))
    L, G = eye_lights(eyes, s, 1.3, 0.45)
    return dict(amb=AMB_UNDER, lights=[('cone', 605, 2350, -math.pi / 2, 0.26, 1500, 1.4, C_FLASH)] + L, glows=G)


def sc_whisper(c, t, T):
    p = Pen(c, 1)
    pillow(p); blanket(p, t)
    put(c, lily(1000, t, 1, 'gentle' if t > 0.6 else 'curious', look=(0.012, 0.01), blink=blinking(t, 4)), 560, 2230)
    return dict(amb=(0.12, 0.13, 0.26), lights=[('pt', 900, 1900, 520, 0.9, C_LIME), ('pt', 560, 1550, 420, 0.45, C_FLASH), MOON],
                glows=[(1050, 2050, 260, 0.3, C_LIME)])


def sc_replies(c, t, T):
    s = 540
    tr = 5 * math.sin(t * 35)
    eyes = put_monster(c, 700 + tr, 1720, s, t, -1, expr='scared', pose='point', look=(-0.03, 0), blink=blinking(t, 5))
    L, G = eye_lights(eyes, s, 1.3, 0.45)
    return dict(amb=AMB_UNDER, lights=[('cone', 640, 2350, -math.pi / 2 - 0.05, 0.27, 1500, 1.3, C_FLASH)] + L, glows=G)


def sc_closet(c, t, T):
    p = Pen(c, 1)
    pillow(p); blanket(p, t)
    f = 0.62 * ease((t - 0.3) / 3.2)
    closet_door(p, f)
    x, y, s = 930, 1720, 400
    put(c, lily(s, t, -1, 'scared', pose='flashlight', flash_on=True, look=(-0.015, 0)), x, y)
    eyes = put_monster(c, 1110, 1730, 190, t, -1, expr='scared', look=(-0.03, 0))
    tx, ty = flashlight_tip(x, y, s, -1)
    flick = 1.0 if (t % 0.9) > 0.07 else 0.4
    lights = [MOON, ('cone', tx, ty, math.atan2(1050 - ty, 260 - tx), 0.22, 1200, 1.5 * flick, C_FLASH)]
    L, G = eye_lights(eyes, 190, 1.4, 0.4)
    glows = G + [(tx, ty, 40, 0.8, C_FLASH)]
    if t > 2.0:
        a = ease((t - 2.0) / 0.6)
        for ex in (170, 250):
            ov(c, lambda pp, ex=ex: pp.poly(ell_pts(ex, 1000, 22, 9, 0.15 if ex < 200 else -0.15, 0, 1), fill=(255, 60, 60, int(255 * a))))
            lights.append(('pt', ex, 1000, 26, 1.6 * a, C_RED))
            glows.append((ex, 1000, 70, 0.7 * a, C_RED))
    return dict(amb=(0.12, 0.12, 0.25), lights=lights + L, glows=glows)


def sc_scream(c, t, T):
    p = Pen(c, 1)
    pillow(p); blanket(p, t)
    closet_door(p, 0.62)
    ov(c, lambda pp: shadow_creature(pp, t, 220, 1100, 0.7, 0.9))
    put(c, lily(620, t, -1, 'scream', pose='hug', tear=True), 700, 1790)
    eyes = put_monster(c, 690, 1620, 250, t, -1, expr='scared', tear=True)
    L, G = eye_lights(eyes, 250, 1.3, 0.4)
    lights = [MOON, ('pt', 200, 1050, 320, 0.8, C_RED), ('pt', 700, 1500, 420, 0.35, C_PURP)] + L
    glows = G + [(170, 1000, 70, 0.7, C_RED), (250, 1000, 70, 0.7, C_RED)]
    return dict(amb=(0.13, 0.12, 0.24), lights=lights, glows=glows, shake=9)


def sc_unexpected(c, t, T):
    s = 950
    det = t > 0.7
    eyes = put_monster(c, 640, 2000, s, t, -1, expr='determined' if det else 'scared', look=(-0.02, 0))
    I = 1.3 + (0.8 * ease((t - 0.7) / 0.6))
    L, G = eye_lights(eyes, s, I, 0.4 + 0.4 * ease((t - 0.7) / 0.6))
    return dict(amb=(0.1, 0.09, 0.2), lights=[('pt', 0, 1300, 600, 0.9, C_RED), ('pt', 640, 1500, 700, 0.35, C_PURP)] + L, glows=G)


ROAR_LINE = next(l for l in LINES if l['key'] == 'roar')
ROAR_T = 0.2 + ROAR_LINE['dur'] * 0.64

def sc_roar(c, t, T):
    R = ROAR_T
    p = Pen(c, 1)
    pillow(p); blanket(p, t)
    closet_door(p, 0.62)
    rec = ease((t - R - 0.4) / 1.5)
    ov(c, lambda pp: shadow_creature(pp, t, lerp(260, 160, rec), 1080, lerp(1.25, 0.95, rec), 0.95))
    put(c, lily(330, t, -1, 'scream' if t < R + 0.5 else 'surprised', pose='cheeks' if t < R + 0.5 else 'down'), 1080, 1730)
    if t < 0.7:
        u = t / 0.7
        x, y, s = lerp(980, 640, u), 1720 - math.sin(math.pi * u) * 300, 250
        expr, pose = 'determined', 'rest'
    else:
        g = ease((t - 0.7) / (R - 0.9))
        x, y, s = 640, lerp(1720, 1950, g), lerp(250, 1350, g)
        expr = 'roar' if t > R else 'determined'
        pose = 'up' if t > R else 'rest'
    eyes = put_monster(c, x, y, s, t, -1, expr=expr, pose=pose, look=(-0.02, 0))
    if t > R:
        def waves(pp):
            for n in range(4):
                age = (t - R - n * 0.25)
                if 0 < age < 1.2:
                    r = 120 + age * 650
                    a = int(220 * (1 - age / 1.2))
                    mx, my = x, y - 0.2 * s
                    ImageDraw.Draw(pp.img).arc([mx - r, my - r * 0.8, mx + r, my + r * 0.8], 140, 220, fill=(230, 200, 255, a), width=14)
        ov(c, waves)
    L, G = eye_lights(eyes, s, 1.5, 0.5)
    lights = [MOON, ('pt', x, y - 0.35 * s, 0.8 * s, 0.55, C_PURP), ('pt', 220, 1050, 360, 0.9 * (1 - 0.5 * rec), C_RED)] + L
    glows = G + [(lerp(220, 120, rec), 1000, 70, 0.8 * (1 - rec), C_RED), (lerp(300, 200, rec), 1000, 70, 0.8 * (1 - rec), C_RED)]
    return dict(amb=(0.12, 0.11, 0.24), lights=lights, glows=glows, shake=12 if R < t < R + 1.6 else 0)


def sc_vanish(c, t, T):
    p = Pen(c, 1)
    pillow(p); blanket(p, t)
    closet_door(p, 0.62 * (1 - ease((t - 0.8) / 1.2)))
    dis = ease(t / 1.6)
    ov(c, lambda pp: shadow_creature(pp, t + 4, 160, 1080, 0.95, 0.95, dis))
    put(c, lily(330, t, -1, 'surprised', blink=blinking(t, 7)), 1080, 1730)
    eyes = put_monster(c, 640, 1950, 1350, t, -1, expr='determined' if t < 1.2 else 'smile', look=(-0.02, 0))
    L, G = eye_lights(eyes, 1350, 1.3, 0.4)
    amb = tuple(lerp(a, b, ease(t / 1.6)) for a, b in zip((0.12, 0.11, 0.24), (0.24, 0.25, 0.45)))
    return dict(amb=amb, lights=[MOON, ('pt', 640, 1500, 800, 0.4, C_PURP)] + L, glows=G)


def sc_saved(c, t, T):
    p = Pen(c, 1)
    pillow(p); blanket(p, t)
    closet_door(p, 0.0)
    eyes = put_monster(c, 330, 2010, 1450, t, 1, expr='curious' if t < 1.6 else 'smile', look=(0.03, 0.02), blink=blinking(t, 8))
    put(c, lily(560, t, -1, 'teary', tear=True, look=(-0.015, -0.02), blink=False), 880, 1800)
    L, G = eye_lights(eyes, 1450, 1.0, 0.35)
    return dict(amb=(0.28, 0.27, 0.45), lights=[MOON, ('pt', 880, 1450, 450, 0.4, C_WARM)] + L, glows=G)


def sc_friend(c, t, T):
    p = Pen(c, 1)
    pillow(p); blanket(p, t)
    closet_door(p, 0.0)
    shrink = ease((t - 1.1) / 0.7)
    warm = ease((t - 0.5) / 1.5)
    if t < 1.8:
        s = lerp(1450, 300, shrink)
        x, y = lerp(330, 640, shrink), lerp(2010, 1760, shrink)
        put(c, lily(560, t, -1, 'teary' if t < 1.0 else 'joy', look=(-0.015, -0.02)), 880, 1800)
        eyes = put_monster(c, x, y, s, t, 1, expr='smile')
        if 1.1 < t < 1.9:
            a = 1 - abs((t - 1.5) / 0.4)
            ov(c, lambda pp: [sparkle(pp, x + 200 * math.cos(k * 1.05 + t * 3) , y - 0.4 * s + 200 * math.sin(k * 1.05 + t * 3), 26 * a, (255, 240, 190, int(240 * max(a, 0)))) for k in range(6)])
    else:
        s = 300
        put(c, lily(600, t, -1, 'joy', pose='hug'), 740, 1800)
        eyes = put_monster(c, 700, 1660, s, t, -1, expr='happy', pose='hug')
        def hearts(pp):
            for i in range(6):
                ph = ((t - 1.8) * 0.55 + i / 6) % 1
                hx = 720 + math.sin(i * 2.1 + t) * 220 * (0.4 + ph)
                hy = 1350 - ph * 520
                pp.poly(heart_pts(hx, hy, 22 + 8 * (i % 3)), fill=(255, 120, 170, int(235 * math.sin(math.pi * ph))))
        ov(c, hearts)
    L, G = eye_lights(eyes, s, 1.0, 0.3)
    amb = tuple(lerp(a, b, warm) for a, b in zip((0.28, 0.27, 0.45), (0.5, 0.4, 0.5)))
    return dict(amb=amb, lights=[MOON, ('pt', 720, 1500, 600, 0.6 * warm, C_WARM)] + L, glows=G)


AMB_DAY = (0.95, 0.93, 0.9)
SUN = ('cone', 760, 420, 1.85, 0.36, 1800, 0.45, C_SUN)


def sc_morning(c, t, T):
    p = Pen(c, 1)
    hp = ease((t - 1.9) / 0.6)
    pillow(p, handprint=1.0)
    closet_door(p, 0.0)
    stretch = t < 1.7
    put(c, lily(430, t, 1, 'sleepy' if stretch else ('curious' if t < 2.6 else 'surprised'), pose='stretch' if stretch else 'down', look=(0.02, 0.01)), 800, 1430)
    blanket(p, t)
    if t > 2.0:
        a = ease((t - 2.0) / 0.5)
        ov(c, lambda pp: [sparkle(pp, 1010 + 60 * math.cos(k * 2.1 + t * 2), 1215 + 40 * math.sin(k * 2.1 + t * 2), 13 * a, (255, 250, 210, int(240 * a))) for k in range(3)])
    return dict(amb=AMB_DAY, lights=[SUN], glows=[])


def sc_gone(c, t, T):
    p = Pen(c, 1)
    pillow(p, 1.0); blanket(p, t)
    closet_door(p, 0.0)
    put(c, lily(520, t, 1, 'sad', look=(0.02, 0.02), blink=blinking(t, 9)), 420, 1760)
    return dict(amb=(0.85, 0.83, 0.82), lights=[SUN], glows=[])


def sc_tonight(c, t, T):
    s = 430
    open_ = t > 1.0
    eyes = put_monster(c, 605, 1700, s, t, 1, expr='smile', blink=(not open_) or (2.6 < t < 2.75))
    L, G = eye_lights(eyes, s, 1.8 if open_ else 0, 0.6 if open_ else 0)
    return dict(amb=(0.025, 0.02, 0.05), lights=L, glows=G)


SC = {
    'noises': (sc_noises, 'night', ((760, 1160, 1.0), (860, 1190, 1.1))),
    'courage': (sc_courage, 'night', ((620, 1180, 1.0), (760, 1330, 1.12))),
    'discover': (sc_discover, 'under', ((605, 1420, 1.0), (605, 1500, 1.1))),
    'crying': (sc_crying, 'under', ((605, 1480, 1.06), (605, 1500, 1.12))),
    'whisper': (sc_whisper, 'night', ((600, 1250, 1.05), (600, 1230, 1.1))),
    'replies': (sc_replies, 'under', ((640, 1480, 1.05), (560, 1480, 1.1))),
    'closet': (sc_closet, 'night', ((620, 1170, 1.0), (420, 1120, 1.12))),
    'scream': (sc_scream, 'night', ((600, 1220, 1.08), (600, 1220, 1.12))),
    'unexpected': (sc_unexpected, 'night', ((620, 1250, 1.0), (640, 1300, 1.12))),
    'roar': (sc_roar, 'night', ((600, 1180, 1.05), (600, 1160, 1.0))),
    'vanish': (sc_vanish, 'night', ((600, 1160, 1.0), (600, 1160, 1.04))),
    'saved': (sc_saved, 'night', ((620, 1200, 1.05), (650, 1220, 1.1))),
    'friend': (sc_friend, 'night', ((640, 1210, 1.05), (680, 1250, 1.12))),
    'morning': (sc_morning, 'day', ((760, 1180, 1.0), (980, 1240, 1.55))),
    'gone': (sc_gone, 'day', ((640, 1250, 1.05), (700, 1300, 1.1))),
    'tonight': (sc_tonight, 'under', ((605, 1500, 1.0), (605, 1550, 1.1))),
}

# timeline: scene = first line start - 0.2
SCN = []
order = []
for l in LINES:
    if l['scene'] not in order:
        order.append(l['scene'])
starts = {k: min(l['start'] for l in LINES if l['scene'] == k) for k in order}
for i, k in enumerate(order):
    st = 0.0 if i == 0 else starts[k] - 0.2
    en = (starts[order[i + 1]] - 0.2) if i + 1 < len(order) else TOTAL
    SCN.append(dict(key=k, start=st, end=en))

CAP_COL = {'N': ((255, 255, 255, 255), (30, 20, 50, 255)), 'L': ((255, 196, 222, 255), (90, 20, 60, 255)),
           'M': ((206, 255, 120, 255), (55, 25, 95, 255)), 'W': ((206, 255, 120, 255), (55, 25, 95, 255))}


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


CAPS = []
for l in LINES:
    txt = l['text'] if l['speaker'] == 'N' else '“' + l['text'] + '”'
    CAPS.append(dict(text=txt, sp=l['speaker'], start=l['start'] - 0.05, end=l['start'] + l['dur'] + 0.2))

yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.5 * np.clip((((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2) - 0.3, 0, 1) ** 1.1).astype(np.float32)[..., None]
GRAIN = [np.random.RandomState(i).normal(0, 4.0, (H, W, 1)).astype(np.float32) for i in range(4)]
del yy, xx


def render_scene(key, t):
    fn, bgk, cam = SC[key]
    info = next(s for s in SCN if s['key'] == key)
    T = info['end'] - info['start']
    c = BG(bgk).convert('RGBA')
    L = fn(c, t, T)
    arr = apply_light(c, L['amb'], L['lights'], L['glows'])
    img = Image.fromarray(arr.astype(np.uint8))
    (cx0, cy0, z0), (cx1, cy1, z1) = cam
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
    parts = [s for s in SCN if (s['start'] == 0 or T >= s['start'] - h) and (s['end'] >= TOTAL or T < s['end'] + h) and (T >= s['start'] - h) and (T < s['end'] + h)]
    if len(parts) == 1:
        arr = render_scene(parts[0]['key'], T - parts[0]['start'])
    else:
        a, b = parts[0], parts[1]
        u = ease((T - (b['start'] - h)) / (2 * h))
        arr = render_scene(a['key'], T - a['start']) * (1 - u) + render_scene(b['key'], T - b['start']) * u
    arr = arr * VIG + GRAIN[i % 4]
    fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    if T < 3.6:
        a = ease(T / 0.5) * (1 - ease((T - 3.1) / 0.5))
        tb = text_block('The Little Girl Who Found a Monster Under Her Bed', 96, FONT_TITLE, (215, 185, 255, 255), (40, 12, 70, 255), 8, maxw=860, glow=(150, 80, 255, 150))
        fr.alpha_composite(with_alpha(tb, a), (0, 200))
    for cp in CAPS:
        if cp['start'] - 0.12 <= T < cp['end'] + 0.12 and not (T < 3.6 and cp is CAPS[0]) and cp['sp'] != 'W':
            a = ease((T - cp['start'] + 0.12) / 0.18) * (1 - ease((T - cp['end']) / 0.12))
            fill, stroke = CAP_COL[cp['sp']]
            img = text_block(cp['text'], 64 if cp['sp'] == 'N' else 72, FONT_CAP, fill, stroke, 7, maxw=880)
            fr.alpha_composite(with_alpha(img, a), (0, 320 - img.height // 2 + 40))
    wstart = next(l['start'] for l in LINES if l['key'] == 'tonight_m')
    if T > wstart:
        a = ease((T - wstart) / 0.4)
        tb = text_block('See you tonight!', 120, FONT_TITLE, (206, 255, 120, 255), (55, 25, 95, 255), 8, glow=(140, 90, 255, 170))
        fr.alpha_composite(with_alpha(tb, a), (0, 1000))
    if T > TOTAL - 0.5:
        k = 1 - ease((T - (TOTAL - 0.5)) / 0.5) * 0.9
        fr = Image.fromarray((np.asarray(fr.convert('RGB')).astype(np.float32) * k).astype(np.uint8)).convert('RGBA')
    return fr.convert('RGB')
