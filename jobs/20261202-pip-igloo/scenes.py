"""Pip and the Snow House - scenes, lighting and compositor (job 20261202-pip-igloo)."""
import json, math, functools, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/claude/shorts-studio/studio')
from art import Pen, ell_pts, blob, limb, eye, brows, tears, mouth, sprite_canvas, finish_sprite, rgb, OUT, SS, gradient, sparkle, heart_pts

FPS = 30
W, H = 1080, 1920
BW, BH = 1210, 2150
D = os.path.dirname(os.path.abspath(__file__))
FONTS = '/home/claude/shorts-studio/assets/fonts/'
FONT_CAP, FONT_TITLE = FONTS + 'fredoka-latin-600-normal.ttf', FONTS + 'baloo-2-latin-700-normal.ttf'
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


# ------------------------------------------------------------------ penguin
NAVY, NAVY_S = rgb('2c3a5e'), rgb('1d2742')
BELLY = rgb('f6f8fc')
BEAK, BEAK_S = rgb('f5a623'), rgb('d9821a')
HAT, HAT_S = rgb('3a8fe0'), rgb('2a6fb8')


def penguin(s, t=0.0, facing=1, expr='happy', hat=False, flap=0.0, hop=0.0, block=False, lean=0.0, shiver=0.0, snowcap=0.0, tint=0, blink=False, wu=1.8, hu=1.6):
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.016
    by = -abs(hop) * 0.12
    sx = shiver * 0.02 * math.sin(t * 55)
    body_c = [NAVY, rgb('34406a'), rgb('25304f')][tint % 3]
    pen.poly(ell_pts(0, 0, 0.32, 0.05, 0, 0, 1), fill=(30, 40, 90, 70))
    for fx in (-0.12, 0.12):
        blob(pen, fx + 0.03, -0.03, 0.1, 0.045, BEAK, ow=ow, shade=BEAK_S, seed=int(fx * 50) + 9)
    # flippers (behind body when down)
    fa = -0.3 - flap * 1.6
    if not block:
        for side in (-1, 1):
            blob(pen, side * 0.33 + sx, -0.47 + by, 0.07, 0.2, body_c, ang=side * (0.35 + flap * 1.2) + 0.1 * math.sin(t * 9) * flap, ow=ow, seed=20 + side)
    # body + belly
    blob(pen, sx + lean * 0.3, -0.42 + by, 0.31, 0.38, body_c, ang=lean * 0.4, ow=ow, shade=NAVY_S, seed=2, jit=0.02)
    pen.poly(ell_pts(sx + 0.03 + lean * 0.3, -0.36 + by, 0.21, 0.29, lean * 0.4, 0.02, 3), fill=BELLY)
    # head
    hx, hy = sx + lean * 0.55, -0.88 + by
    blob(pen, hx, hy, 0.26, 0.23, body_c, ow=ow, shade=NAVY_S, seed=4, jit=0.02)
    for side in (-1, 1):
        pen.poly(ell_pts(hx + side * 0.09 + 0.02, hy + 0.02, 0.1, 0.12, 0, 0.03, 5 + side), fill=BELLY)
    pen.poly(ell_pts(hx + 0.02, hy + 0.1, 0.15, 0.08, 0, 0.03, 7), fill=BELLY)
    em = 'blink' if blink else {'happy': 'open', 'laugh': 'happy', 'smug': 'open', 'scared': 'teary', 'surprised': 'open', 'joy': 'happy', 'determined': 'open', 'sad': 'teary', 'worried': 'teary'}[expr]
    eye(pen, hx - 0.075, hy - 0.01, 0.06, 0.075, em, (0.012 * facing, 0), ow)
    eye(pen, hx + 0.115, hy - 0.01, 0.06, 0.075, em, (0.012 * facing, 0), ow)
    bk = {'smug': 'determined', 'scared': 'worried', 'surprised': 'surprised', 'determined': 'determined', 'sad': 'sad', 'worried': 'worried'}.get(expr)
    brows(pen, hx - 0.075, hx + 0.115, hy - 0.11, 0.055, bk, ow)
    pen.poly(ell_pts(hx - 0.13, hy + 0.08, 0.04, 0.025, 0, 0, 8), fill=rgb('f7a8b8'))
    pen.poly(ell_pts(hx + 0.18, hy + 0.08, 0.04, 0.025, 0, 0, 9), fill=rgb('f7a8b8'))
    # beak (upper + lower; lower opens for laugh/talk)
    open_ = {'laugh': 0.6, 'surprised': 0.5, 'joy': 0.45, 'scared': 0.25}.get(expr, 0.05)
    open_ += 0.25 * abs(math.sin(t * 12)) * (expr == 'laugh')
    bx, byk = hx + 0.03, hy + 0.06
    pen.poly([(bx - 0.06, byk - 0.015), (bx + 0.09 * facing + 0.0, byk + 0.01), (bx + 0.06, byk + 0.03)] if facing > 0 else [(bx + 0.06, byk - 0.015), (bx - 0.09, byk + 0.01), (bx - 0.06, byk + 0.03)], fill=BEAK, outline=OUT, ow=ow * 0.8)
    if open_ > 0.12:
        pen.poly(ell_pts(bx, byk + 0.035 + open_ * 0.03, 0.05, 0.02 + open_ * 0.035, 0, 0, 10), fill=rgb('7a2a3a'), outline=OUT, ow=ow * 0.7)
    pen.poly(ell_pts(bx, byk + 0.04 + open_ * 0.07, 0.055, 0.018, 0, 0, 11), fill=BEAK_S, outline=OUT, ow=ow * 0.7)
    if expr in ('scared', 'sad'):
        tears(pen, hx - 0.09, hy + 0.05, 0.035, t)
    if hat:
        blob(pen, hx, hy - 0.16, 0.25, 0.13, HAT, ow=ow, shade=HAT_S, seed=12)
        pen.poly([(hx - 0.25, hy - 0.11), (hx + 0.25, hy - 0.11), (hx + 0.24, hy - 0.06), (hx - 0.24, hy - 0.06)], fill=rgb('f2f6fb'), outline=OUT, ow=ow)
        blob(pen, hx + 0.02 + 0.02 * math.sin(t * 4), hy - 0.31, 0.07, 0.07, rgb('ffffff'), ow=ow, seed=13, jit=0.08)
        for k in range(4):
            pen.line([(hx - 0.18 + k * 0.12, hy - 0.2), (hx - 0.16 + k * 0.12, hy - 0.12)], HAT_S, 0.012, caps=False)
    if snowcap > 0:
        pen.poly(ell_pts(hx, hy - 0.2 * (0.7 if not hat else 1.2), 0.2 * snowcap, 0.07 * snowcap, 0, 0.12, 14), fill=rgb('ffffff'))
    if block:
        bxx, byy = sx + lean * 0.3 + 0.02, -0.42 + by
        pen.poly([(bxx - 0.2, byy - 0.13), (bxx + 0.2, byy - 0.15), (bxx + 0.21, byy + 0.1), (bxx - 0.19, byy + 0.12)], fill=rgb('e8f3fc'), outline=OUT, ow=ow)
        pen.line([(bxx - 0.17, byy - 0.08), (bxx + 0.17, byy - 0.1)], rgb('ffffff'), 0.02)
        for side in (-1, 1):
            blob(pen, bxx + side * 0.21, byy - 0.0, 0.06, 0.13, body_c, ang=side * -0.4, ow=ow, seed=30 + side)
    return finish_sprite(img, s, facing, wu, hu)


# ------------------------------------------------------------------ sets
ICE, ICE_S, ICE_D = rgb('eef6fd'), rgb('cfe3f3'), rgb('a9c9e6')


def igloo(pen, cx, base, r, progress=1.0, door=1.0, glow=0.0):
    """Snow-block dome; progress 0..1 reveals rows of blocks from the bottom."""
    rows = 7
    shown = progress * rows
    for i in range(rows):
        if i >= shown:
            break
        frac = min(1.0, shown - i)
        a0, a1 = math.pi / 2 * i / rows, math.pi / 2 * (i + 1) / rows
        y0, y1 = base - r * math.sin(a0), base - r * math.sin(a1)
        w0, w1 = r * math.cos(a0), r * math.cos(a1)
        nb = max(2, int(8 * math.cos(a0)))
        for k in range(nb):
            if k / nb > frac:
                break
            u0, u1 = k / nb, (k + 1) / nb
            xa0, xb0 = cx - w0 + 2 * w0 * u0, cx - w0 + 2 * w0 * u1
            xa1, xb1 = cx - w1 + 2 * w1 * u0, cx - w1 + 2 * w1 * u1
            off = 0.5 * (i % 2) / nb
            col = [ICE, rgb('f6fbff'), rgb('e3eff9')][(i + k) % 3]
            pen.poly([(xa0, y0), (xb0, y0), (xb1, y1), (xa1, y1)], fill=col, outline=rgb('9fbfdd'), ow=3)
    if progress >= 0.999:
        pen.circle(cx, base - r, r * 0.06, ICE)
    if door > 0 and progress > 0.3:
        dw, dh = r * 0.32, r * 0.42 * min(1, progress / 0.5)
        pts = [(cx - dw, base)] + [(cx + dw * math.cos(a), base - dh - dw * 0.6 * math.sin(a) + dw * 0.6) for a in np.linspace(math.pi, 0, 16)] + [(cx + dw, base)]
        c = tuple(int(lerp(a, b, glow)) for a, b in zip((30, 50, 90), (255, 190, 90))) + (255,)
        pen.poly(pts, fill=c, outline=OUT, ow=3)
    pen.poly(ell_pts(cx, base + 6, r * 1.05, 18, 0, 0.05, 3), fill=ICE_S)


def polar(kind):
    if kind == 'day':
        stops = [(0, rgb('7fc4f2')), (0.42, rgb('bfe3fb')), (0.56, rgb('ffe2ec')), (1, rgb('ffe2ec'))]
    elif kind == 'dusk':
        stops = [(0, rgb('1a2152')), (0.42, rgb('3f4a8c')), (0.56, rgb('8a7aa8')), (1, rgb('8a7aa8'))]
    elif kind == 'storm':
        stops = [(0, rgb('39425f')), (0.45, rgb('6a7391')), (0.56, rgb('9aa2bb')), (1, rgb('9aa2bb'))]
    else:  # morning
        stops = [(0, rgb('8fd0ff')), (0.42, rgb('d4ecff')), (0.56, rgb('fff1d6')), (1, rgb('fff1d6'))]
    img = gradient(BW * SS, BH * SS, stops)
    p = Pen(img, SS)
    glow = Image.new('RGB', (BW, BH), (0, 0, 0)); g = Pen(glow, 1)
    if kind in ('day', 'morning'):
        sx, sy = (900, 520) if kind == 'day' else (300, 640)
        p.circle(sx, sy, 90, rgb('fff8d6')); g.circle(sx, sy, 260, rgb('a08a50'))
        for i, (x, y, w) in enumerate([(200, 380, 160), (650, 300, 120), (1050, 260, 140)]):
            for k in range(4):
                p.circle(x + (k - 1.5) * w * 0.35, y + (k % 2) * 12, w * 0.32, rgb('ffffff'))
    elif kind == 'dusk':
        rng = np.random.RandomState(2)
        for _ in range(90):
            p.circle(rng.uniform(0, BW), rng.uniform(0, 900), rng.uniform(1.2, 2.6), rgb('fff6dc'))
        for i, (x, y, w) in enumerate([(250, 520, 380), (850, 600, 420), (550, 700, 500)]):
            p.poly(ell_pts(x, y, w, 70, 0, 0.12, i), fill=rgb('2a3060'))
    # icebergs
    for i, (x, h, w) in enumerate([(130, 260, 190), (480, 180, 150), (860, 330, 230), (1150, 210, 160)]):
        top = 1250 - h
        col = ICE if kind in ('day', 'morning') else (rgb('9aa6c8') if kind == 'storm' else rgb('7f8ab8'))
        p.poly([(x - w, 1260), (x - w * 0.6, top + h * 0.3), (x - w * 0.1, top), (x + w * 0.4, top + h * 0.2), (x + w, 1260)], fill=col, outline=OUT, ow=3)
        p.poly([(x - w * 0.1, top), (x + w * 0.4, top + h * 0.2), (x + w, 1260), (x + w * 0.2, 1260)], fill=ICE_S if kind in ('day', 'morning') else rgb('6e78a3'))
    sea = rgb('3f7fc0') if kind in ('day', 'morning') else (rgb('3a4a74') if kind == 'storm' else rgb('263266'))
    p.poly([(0, 1250), (BW, 1250), (BW, 1330), (0, 1330)], fill=sea)
    for k in range(10):
        p.line([(80 + k * 120, 1285 + (k % 3) * 12), (140 + k * 120, 1285 + (k % 3) * 12)], rgb('ffffff') if kind in ('day', 'morning') else rgb('6a7ab0'), 3)
    icec = ICE if kind in ('day', 'morning') else (rgb('c9d2e6') if kind == 'storm' else rgb('9fa9d0'))
    p.poly([(x, 1325 + 18 * math.sin(x / 150)) for x in np.linspace(-20, BW + 20, 40)] + [(BW + 20, BH + 20), (-20, BH + 20)], fill=icec, outline=OUT, ow=3)
    rng = np.random.RandomState(5)
    for _ in range(16):
        x, y = rng.uniform(0, BW), rng.uniform(1420, BH)
        p.poly(ell_pts(x, y, rng.uniform(80, 220), rng.uniform(12, 28), 0, 0.05, int(x)), fill=ICE_S if kind in ('day', 'morning') else rgb('8f9ac2'))
    for _ in range(40):
        x, y = rng.uniform(0, BW), rng.uniform(1400, BH)
        sparkle(p, x, y, rng.uniform(4, 9), rgb('ffffff'))
    base = img.resize((BW, BH), Image.LANCZOS)
    g = glow.filter(ImageFilter.GaussianBlur(40))
    a = np.asarray(base.convert('RGB')).astype(np.float32); gg = np.asarray(g).astype(np.float32)
    a = 255 - (255 - a) * (1 - gg / 255)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def interior():
    img = gradient(BW * SS, BH * SS, [(0, rgb('9fc1df')), (1, rgb('dfeaf6'))])
    p = Pen(img, SS)
    for i in range(9):  # curved block rows of the dome interior
        y = 200 + i * 170
        for k in range(8):
            x0 = -60 + k * 170 + (i % 2) * 85
            p.poly([(x0, y), (x0 + 165, y + 8 * math.sin(k)), (x0 + 165, y + 165), (x0, y + 165)], fill=[rgb('cfe2f3'), rgb('dbeaf7'), rgb('c4daee')][(i + k) % 3], outline=rgb('9fbfdd'), ow=3)
    p.poly([(0, 1650), (BW, 1650), (BW, BH), (0, BH)], fill=rgb('e8f1fa'))
    p.poly(ell_pts(605, 1780, 520, 110, 0, 0.04, 1), fill=rgb('d6704a'), outline=OUT, ow=3)   # rug
    p.poly(ell_pts(605, 1780, 400, 75, 0, 0.04, 2), fill=rgb('f0a050'))
    # oil lamp
    p.poly([(560, 1700), (650, 1700), (640, 1640), (570, 1640)], fill=rgb('8a5a3a'), outline=OUT, ow=3)
    p.poly(ell_pts(605, 1615, 22, 38, 0, 0.1, 3), fill=rgb('ffd36b'))
    # doorway (storm outside)
    pts = [(950, 1650)] + [(1080 + 130 * math.cos(a), 1450 - 200 * math.sin(a)) for a in np.linspace(math.pi, 0, 20)] + [(1210, 1650)]
    p.poly(pts, fill=rgb('4a5470'), outline=OUT, ow=4)
    return img.resize((BW, BH), Image.LANCZOS).convert('RGB')


@functools.lru_cache(None)
def BG(key):
    return {'day': lambda: polar('day'), 'dusk': lambda: polar('dusk'), 'storm': lambda: polar('storm'), 'morning': lambda: polar('morning'), 'inside': interior}[key]()


def put(canvas, sp, x, y):
    img, ax, ay = sp
    px, py = int(round(x - ax)), int(round(y - ay))
    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(canvas.width, px + img.width), min(canvas.height, py + img.height)
    if x1 > x0 and y1 > y0:
        canvas.alpha_composite(img.crop((x0 - px, y0 - py, x1 - px, y1 - py)), (x0, y0))


def ov(c, fn):
    o = Image.new('RGBA', c.size, (0, 0, 0, 0))
    fn(Pen(o, 1))
    c.alpha_composite(o)


# ------------------------------------------------------------------ lighting
LS = 4
lw, lh = BW // LS, BH // LS
GY, GX = (np.mgrid[0:lh, 0:lw].astype(np.float32) + 0.5) * LS
C_WARM = np.array([1.0, 0.72, 0.38], np.float32)
C_SUN = np.array([1.0, 0.95, 0.8], np.float32)
C_MOON = np.array([0.6, 0.68, 1.0], np.float32)


def field(lights, base):
    L = np.zeros((lh, lw, 3), np.float32) + np.array(base, np.float32)
    for (_, x, y, r, I, col) in lights:
        L += np.exp(-((GX - x) ** 2 + (GY - y) ** 2) / (r * r))[..., None] * (I * col)
    return L


def upscale(L):
    return np.stack([np.asarray(Image.fromarray(L[..., k]).resize((BW, BH), Image.BILINEAR)) for k in range(3)], -1)


def apply_light(c, amb, lights, glows):
    arr = np.asarray(c.convert('RGB')).astype(np.float32)
    if amb != (1, 1, 1) or lights:
        arr *= upscale(field(lights, amb))
    if glows:
        E = upscale(field([('pt',) + g for g in glows], (0, 0, 0)))
        arr = 255 - (255 - np.clip(arr, 0, 255)) * np.clip(1 - E, 0, 1)
    return np.clip(arr, 0, 255)


# ------------------------------------------------------------------ snow / wind
rng = np.random.RandomState(77)
NP = 800
SNOW = dict(x=rng.uniform(0, W, NP), y=rng.uniform(0, H, NP), d=rng.uniform(0.25, 1.0, NP) ** 1.6, ph=rng.uniform(0, 6.28, NP))


def draw_snow(ov_img, T, density, wind, speed, streak=False):
    d = ImageDraw.Draw(ov_img)
    n = int(NP * density)
    Dd = SNOW['d'][:n]
    ys = (SNOW['y'][:n] + T * speed * (0.35 + Dd)) % (H + 60) - 30
    xs = (SNOW['x'][:n] + T * wind * (0.35 + Dd) + 22 * np.sin(T * 0.9 + SNOW['ph'][:n])) % (W + 60) - 30
    for x, y, dd in zip(xs, ys, Dd):
        r = 1.6 + 5 * dd; a = int(110 + 140 * dd)
        if streak:
            d.line([(x, y), (x - wind * 0.035 * (0.35 + dd), y - speed * 0.035 * (0.35 + dd))], fill=(255, 255, 255, a), width=max(2, int(r * 0.9)))
        else:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))


# ------------------------------------------------------------------ scenes
GROUND = 1700
IG = (760, 1560, 300)     # igloo centre x, base y, radius in the day/dusk sets


def laughers(c, t, x0=180, spread=170, s=270, expr='laugh', shiver=0.0, snowcap=0.0, y=GROUND, facing=1):
    for i in range(3):
        put(c, penguin(s * (1.0 + 0.12 * (i % 2)), t + i, facing, expr, flap=0.5 * abs(math.sin(t * 6 + i)) if expr == 'laugh' else 0,
                       hop=abs(math.sin(t * 7 + i)) * 0.4 if expr == 'laugh' else 0, shiver=shiver, snowcap=snowcap, tint=i, blink=blinking(t, i)), x0 + i * spread, y + 10 * (i % 2))


def sc_laugh(c, t, T):
    p = Pen(c, 1)
    igloo(p, *IG, progress=0.12, door=0)
    laughers(c, t, 230, 150, 260)
    put(c, penguin(250, t, -1, 'sad' if t < T * 0.6 else 'determined', hat=True, block=True), 820, GROUND + 40)
    return dict(amb=(1, 1, 1), lights=[], glows=[], snow=(0.15, 20, 60))


def sc_blocks(c, t, T):
    p = Pen(c, 1)
    igloo(p, *IG, progress=0.2, door=0)
    for i in range(3):   # belly-sliding friends
        x = (t * (260 + 60 * i) + i * 380) % 1500 - 200
        img, ax, ay = penguin(200, t, 1, 'joy', tint=i)
        rot = img.rotate(-80, expand=True, resample=Image.BICUBIC)
        put(c, (rot, rot.width / 2, rot.height * 0.7), x, 1470 + i * 40)
    x = lerp(250, 560, ease(t / T))
    put(c, penguin(330, t, 1, 'happy', hat=True, block=True, hop=abs(math.sin(t * 7)) * 0.35), x, GROUND + 60)
    return dict(amb=(1, 1, 1), lights=[], glows=[], snow=(0.12, 20, 60))


def sc_tease(c, t, T):
    p = Pen(c, 1)
    igloo(p, *IG, progress=0.28, door=0)
    put(c, penguin(220, t, -1, 'happy', hat=True, block=True, hop=abs(math.sin(t * 6)) * 0.3), 930, 1600)
    talk = 'laugh' if (LK['tease']['start'] - SCN_START['tease'] < t < LK['tease']['start'] - SCN_START['tease'] + LK['tease']['dur']) else 'smug'
    put(c, penguin(560, t, 1, 'smug' if talk == 'smug' else 'laugh', lean=0.1, flap=0.4), 380, 1900)
    return dict(amb=(1, 1, 1), lights=[], glows=[], snow=(0.1, 20, 60))


def sc_smile(c, t, T):
    p = Pen(c, 1)
    prog = lerp(0.3, 0.4, ease((t - 1.0) / 1.0))
    igloo(p, *IG, progress=prog, door=0)
    put(c, penguin(600, t, 1, 'happy' if t > 0.4 else 'determined', hat=True, block=t < 1.0, blink=blinking(t, 2)), 420, 1950)
    if t > 1.0:
        ov(c, lambda pp: [sparkle(pp, 620 + 120 * math.cos(k * 2.1 + t * 3), 1350 + 70 * math.sin(k * 2.1 + t * 3), 18, (255, 245, 190, 220)) for k in range(3)])
    return dict(amb=(1, 1, 1), lights=[], glows=[], snow=(0.1, 20, 60))


def sc_grow(c, t, T):
    p = Pen(c, 1)
    u = ease(t / T)
    igloo(p, *IG, progress=lerp(0.4, 0.95, u), door=1, glow=0)
    put(c, penguin(300, t, 1, 'joy', hat=True, block=(t * 2) % 1 < 0.5, hop=abs(math.sin(t * 8)) * 0.4), lerp(360, 520, (t * 0.8) % 1), GROUND + 40)
    sun = (lerp(150, 1050, (t * 0.6) % 1), 520 - 200 * math.sin(math.pi * ((t * 0.6) % 1)))
    ov(c, lambda pp: pp.circle(sun[0], sun[1], 70, (255, 240, 170, 200)))
    return dict(amb=(1, 1, 1), lights=[], glows=[], snow=(0.1, 20, 60))


def sc_giggle(c, t, T):
    p = Pen(c, 1)
    igloo(p, *IG, progress=0.97, door=1)
    laughers(c, t, 200, 190, 330, y=GROUND + 120)
    put(c, penguin(210, t, -1, 'happy', hat=True, block=True), 980, 1620)
    return dict(amb=(1, 1, 1), lights=[], glows=[], snow=(0.12, 30, 60))


def sc_dark(c, t, T):
    p = Pen(c, 1)
    igloo(p, *IG, progress=1.0, door=1, glow=0.6)
    laughers(c, t, 150, 160, 270, expr='worried')
    return dict(amb=(0.42, 0.42, 0.62), lights=[('pt', 760, 1470, 160, 0.9, C_WARM)], glows=[(760, 1470, 90, 0.5, C_WARM)], snow=(0.35, 120, 160))


def sc_storm(c, t, T):
    p = Pen(c, 1)
    igloo(p, *IG, progress=1.0, door=1, glow=0.5)
    for i in range(3):
        x = 150 + i * 170 + 60 * math.sin(t * 2 + i) + t * 40
        put(c, penguin(270, t, 1, 'scared', lean=-0.25, shiver=1.0, tint=i, snowcap=min(1, t / 2)), x, GROUND + 20 * i)
    return dict(amb=(0.5, 0.52, 0.62), lights=[('pt', 760, 1470, 140, 0.8, C_WARM)], glows=[(760, 1470, 80, 0.4, C_WARM)], snow=(1.0, 700, 520), streak=True, shake=7)


def sc_shiver(c, t, T):
    laughers(c, t, 260, 280, 480, expr='scared', shiver=1.0, snowcap=1.0, y=GROUND + 220)
    return dict(amb=(0.55, 0.56, 0.68), lights=[], glows=[], snow=(0.9, 560, 420), streak=True, shake=3)


def sc_door(c, t, T):
    p = Pen(c, 1)
    g = ease(t / 0.8)
    igloo(p, 640, 1640, 420, progress=1.0, door=1, glow=g)
    if t > 0.6:
        pop = ease((t - 0.6) / 0.5)
        talk = LK['door_p']['start'] - SCN_START['door']
        expr = 'joy' if t > talk else 'determined'
        put(c, penguin(330, t, -1, expr, hat=True, flap=0.6 if t > talk else 0.2), 640, lerp(1760, 1650, pop))
    laughers(c, t, 70, 120, 230, expr='surprised' if t > 0.8 else 'scared', shiver=0.6, snowcap=1.0, y=GROUND + 160)
    return dict(amb=(0.5, 0.52, 0.65), lights=[('pt', 640, 1530, 330, 0.8 * g, C_WARM)], glows=[(640, 1560, 120, 0.3 * g, C_WARM)], snow=(0.8, 500, 400), streak=True)


def sc_inside(c, t, T):
    for i in range(3):
        u = ease((t - i * 0.6) / 1.4)
        put(c, penguin(300, t, -1, 'surprised' if u < 1 else 'joy', tint=i, snowcap=1 - u), lerp(1100, 380 + i * 170, u), 1780 - 15 * i)
    put(c, penguin(300, t, 1, 'joy', hat=True, flap=0.4), 200, 1800)
    return dict(amb=(0.55, 0.5, 0.48), lights=[('pt', 605, 1610, 600, 1.2, C_WARM)], glows=[(605, 1615, 120, 0.7, C_WARM)], snow=(0.0, 0, 0))


def sc_huddle(c, t, T):
    xs = [300, 470, 640, 810]
    for i, x in enumerate(xs):
        hat = i == 1
        put(c, penguin(330, t, 1 if x < 600 else -1, 'joy' if (t + i) % 2.2 > 0.4 else 'happy', hat=hat, tint=i, blink=blinking(t, i)), x, 1830 + 8 * math.sin(t * 2 + i))
    def hearts(pp):
        for i in range(6):
            ph = (t * 0.45 + i / 6) % 1
            pp.poly(heart_pts(555 + math.sin(i * 2.3 + t) * 260 * (0.4 + ph), 1350 - ph * 520, 24 + 8 * (i % 3)), fill=(255, 110, 150, int(230 * math.sin(math.pi * ph))))
    ov(c, hearts)
    return dict(amb=(0.6, 0.54, 0.5), lights=[('pt', 605, 1610, 650, 1.3, C_WARM)], glows=[(605, 1615, 120, 0.7, C_WARM)], snow=(0.0, 0, 0))


def sc_morning(c, t, T):
    p = Pen(c, 1)
    for (x, base, r, prog) in [(200, 1500, 170, 1.0), (980, 1520, 190, lerp(0.3, 1.0, ease(t / T))), (600, 1600, 260, 1.0)]:
        igloo(p, x, base, r, progress=prog, door=1)
    for i in range(4):
        x = (i * 290 + t * 120 * (1 if i % 2 else -1)) % 1300 - 50
        put(c, penguin(250, t, 1 if i % 2 else -1, 'joy', hat=(i == 0), tint=i, block=True, hop=abs(math.sin(t * 7 + i)) * 0.3), x, GROUND + 80 + 30 * (i % 2))
    return dict(amb=(1, 1, 1), lights=[], glows=[], snow=(0.08, 15, 50))


def sc_moral(c, t, T):
    p = Pen(c, 1)
    for (x, base, r) in [(200, 1500, 170), (980, 1520, 190), (600, 1560, 240), (380, 1440, 120), (840, 1430, 110)]:
        igloo(p, x, base, r, progress=1.0, door=1, glow=0.4)
    put(c, penguin(330, t, 1, 'joy', hat=True, flap=0.6 + 0.4 * math.sin(t * 6)), 560, 1900)
    for i in range(3):
        put(c, penguin(240, t, 1, 'happy', tint=i, blink=blinking(t, i + 3)), 260 + i * 330 + (90 if i == 1 else 0), 1780)
    return dict(amb=(1, 0.97, 0.92), lights=[], glows=[(300, 640, 220, 0.35, C_SUN)], snow=(0.1, 15, 50))


SC = {
    'laugh': (sc_laugh, 'day', ((600, 1250, 1.0), (620, 1250, 1.06))),
    'blocks': (sc_blocks, 'day', ((560, 1230, 1.03), (660, 1250, 1.05))),
    'tease': (sc_tease, 'day', ((560, 1260, 1.06), (520, 1300, 1.12))),
    'smile': (sc_smile, 'day', ((520, 1300, 1.08), (540, 1300, 1.14))),
    'grow': (sc_grow, 'day', ((640, 1220, 1.0), (680, 1220, 1.05))),
    'giggle': (sc_giggle, 'day', ((560, 1280, 1.05), (600, 1280, 1.1))),
    'dark': (sc_dark, 'dusk', ((605, 1100, 1.0), (605, 1250, 1.04))),
    'storm': (sc_storm, 'storm', ((605, 1240, 1.04), (605, 1240, 1.08))),
    'shiver': (sc_shiver, 'storm', ((605, 1350, 1.12), (605, 1380, 1.2))),
    'door': (sc_door, 'storm', ((605, 1300, 1.02), (620, 1330, 1.1))),
    'inside': (sc_inside, 'inside', ((605, 1300, 1.02), (605, 1320, 1.06))),
    'huddle': (sc_huddle, 'inside', ((605, 1350, 1.08), (605, 1370, 1.16))),
    'morning': (sc_morning, 'morning', ((605, 1220, 1.02), (605, 1240, 1.06))),
    'moral': (sc_moral, 'morning', ((605, 1250, 1.1), (605, 1180, 1.0))),
}

order = []
for l in LINES:
    if l['scene'] not in order:
        order.append(l['scene'])
starts = {k: min(l['start'] for l in LINES if l['scene'] == k) for k in order}
SCN = []
for i, k in enumerate(order):
    st = 0.0 if i == 0 else starts[k] - 0.18
    en = (starts[order[i + 1]] - 0.18) if i + 1 < len(order) else TOTAL
    SCN.append(dict(key=k, start=st, end=en))
SCN_START = {s['key']: s['start'] for s in SCN}

CAP_COL = {'N': ((255, 255, 255, 255), (30, 30, 60, 255)), 'P': ((120, 200, 255, 255), (15, 40, 90, 255)), 'G': ((255, 214, 90, 255), (80, 50, 10, 255))}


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
    gc = glow or (10, 10, 40, 150)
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
for _a, _b in zip(CAPS, CAPS[1:]):
    _a['end'] = min(_a['end'], _b['start'] - 0.25)   # never overlap the next caption (fade-out 0.1 + fade-in 0.1)
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.35 * np.clip((((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2) - 0.3, 0, 1)).astype(np.float32)[..., None]
GRAIN = [np.random.RandomState(i).normal(0, 3.0, (H, W, 1)).astype(np.float32) for i in range(4)]
del yy, xx


def render_scene(key, t, Tglob):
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
    fr = img.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert('RGBA')
    dens, wind, spd = L.get('snow', (0, 0, 0))
    if dens > 0:
        o = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        draw_snow(o, Tglob, dens, wind, spd, L.get('streak', False))
        fr.alpha_composite(o)
    return np.asarray(fr.convert('RGB')).astype(np.float32)


def render_frame(i):
    T = i / FPS
    h = 0.18
    parts = [s for s in SCN if (T >= s['start'] - h) and (T < s['end'] + h)]
    if len(parts) == 1 or (len(parts) == 2 and T < h):
        arr = render_scene(parts[0]['key'], T - parts[0]['start'], T)
    else:
        a, b = parts[0], parts[1]
        u = ease((T - (b['start'] - h)) / (2 * h))
        arr = render_scene(a['key'], T - a['start'], T) * (1 - u) + render_scene(b['key'], T - b['start'], T) * u
    arr = arr * VIG + GRAIN[i % 4]
    fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    if T < 3.0:
        a = ease(T / 0.35) * (1 - ease((T - 2.6) / 0.4))
        tb = text_block('They LAUGHED at him…', 118, FONT_TITLE, (255, 230, 110, 255), (30, 50, 120, 255), 9, glow=(120, 180, 255, 150))
        fr.alpha_composite(with_alpha(tb, a), (0, 520))
    for cp in CAPS:
        if cp['start'] - 0.1 <= T < cp['end'] + 0.1:
            a = ease((T - cp['start'] + 0.1) / 0.15) * (1 - ease((T - cp['end']) / 0.1))
            fill, stroke = CAP_COL[cp['sp']]
            img = text_block(cp['text'], 64 if cp['sp'] == 'N' else 72, FONT_CAP, fill, stroke, 7, maxw=900)
            fr.alpha_composite(with_alpha(img, a), (0, 300 - img.height // 2 + 40))
    if T > TOTAL - 1.1:
        a = ease((T - (TOTAL - 1.1)) / 0.4)
        tb = text_block('Share the warmth!', 104, FONT_TITLE, (255, 230, 110, 255), (30, 50, 120, 255), 9, glow=(120, 180, 255, 150))
        fr.alpha_composite(with_alpha(tb, a), (0, 860))
    if T > TOTAL - 0.45:
        k = 1 - ease((T - (TOTAL - 0.45)) / 0.45) * 0.9
        fr = Image.fromarray((np.asarray(fr.convert('RGB')).astype(np.float32) * k).astype(np.uint8)).convert('RGBA')
    return fr.convert('RGB')
