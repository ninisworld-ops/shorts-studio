"""Characters + sets for 'The Little Girl Who Found a Monster Under Her Bed'."""
import sys, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from art import (Pen, ell_pts, blob, limb, eye, brows, tears, mouth, sprite_canvas, finish_sprite, rgb, OUT, SS,
                 gradient, add_glow, sparkle, heart_pts)

BW, BH = 1210, 2150
SKIN, SKIN_S = rgb('f8d5bd'), rgb('e9b597')
HAIR, HAIR_S = rgb('5b3424'), rgb('43251a')
PJ, PJ_S = rgb('8fb8e8'), rgb('6d94cc')
RIBBON = rgb('f27fa6')


def fur_pts(cx, cy, rx, ry, spikes=30, depth=0.05, seed=0, ang=0.0, wob=0.0):
    rng = np.random.RandomState(seed)
    jit = rng.uniform(0.6, 1.4, spikes * 2)
    pts = []
    n = spikes * 2
    ca, sa = math.cos(ang), math.sin(ang)
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + (depth * jit[i] if i % 2 == 0 else -depth * 0.3) + wob * math.sin(3 * a)
        x, y = rx * r * math.cos(a), ry * r * math.sin(a)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


# ------------------------------------------------------------------ Lily
def lily(s, t=0.0, facing=1, expr='curious', pose='down', look=(0, 0), blink=False, tear=False, bob=0.0, flash_on=False, wu=2.0, hu=1.7):
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.014
    by = bob
    pen.poly(ell_pts(0, 0, 0.26, 0.045, 0, 0, 1), fill=(20, 10, 40, 70))
    # legs + socks
    for sx in (-0.075, 0.075):
        limb(pen, (sx, -0.3 + by), (sx * 1.1, -0.06), 0.09, PJ, ow)
        blob(pen, sx * 1.15 + 0.02, -0.04, 0.07, 0.045, rgb('f7b6c9'), ow=ow, seed=int(sx * 100) + 3)
    # back hair + pigtails
    blob(pen, 0, -0.74 + by, 0.32, 0.31, HAIR, ow=ow, shade=HAIR_S, seed=2)
    sw = 0.06 * math.sin(t * 2.5)
    for side in (-1, 1):
        blob(pen, side * 0.35, -0.62 + by, 0.1, 0.15, HAIR, ang=side * (0.35 + sw), ow=ow, shade=HAIR_S, seed=10 + side)
        blob(pen, side * 0.27, -0.74 + by, 0.05, 0.035, RIBBON, ang=0.5, ow=ow, seed=20 + side)
        blob(pen, side * 0.31, -0.71 + by, 0.05, 0.035, RIBBON, ang=-0.5, ow=ow, seed=22 + side)
    # body
    blob(pen, 0, -0.37 + by, 0.17, 0.16, PJ, ow=ow, shade=PJ_S, seed=4)
    for i, (x, y) in enumerate([(-0.08, -0.42), (0.07, -0.34), (-0.02, -0.28), (0.09, -0.45)]):
        pen.poly(ell_pts(x, y + by, 0.018, 0.018, 0, 0, i), fill=rgb('ffe27a'))
    pen.poly(ell_pts(0, -0.5 + by, 0.07, 0.03, 0, 0, 5), fill=rgb('f6f0ff'))

    def hand(p):
        blob(pen, p[0], p[1], 0.045, 0.045, SKIN, ow=ow, seed=int(p[0] * 99) % 50 + 30)
    sh_l, sh_r = (-0.13, -0.47 + by), (0.13, -0.47 + by)
    arms_front = []
    if pose == 'down':
        tgt = [(-0.2, -0.3 + by), (0.2, -0.3 + by)]
    elif pose == 'flashlight':
        tgt = [(-0.19, -0.3 + by), (0.33, -0.44 + by)]
    elif pose == 'cheeks':
        tgt = [(-0.2, -0.62 + by), (0.2, -0.62 + by)]
    elif pose == 'hug':
        tgt = [(0.12, -0.38 + by), (0.2, -0.42 + by)]
    elif pose == 'stretch':
        tgt = [(-0.3, -1.02 + by), (0.3, -1.02 + by)]
    else:
        tgt = [(-0.2, -0.3 + by), (0.2, -0.3 + by)]
    late = pose in ('cheeks', 'hug')
    def draw_arms():
        for shp, tg in ((sh_l, tgt[0]), (sh_r, tgt[1])):
            limb(pen, shp, tg, 0.08, PJ, ow)
            hand(tg)
    if not late:
        draw_arms()
    if pose == 'flashlight':
        fx, fy = tgt[1]
        pen.poly([(fx - 0.03, fy - 0.035), (fx + 0.12, fy - 0.045), (fx + 0.14, fy + 0.035), (fx - 0.03, fy + 0.03)], fill=rgb('5d6a7d'), outline=OUT, ow=ow)
        pen.poly([(fx + 0.12, fy - 0.06), (fx + 0.17, fy - 0.065), (fx + 0.17, fy + 0.06), (fx + 0.12, fy + 0.05)], fill=rgb('fff3b0') if flash_on else rgb('9aa6b5'), outline=OUT, ow=ow)
        hand((fx, fy))
    # head
    hx, hy = 0, -0.72 + by
    blob(pen, hx, hy, 0.29, 0.27, SKIN, ow=ow, shade=SKIN_S, seed=6)
    # bangs
    blob(pen, 0, hy - 0.16, 0.3, 0.13, HAIR, ow=ow, seed=7)
    for i, bx in enumerate((-0.15, -0.05, 0.06, 0.16)):
        pen.poly(ell_pts(bx, hy - 0.08, 0.075, 0.06, 0, 0.05, 40 + i), fill=HAIR)
    pen.line([(-0.12, hy - 0.22), (0.02, hy - 0.25)], rgb('8a5640'), 0.02)
    fx = 0.03
    ey = hy + 0.03
    em = 'blink' if blink else {'curious': 'open', 'scared': 'teary', 'gentle': 'open', 'scream': 'open', 'happy': 'open', 'joy': 'happy',
                                'worried': 'teary', 'teary': 'teary', 'surprised': 'open', 'sleepy': 'blink', 'sad': 'teary'}[expr]
    erx, ery = 0.062, (0.085 if expr in ('scream', 'surprised') else 0.075)
    eye(pen, fx - 0.105, ey, erx, ery, em, look, ow)
    eye(pen, fx + 0.105, ey, erx, ery, em, look, ow)
    bk = {'scared': 'worried', 'scream': 'surprised', 'worried': 'worried', 'teary': 'sad', 'surprised': 'surprised', 'sad': 'sad'}.get(expr)
    brows(pen, fx - 0.105, fx + 0.105, ey - 0.12, erx * 0.9, bk, ow * 0.9)
    pen.poly(ell_pts(fx - 0.19, hy + 0.11, 0.05, 0.03, 0, 0, 8), fill=rgb('f7a7b4'))
    pen.poly(ell_pts(fx + 0.19, hy + 0.11, 0.05, 0.03, 0, 0, 9), fill=rgb('f7a7b4'))
    pen.line([(fx, hy + 0.08), (fx + 0.012, hy + 0.1)], SKIN_S, 0.016)
    mk = {'curious': 'o', 'scared': 'wobble', 'gentle': 'smile', 'scream': 'big', 'happy': 'smile', 'joy': 'big', 'worried': 'wobble',
          'teary': 'smile', 'surprised': 'o', 'sleepy': 'smile', 'sad': 'frown'}[expr]
    if expr == 'scream':
        pen.poly(ell_pts(fx, hy + 0.18, 0.07, 0.085, 0, 0.03, 3), fill=rgb('6e2433'), outline=OUT, ow=ow)
        pen.poly(ell_pts(fx, hy + 0.23, 0.045, 0.025, 0, 0, 4), fill=rgb('f2869c'))
    else:
        mouth(pen, fx, hy + 0.15, 0.045, mk, ow)
    if tear:
        tears(pen, fx - 0.12, ey + 0.07, 0.04, t)
        tears(pen, fx + 0.12, ey + 0.07, 0.04, t + 0.5)
    if late:
        draw_arms()
    return finish_sprite(img, s, facing, wu, hu)


# ------------------------------------------------------------------ Monster
MP, MP_S, MP_B = rgb('8d5ce0'), rgb('6a3fb9'), rgb('c9b2f5')
EYE_POS = [(-0.13, -0.43), (0.13, -0.43)]   # unit coords of eye centres (relative to anchor, before mirroring)


def monster(s, t=0.0, facing=1, expr='curious', pose='rest', blink=False, tear=False, squash=0.0, look=(0, 0), shadow=True, wu=1.9, hu=1.6):
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.016
    sq = 1 + squash
    if shadow:
        pen.poly(ell_pts(0, 0, 0.34, 0.05, 0, 0, 1), fill=(10, 5, 30, 80))
    blob(pen, -0.13, -0.035, 0.1, 0.055, MP_S, ow=ow, seed=2)
    blob(pen, 0.13, -0.035, 0.1, 0.055, MP_S, ow=ow, seed=3)
    # arms
    def arm(side, mode):
        if mode == 'point' and side == 1:
            blob(pen, 0.42, -0.4, 0.15, 0.06, MP, ang=-0.25, ow=ow, shade=MP_S, seed=4)
            for k in range(3):
                pen.poly([(0.55, -0.45 + k * 0.02), (0.62, -0.47 + k * 0.03), (0.55, -0.42 + k * 0.02)], fill=rgb('f3e3a2'))
        elif mode == 'up':
            blob(pen, side * 0.38, -0.55, 0.08, 0.16, MP, ang=side * 0.6, ow=ow, shade=MP_S, seed=5 + side)
            for k in range(3):
                x0 = side * (0.45 + k * 0.03)
                pen.poly([(x0, -0.68), (x0 + side * 0.03, -0.76), (x0 + side * 0.04, -0.66)], fill=rgb('f3e3a2'), outline=OUT, ow=ow * 0.6)
        elif mode == 'hug':
            blob(pen, side * 0.2, -0.3, 0.14, 0.07, MP, ang=-side * 0.3, ow=ow, shade=MP_S, seed=7 + side)
        else:
            blob(pen, side * 0.32, -0.27, 0.07, 0.12, MP, ang=-side * 0.35, ow=ow, shade=MP_S, seed=9 + side)
    if pose != 'hug':
        arm(-1, pose); arm(1, pose)
    # horns
    for side in (-1, 1):
        pen.poly([(side * 0.08, -0.6 * sq), (side * 0.2, -0.82 * sq), (side * 0.18, -0.58 * sq)], fill=rgb('f3e3a2'), outline=OUT, ow=ow)
    # body
    pts = fur_pts(0, -0.32 * sq, 0.33 * (2 - sq), 0.31 * sq, 34, 0.055, 11, 0, 0.01 * math.sin(t * 3))
    pen.poly(pts, fill=MP_S)
    pen.poly(fur_pts(-0.03, -0.35 * sq, 0.29 * (2 - sq), 0.27 * sq, 34, 0.04, 12), fill=MP)
    pen.poly(pts, outline=OUT, ow=ow)
    pen.poly(fur_pts(0, -0.2 * sq, 0.18, 0.12, 20, 0.05, 13), fill=MP_B)
    # tuft
    pen.poly([(-0.05, -0.6 * sq), (0.0, -0.7 * sq), (0.02, -0.6 * sq), (0.07, -0.68 * sq), (0.06, -0.58 * sq)], fill=MP, outline=OUT, ow=ow * 0.8)
    # eyes: enormous & glowing
    for i, (ex, ey) in enumerate(EYE_POS):
        ey *= sq
        if blink:
            pen.line([(ex - 0.1, ey), (ex + 0.1, ey + 0.01)], OUT, ow * 2)
            continue
        pen.poly(ell_pts(ex, ey, 0.115, 0.135, 0, 0.01, 20 + i), fill=rgb('f2ffd1'), outline=OUT, ow=ow)
        lx, ly = look
        pen.poly(ell_pts(ex + lx, ey + 0.01 + ly, 0.085, 0.1, 0, 0.01, 22 + i), fill=rgb('b8f53a'))
        pen.poly(ell_pts(ex + lx, ey + 0.015 + ly, 0.045, 0.065 if expr not in ('roar', 'determined') else 0.075, 0, 0.01, 24 + i), fill=rgb('20122e'))
        pen.circle(ex + lx - 0.035, ey - 0.04 + ly, 0.03, rgb('ffffff'))
        pen.circle(ex + lx + 0.03, ey + 0.05 + ly, 0.013, rgb('ffffff'))
        if expr in ('determined', 'roar'):
            side = -1 if ex < 0 else 1
            pen.poly([(ex - 0.12, ey - 0.142), (ex + 0.12, ey - 0.142), (ex + 0.12, ey - 0.05 + (0.04 if side < 0 else -0.04)), (ex - 0.12, ey - 0.05 + (-0.04 if side < 0 else 0.04))], fill=MP)
            pen.line([(ex - 0.13, ey - 0.06 + (-0.035 if side < 0 else 0.035)), (ex + 0.13, ey - 0.06 + (0.035 if side < 0 else -0.035))], OUT, ow * 2.2)
        if expr in ('cry', 'scared'):
            side = -1 if ex < 0 else 1
            pen.line([(ex - 0.1, ey - 0.15 - (0.04 if side > 0 else 0)), (ex + 0.1, ey - 0.15 - (0.04 if side < 0 else 0))], OUT, ow * 1.6)
    # mouth
    my = -0.2 * sq
    if expr == 'roar':
        pts = [(0.2 * math.cos(a), my - 0.02 + 0.16 * math.sin(a)) for a in np.linspace(0, math.pi, 20)] + [(0.2 * math.cos(a), my - 0.02 + 0.02 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 10)]
        pen.poly(pts, fill=rgb('5b1530'), outline=OUT, ow=ow)
        pen.poly(ell_pts(0, my + 0.1, 0.1, 0.04, 0, 0, 5), fill=rgb('e0577a'))
        for k in range(5):
            x = -0.15 + k * 0.075
            pen.poly([(x - 0.025, my - 0.02), (x + 0.025, my - 0.02), (x, my + 0.04)], fill=rgb('ffffff'))
        for k in range(2):
            x = -0.08 + k * 0.16
            pen.poly([(x - 0.025, my + 0.14), (x + 0.025, my + 0.14), (x, my + 0.09)], fill=rgb('ffffff'))
    elif expr == 'cry' or expr == 'scared':
        mouth(pen, 0, my + 0.03, 0.07, 'wobble', ow)
    elif expr in ('smile', 'happy'):
        pts = [(0.09 * math.cos(a), my + 0.0 + 0.06 * math.sin(a)) for a in np.linspace(0.1, math.pi - 0.1, 14)]
        pen.line(pts, OUT, ow * 1.5)
        pen.poly([(0.035, my + 0.045), (0.06, my + 0.04), (0.05, my + 0.09)], fill=rgb('ffffff'), outline=OUT, ow=ow * 0.5)
    elif expr == 'determined':
        pen.line([(-0.08, my + 0.04), (0.08, my + 0.03)], OUT, ow * 1.6)
        pen.poly([(0.035, my + 0.04), (0.06, my + 0.035), (0.05, my + 0.08)], fill=rgb('ffffff'))
    else:
        mouth(pen, 0, my + 0.02, 0.05, 'o', ow)
    if expr in ('smile', 'happy'):
        pen.poly(ell_pts(-0.23, -0.3 * sq, 0.05, 0.03, 0, 0, 30), fill=rgb('c78ee8'))
        pen.poly(ell_pts(0.23, -0.3 * sq, 0.05, 0.03, 0, 0, 31), fill=rgb('c78ee8'))
    if tear:
        tears(pen, -0.17, -0.36 * sq, 0.045, t)
        tears(pen, 0.17, -0.36 * sq, 0.045, t + 0.5)
    if pose == 'hug':
        arm(-1, 'hug'); arm(1, 'hug')
    out = finish_sprite(img, s, facing, wu, hu)
    eyes = [(ex * s * facing, ey * sq * s) for ex, ey in EYE_POS]
    return out, eyes


# ------------------------------------------------------------------ sets
def bedroom(day=False):
    img = gradient(BW * SS, BH * SS, [(0, rgb('a99bd0')), (0.7, rgb('b9acdc')), (1, rgb('b9acdc'))])
    p = Pen(img, SS)
    # wallpaper stars & moons
    rng = np.random.RandomState(3)
    for i in range(70):
        x, y = rng.uniform(0, BW), rng.uniform(0, 1500)
        sparkle(p, x, y, rng.uniform(7, 13), rgb('cfc4ec'))
    # floor
    p.poly([(0, 1520), (BW, 1520), (BW, BH), (0, BH)], fill=rgb('b77b4d'))
    for k in range(12):
        y = 1520 + (k ** 1.55) * 9
        p.line([(0, y), (BW, y)], rgb('9a643c'), 3)
    for k in range(30):
        y0 = 1520 + (rng.randint(0, 11) ** 1.55) * 9
        x0 = rng.uniform(0, BW)
        p.line([(x0, y0), (x0, y0 + 14 + y0 * 0.01)], rgb('9a643c'), 2)
    p.poly([(0, 1490), (BW, 1490), (BW, 1525), (0, 1525)], fill=rgb('f1e8f7'))
    p.line([(0, 1525), (BW, 1525)], OUT, 3)
    # rug
    p.poly(ell_pts(560, 1830, 330, 95, 0, 0.02, 4), fill=rgb('5fb3a8'), outline=OUT, ow=3)
    p.poly(ell_pts(560, 1830, 260, 70, 0, 0.02, 5), fill=rgb('84cfc1'))
    p.poly(ell_pts(560, 1830, 170, 42, 0, 0.02, 6), fill=rgb('f2d36b'))
    # window
    wx0, wy0, wx1, wy1 = 560, 330, 960, 830
    if day:
        sky = gradient(int((wx1 - wx0) * SS), int((wy1 - wy0) * SS), [(0, rgb('8fd0ff')), (1, rgb('ffe6b8'))])
        img.paste(sky, (int(wx0 * SS), int(wy0 * SS)))
        p.circle(860, 450, 55, rgb('fff1a8'))
        for (cx, cy) in [(650, 520), (720, 505)]:
            p.circle(cx, cy, 35, rgb('ffffff'))
    else:
        sky = gradient(int((wx1 - wx0) * SS), int((wy1 - wy0) * SS), [(0, rgb('0b1236')), (1, rgb('2c2f6e'))])
        img.paste(sky, (int(wx0 * SS), int(wy0 * SS)))
        p.circle(850, 450, 55, rgb('fff6dc'))
        p.circle(872, 435, 50, rgb('0f1640'))
        for k in range(25):
            p.circle(rng.uniform(wx0 + 10, wx1 - 10), rng.uniform(wy0 + 10, wy1 - 10), rng.uniform(1.5, 3), rgb('fff8e6'))
    p.poly([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)], outline=rgb('f4eefb'), ow=22)
    p.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], rgb('f4eefb'), 12)
    p.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], rgb('f4eefb'), 12)
    p.poly([(wx0 - 20, wy0 - 20), (wx1 + 20, wy0 - 20), (wx1 + 20, wy1 + 20), (wx0 - 20, wy1 + 20)], outline=OUT, ow=3)
    # curtains
    for side, x in ((-1, wx0 - 40), (1, wx1 + 40)):
        pts = [(x - 60, wy0 - 60), (x + 60, wy0 - 60)] + [(x + 60 * side * -0.2 + 50 + 12 * math.sin(k), wy0 + k * 60) for k in range(12)] + [(x - 60 + 10 * math.sin(k), wy0 + (11 - k) * 60) for k in range(12)]
        pts = [(x - 55, wy0 - 60), (x + 55, wy0 - 60), (x + 70, wy1 + 150), (x - 70, wy1 + 150)]
        p.poly(pts, fill=rgb('e96f8e'), outline=OUT, ow=3)
        for k in range(3):
            p.line([(x - 30 + k * 30, wy0 - 50), (x - 38 + k * 38, wy1 + 140)], rgb('c9506f'), 4)
    p.line([(wx0 - 140, wy0 - 60), (wx1 + 140, wy0 - 60)], rgb('8a5a3a'), 12)
    # closet (frame + dark inside; the door itself is drawn per-frame)
    p.poly([(30, 620), (430, 620), (430, 1530), (30, 1530)], fill=rgb('2a1630'), outline=OUT, ow=4)
    p.poly([(22, 600), (438, 600), (438, 625), (22, 625)], fill=rgb('f1e8f7'), outline=OUT, ow=3)
    p.line([(60, 700), (400, 700)], rgb('5b4a5e'), 6)
    # bed
    p.poly([(1090, 880), (1240, 880), (1240, 1600), (1090, 1600)], fill=rgb('8a5a3a'), outline=OUT, ow=4)
    p.poly(ell_pts(1165, 900, 90, 50, 0, 0.02, 8), fill=rgb('8a5a3a'), outline=OUT, ow=4)
    p.poly([(530, 1440), (1100, 1440), (1100, 1580), (530, 1580)], fill=rgb('140a1c'))
    for x in (545, 1080):
        p.poly([(x - 18, 1430), (x + 18, 1430), (x + 18, 1600), (x - 18, 1600)], fill=rgb('8a5a3a'), outline=OUT, ow=3)
    p.poly([(520, 1270), (1100, 1270), (1100, 1450), (520, 1450)], fill=rgb('f6f1fb'), outline=OUT, ow=4)
    # teddy bear on the floor near the bed
    tb = (330, 1660)
    blob(p, tb[0], tb[1] - 40, 46, 50, rgb('c88a52'), ow=3, seed=31)
    blob(p, tb[0], tb[1] - 110, 40, 36, rgb('c88a52'), ow=3, seed=32)
    for sx in (-1, 1):
        blob(p, tb[0] + sx * 30, tb[1] - 140, 14, 14, rgb('c88a52'), ow=3, seed=33 + sx)
    p.circle(tb[0] - 13, tb[1] - 115, 5, OUT); p.circle(tb[0] + 13, tb[1] - 115, 5, OUT)
    blob(p, tb[0], tb[1] - 100, 14, 10, rgb('f0d0a8'), ow=2, seed=36)
    out = img.resize((BW, BH), Image.LANCZOS).convert('RGB')
    return out


def blanket(pen, t=0.0, lift=0.0):
    """Quilt over the bed, drawn per frame so it can cover Lily's legs."""
    wob = 6 * math.sin(t * 2)
    pts = [(500, 1260 - lift), (760, 1235 - lift + wob), (1100, 1250 - lift), (1110, 1470), (980, 1490), (760, 1478), (520, 1490), (495, 1460)]
    pen.poly(pts, fill=rgb('e98aa8'), outline=OUT, ow=4)
    for k in range(1, 5):
        x = 500 + k * 120
        pen.line([(x, 1262 - lift), (x - 5, 1480)], rgb('d36d8e'), 4)
    pen.line([(510, 1360), (1105, 1355)], rgb('d36d8e'), 4)
    for k in range(5):
        x = 560 + k * 120
        pen.circle(x, 1310 - lift, 9, rgb('ffe27a'))
        pen.circle(x + 60, 1420, 9, rgb('ffe27a'))


def pillow(pen, handprint=0.0):
    pen.poly(ell_pts(1000, 1225, 120, 50, -0.05, 0.03, 9), fill=rgb('ffffff'), outline=OUT, ow=4)
    pen.poly(ell_pts(1000, 1235, 100, 30, -0.05, 0.03, 10), fill=rgb('eee8f8'))
    if handprint > 0:
        a = int(235 * handprint)
        c = (141, 92, 224, a)
        cx, cy = 1010, 1218
        pen.poly(ell_pts(cx, cy + 6, 20, 17, 0, 0.08, 1), fill=c)
        for k, ang in enumerate((-0.6, 0.0, 0.6)):
            fx, fy = cx + math.sin(ang) * 26, cy - math.cos(ang) * 24
            pen.poly(ell_pts(fx, fy, 7, 11, ang, 0.05, k), fill=c)


def closet_door(pen, f):
    """f = 0 closed .. 1 wide open. Hinge on the left."""
    x0, y0, x1, y1 = 40, 630, 420, 1525
    w = (x1 - x0) * math.cos(f * 1.25)
    skew = 60 * math.sin(f * 1.25)
    pts = [(x0, y0), (x0 + w, y0 - skew * 0.3), (x0 + w, y1 + skew * 0.3), (x0, y1)]
    pen.poly(pts, fill=rgb('f1e1c8'), outline=OUT, ow=4)
    if w > 60:
        for (yy0, yy1) in ((y0 + 50, y0 + 400), (y0 + 470, y1 - 60)):
            pen.poly([(x0 + w * 0.15, yy0), (x0 + w * 0.85, yy0 - skew * 0.1), (x0 + w * 0.85, yy1 + skew * 0.1), (x0 + w * 0.15, yy1)], outline=rgb('cdb89a'), ow=6)
        pen.circle(x0 + w * 0.88, (y0 + y1) / 2, 13, rgb('e3b341'))


def underbed():
    img = gradient(BW * SS, BH * SS, [(0, rgb('3a2236')), (0.5, rgb('4c2f3e')), (1, rgb('8a5a3a'))])
    p = Pen(img, SS)
    # bed underside (slats) at top
    p.poly([(0, 0), (BW, 0), (BW, 900), (0, 900)], fill=rgb('5a3a2c'))
    for k in range(9):
        y = 80 + k * 95
        p.poly([(0, y), (BW, y), (BW, y + 55), (0, y + 55)], fill=rgb('7a5038'), outline=OUT, ow=3)
    p.poly([(0, 880), (BW, 880), (BW, 940), (0, 940)], fill=rgb('6b4430'), outline=OUT, ow=4)
    # back wall / baseboard
    p.poly([(0, 940), (BW, 940), (BW, 1330), (0, 1330)], fill=rgb('5c4b72'))
    p.poly([(0, 1260), (BW, 1260), (BW, 1330), (0, 1330)], fill=rgb('d8cde6'), outline=OUT, ow=3)
    # floor planks in perspective
    p.poly([(0, 1330), (BW, 1330), (BW, BH), (0, BH)], fill=rgb('b77b4d'))
    vp = (605, 1000)
    for k in range(-10, 11):
        xb = 605 + k * 160
        p.line([(605 + k * 40, 1330), (xb, BH)], rgb('9a643c'), 3)
    for k in range(10):
        y = 1330 + (k ** 1.7) * 9
        p.line([(0, y), (BW, y)], rgb('a26b42'), 2)
    # forgotten things: sock, block, ball, dust bunnies
    p.poly(ell_pts(200, 1700, 70, 25, -0.3, 0.05, 1), fill=rgb('e0f0ff'), outline=OUT, ow=3)
    p.poly(ell_pts(150, 1680, 30, 40, 0.3, 0.05, 2), fill=rgb('e0f0ff'), outline=OUT, ow=3)
    p.line([(170, 1660), (240, 1690)], rgb('7fb2e0'), 8)
    p.poly([(930, 1560), (1030, 1545), (1045, 1640), (945, 1655)], fill=rgb('f2c14e'), outline=OUT, ow=3)
    p.poly([(1030, 1545), (1060, 1525), (1075, 1620), (1045, 1640)], fill=rgb('d69e2a'), outline=OUT, ow=3)
    p.circle(400, 1420, 45, rgb('e8505b'))
    p.line([(370, 1400), (430, 1440)], rgb('ffffff'), 8)
    for (x, y) in [(800, 1400), (120, 1450), (1100, 1450)]:
        p.poly(ell_pts(x, y, 40, 22, 0, 0.15, int(x)), fill=rgb('bdb3c4'))
    return img.resize((BW, BH), Image.LANCZOS).convert('RGB')


def shadow_creature(ov_pen, t, cx, cy, scale=1.0, alpha=1.0, dissolve=0.0, seed=0):
    """Smoky dark creature with glowing red eyes, drawn onto an RGBA overlay."""
    rng = np.random.RandomState(seed)
    a = int(235 * alpha)
    for k in range(26):
        ang = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.1, 0.9) * 220 * scale
        x = cx + math.cos(ang) * rr * 0.8 + 18 * math.sin(t * 2 + k)
        y = cy + math.sin(ang) * rr * 1.3 + 14 * math.cos(t * 1.7 + k) - dissolve * rng.uniform(100, 600)
        r = rng.uniform(70, 150) * scale * (1 - dissolve * 0.8)
        ov_pen.poly(ell_pts(x, y, r, r * 1.1, 0, 0.12, k), fill=(14, 6, 24, int(a * (1 - dissolve) * rng.uniform(0.7, 1))))
    for k in range(6):  # tendrils
        base = (cx + (k - 2.5) * 60 * scale, cy + 160 * scale)
        pts = [base]
        for j in range(1, 8):
            pts.append((base[0] + (k - 2.5) * 30 * j * scale * 0.4 + 25 * math.sin(t * 3 + j + k), base[1] + j * 45 * scale))
        ov_pen.line(pts, (14, 6, 24, int(a * (1 - dissolve))), 36 * scale * (1 - dissolve))
