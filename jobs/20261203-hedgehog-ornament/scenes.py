"""Bramble the Pinecone Ornament - sets, scenes, lighting and compositor (job 20261203-hedgehog-ornament)."""
import json, math, functools, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '/home/claude/shorts-studio/studio'); sys.path.insert(0, D)
from art import Pen, ell_pts, blob, limb, rgb, OUT, SS, gradient, sparkle, heart_pts, hill, pine, string_lights, moon, stars
from chars import maya, bramble, mitten_bed, hand_pos, MITTEN, MITTEN_S

FPS = 30
W, H = 1080, 1920
BW, BH = 1210, 2150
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


# ------------------------------------------------------------------ sets
TREE = (830, 1660, 1120)   # x, base, height of the living-room tree
HANG = (742, 1010)         # where the pinecone's ribbon is tied (room sets)


def xmas_tree(pen, gpen, x, base, h, lit=1.0):
    pen.poly([(x - 30, base), (x + 30, base), (x + 26, base - 120), (x - 26, base - 120)], fill=rgb('6b4226'), outline=OUT, ow=3)
    tiers = 5
    rng = np.random.RandomState(4)
    rows = []
    for i in range(tiers):
        u0 = i / tiers
        yb = base - 90 - u0 * h * 0.74
        yt = yb - h * (0.34 - 0.03 * i)
        hw = h * 0.33 * (1 - u0 * 0.7)
        bottom = [(x + hw * math.cos(a) + rng.uniform(-6, 6), yb + 28 * math.sin(a) * (1 if k % 2 else 0.6)) for k, a in enumerate(np.linspace(0, math.pi, 11))]
        pen.poly([(x, yt)] + bottom, fill=rgb('2f8a4f'), outline=OUT, ow=4)
        pen.poly([(x, yt), (x + hw * 0.12, yb + 20), (x + hw, yb)], fill=rgb('24703f'))
        rows.append((yb, yt, hw))
    cols = [rgb('e0304a'), rgb('f2c14e'), rgb('5ab8ff'), rgb('d77bff'), rgb('f7f7f7')]
    k = 0
    for (yb, yt, hw) in rows:
        for j in range(4):
            u = (j + 0.5) / 4
            bx = x - hw * 0.8 + 1.6 * hw * 0.8 * u
            by = yb - 30 - 40 * (j % 2)
            if abs(bx - HANG[0]) < 60 and abs(by - HANG[1] - 100) < 120:
                continue
            c = cols[k % len(cols)]; k += 1
            pen.circle(bx, by, 24, OUT); pen.circle(bx, by, 21, c)
            pen.circle(bx - 7, by - 7, 6, rgb('ffffff', 200))
    bulbs = []
    for i, (yb, yt, hw) in enumerate(rows):
        y0 = yb - (yb - yt) * 0.45
        bulbs += string_lights(pen, gpen, (x - hw * 0.62, y0 - 10), (x + hw * 0.62, y0 + 30), 40, 6, 10, seed=i)
    # star
    sy = rows[-1][1] - 10
    pts = [(x + (60 if j % 2 == 0 else 26) * math.sin(j * math.pi / 5), sy - (60 if j % 2 == 0 else 26) * math.cos(j * math.pi / 5)) for j in range(10)]
    pen.poly(pts, fill=rgb('ffd84a'), outline=OUT, ow=4)
    gpen.circle(x, sy, 150, rgb('a08030'))
    # presents
    for (px, w, hh, c, rb) in [(x - 250, 150, 120, rgb('5ab8ff'), rgb('f7f7f7')), (x - 80, 190, 150, rgb('e0304a'), rgb('f2c14e')), (x + 150, 140, 100, rgb('3fbf7f'), rgb('e0304a'))]:
        pen.poly([(px - w / 2, base + 40), (px + w / 2, base + 40), (px + w / 2, base + 40 - hh), (px - w / 2, base + 40 - hh)], fill=c, outline=OUT, ow=4)
        pen.poly([(px - 12, base + 40), (px + 12, base + 40), (px + 12, base + 40 - hh), (px - 12, base + 40 - hh)], fill=rb)
        blob(pen, px - 25, base + 40 - hh - 12, 28, 16, rb, ang=0.4, ow=3, seed=int(px))
        blob(pen, px + 25, base + 40 - hh - 12, 28, 16, rb, ang=-0.4, ow=3, seed=int(px) + 1)
    return bulbs


def room(kind):
    night = kind == 'night'
    img = gradient(BW * SS, BH * SS, [(0, rgb('8fb3d4')), (0.7, rgb('a9c6df')), (1, rgb('a9c6df'))])
    p = Pen(img, SS)
    glow = Image.new('RGB', (BW, BH), (0, 0, 0)); g = Pen(glow, 1)
    for k in range(14):   # wallpaper stripes + little dots
        x = k * 92
        p.poly([(x, 0), (x + 30, 0), (x + 30, 1480), (x, 1480)], fill=rgb('9dbedb'))
        for j in range(16):
            p.circle(x + 61, 60 + j * 92 + (k % 2) * 46, 6, rgb('c6dcef'))
    # window with snowy sky
    wx0, wy0, wx1, wy1 = 70, 560, 420, 1130
    sky = [rgb('1a2152'), rgb('3a4a8a')] if night else [rgb('bfe3fb'), rgb('eef7ff')]
    for j in range(20):
        y = wy0 + (wy1 - wy0) * j / 20
        c = tuple(int(lerp(a, b, j / 19)) for a, b in zip(sky[0], sky[1]))
        p.poly([(wx0, y), (wx1, y), (wx1, y + (wy1 - wy0) / 20 + 1), (wx0, y + (wy1 - wy0) / 20 + 1)], fill=c)
    if night:
        moon(p, g, 320, 700, 45)
    p.poly([(wx0, 1000), (180, 960), (300, 990), (wx1, 950), (wx1, wy1), (wx0, wy1)], fill=rgb('e8f1fa') if not night else rgb('8a96c8'))
    pine(p, 160, 1010, 260, rgb('3d7a5a') if not night else rgb('243e4e'), rgb('2d6048') if not night else rgb('1a2e3c'), rgb('ffffff') if not night else rgb('b8c4ea'), seed=3)
    for x0, y0, x1, y1 in [(wx0 - 20, wy0 - 20, wx1 + 20, wy0), (wx0 - 20, wy1, wx1 + 20, wy1 + 30), (wx0 - 20, wy0, wx0, wy1), (wx1, wy0, wx1 + 20, wy1), (240, wy0, 252, wy1), (wx0, 840, wx1, 852)]:
        p.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=rgb('f6efe2'), outline=OUT, ow=3)
    for side, x in ((-1, wx0 - 30), (1, wx1 + 30)):   # curtains
        p.poly([(x - 50, 520), (x + 50, 520), (x + 40 + side * 20, 1180), (x - 40 + side * 20, 1180)], fill=rgb('c8433f'), outline=OUT, ow=3)
        p.line([(x - 10, 540), (x - 5 + side * 10, 1160)], rgb('a3302e'), 8)
    p.line([(wx0 - 100, 515), (wx1 + 100, 515)], rgb('6b4226'), 12)
    # baseboard + wood floor
    p.poly([(0, 1440), (BW, 1440), (BW, 1500), (0, 1500)], fill=rgb('f6efe2'), outline=OUT, ow=3)
    p.poly([(0, 1500), (BW, 1500), (BW, BH), (0, BH)], fill=rgb('b97a4a'))
    for j in range(9):
        y = 1500 + j * 75 + j * j * 2
        p.line([(0, y), (BW, y)], rgb('9a6238'), 3)
        for k in range(4):
            xx = (k * 330 + j * 140) % BW
            p.line([(xx, y), (xx, y + 75)], rgb('9a6238'), 3)
    p.poly(ell_pts(700, 1820, 520, 120, 0, 0.03, 1), fill=rgb('c94f4f'), outline=OUT, ow=3)
    p.poly(ell_pts(700, 1820, 420, 90, 0, 0.03, 2), fill=rgb('f2c14e'))
    p.poly(ell_pts(700, 1820, 320, 65, 0, 0.03, 3), fill=rgb('3fbf7f'))
    # coat hook board (mitten clue)
    p.poly([(470, 1150), (640, 1150), (640, 1185), (470, 1185)], fill=rgb('8a5a34'), outline=OUT, ow=3)
    for x in (510, 600):
        p.line([(x, 1170), (x + 10, 1210)], rgb('5e3a20'), 8)
    bulbs = xmas_tree(p, g, *TREE)
    base = img.resize((BW, BH), Image.LANCZOS).convert('RGB')
    gl = np.asarray(glow.filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255.0
    return base, gl


def branch_bg(kind):
    img = gradient(BW * SS, BH * SS, [(0, rgb('132a3a')), (0.5, rgb('1d3d3a')), (1, rgb('142a30'))])
    p = Pen(img, SS)
    glow = Image.new('RGB', (BW, BH), (0, 0, 0)); g = Pen(glow, 1)
    rng = np.random.RandomState(8)
    cols = [rgb('ff5d6e'), rgb('ffd24a'), rgb('5ab8ff'), rgb('ff9ad8'), rgb('7cf0a0'), rgb('ffa63d')]
    bok = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); bp = Pen(bok, 1)
    for i in range(26):
        x, y, r = rng.uniform(0, BW), rng.uniform(0, BH), rng.uniform(40, 110)
        c = cols[i % len(cols)]
        bp.circle(x, y, r, c[:3] + (70,))
        g.circle(x, y, r * 1.3, tuple(int(v * 0.35) for v in c[:3]))
    bok = bok.filter(ImageFilter.GaussianBlur(10))

    def bough(y0, y1, x0, x1, thick, dark):
        pts = [(lerp(x0, x1, u), lerp(y0, y1, u) + 25 * math.sin(u * 3)) for u in np.linspace(0, 1, 60)]
        cA, cB = (rgb('1f5a36'), rgb('2f8a4f')) if not dark else (rgb('17402a'), rgb('225e3a'))
        for k, (x, y) in enumerate(pts):
            for s_ in (-1, 1):
                for j in range(3):
                    a = s_ * (0.9 + 0.25 * j) + rng.uniform(-0.15, 0.15)
                    L = thick * rng.uniform(0.7, 1.1)
                    p.line([(x, y), (x + L * math.sin(a) * 0.5 + 20, y - L * math.cos(a) * 0.9)], cA if j else cB, 9)
        p.line(pts, rgb('5e3a20'), thick * 0.12)
    bough(1950, 1900, -40, 1250, 170, True)
    bough(260, 330, -40, 1250, 150, True)
    bough(720, 760, -60, 1260, 120, False)
    base = img.resize((BW, BH), Image.LANCZOS).convert('RGBA')
    base.alpha_composite(bok)
    gl = np.asarray(glow.filter(ImageFilter.GaussianBlur(40))).astype(np.float32) / 255.0
    return base.convert('RGB'), gl


def yard():
    img = gradient(BW * SS, BH * SS, [(0, rgb('8fcaf2')), (0.45, rgb('d4ecfb')), (0.6, rgb('fde8d8')), (1, rgb('fde8d8'))])
    p = Pen(img, SS)
    glow = Image.new('RGB', (BW, BH), (0, 0, 0)); g = Pen(glow, 1)
    for (x, y, w) in [(220, 360, 150), (760, 300, 120)]:
        for k in range(4):
            p.circle(x + (k - 1.5) * w * 0.35, y + (k % 2) * 12, w * 0.32, rgb('ffffff'))
    hill(p, 1150, 40, rgb('cfe0f2'), 3)
    for i, x in enumerate([60, 200, 330, 1000, 1150]):
        pine(p, x, 1260, 360 + 60 * (i % 2), rgb('3d7a5a'), rgb('2d6048'), rgb('ffffff'), seed=i, tiers=4)
    # cozy house on the right
    hx0, hx1, hy = 640, 1230, 820
    p.poly([(hx0, 1420), (hx1, 1420), (hx1, hy + 160), (hx0, hy + 160)], fill=rgb('d9824a'), outline=OUT, ow=4)
    for j in range(8):
        p.line([(hx0, hy + 220 + j * 70), (hx1, hy + 220 + j * 70)], rgb('c06e3a'), 3)
    p.poly([(hx0 - 60, hy + 170), ((hx0 + hx1) / 2, hy - 120), (hx1 + 60, hy + 170)], fill=rgb('7a3b3b'), outline=OUT, ow=4)
    p.poly([(hx0 - 66, hy + 172), ((hx0 + hx1) / 2, hy - 130), (hx1 + 66, hy + 172), (hx1 + 40, hy + 140), ((hx0 + hx1) / 2, hy - 90), (hx0 - 40, hy + 140)], fill=rgb('ffffff'))
    for (wx, wy) in [(760, 1080), (1080, 1080)]:
        p.poly([(wx - 75, wy - 90), (wx + 75, wy - 90), (wx + 75, wy + 90), (wx - 75, wy + 90)], fill=rgb('ffd77a'), outline=OUT, ow=4)
        p.line([(wx, wy - 90), (wx, wy + 90)], OUT, 6); p.line([(wx - 75, wy), (wx + 75, wy)], OUT, 6)
        g.circle(wx, wy, 150, rgb('806020'))
    p.poly([(890, 1420), (970, 1420), (970, 1220), (890, 1220)], fill=rgb('2f7a5a'), outline=OUT, ow=4)
    p.poly(ell_pts(930, 1260, 32, 32, 0, 0.05, 1), fill=rgb('2f8a4f'), outline=rgb('e0304a'), ow=6)
    string_lights(p, g, (hx0 - 40, hy + 150), ((hx0 + hx1) / 2, hy - 100), 20, 7, 11, seed=1)
    string_lights(p, g, ((hx0 + hx1) / 2, hy - 100), (hx1 + 40, hy + 150), 20, 7, 11, seed=4)
    # snowy ground
    p.poly([(x, 1400 + 20 * math.sin(x / 170)) for x in np.linspace(-20, BW + 20, 40)] + [(BW + 20, BH + 20), (-20, BH + 20)], fill=rgb('f4f8ff'), outline=OUT, ow=3)
    rng = np.random.RandomState(5)
    for _ in range(12):
        x, y = rng.uniform(0, BW), rng.uniform(1480, BH)
        p.poly(ell_pts(x, y, rng.uniform(90, 220), rng.uniform(12, 26), 0, 0.05, int(x)), fill=rgb('dde8f6'))
    for _ in range(30):
        sparkle(p, rng.uniform(0, BW), rng.uniform(1450, BH), rng.uniform(4, 9), rgb('ffffff'))
    base = img.resize((BW, BH), Image.LANCZOS).convert('RGBA')
    for (x, y, a) in [(150, 1700, 0.3), (260, 1760, -0.5), (980, 1820, 0.9)]:   # pinecones on the snow
        sp = bramble(95, 0, 1, 0.0)
        r = sp[0].rotate(a * 60, expand=True, resample=Image.BICUBIC)
        base.alpha_composite(r, (int(x - r.width / 2), int(y - r.height / 2)))
    gl = np.asarray(glow.filter(ImageFilter.GaussianBlur(30))).astype(np.float32) / 255.0
    return base.convert('RGB'), gl


@functools.lru_cache(None)
def BG(key):
    return {'yard': yard, 'day': lambda: room('day'), 'night': lambda: room('night'), 'branch': lambda: branch_bg('night')}[key]()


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
C_MOON = np.array([0.6, 0.68, 1.0], np.float32)


def field(lights, base):
    L = np.zeros((lh, lw, 3), np.float32) + np.array(base, np.float32)
    for (_, x, y, r, I, col) in lights:
        L += np.exp(-((GX - x) ** 2 + (GY - y) ** 2) / (r * r))[..., None] * (I * col)
    return L


def upscale(L):
    return np.stack([np.asarray(Image.fromarray(L[..., k]).resize((BW, BH), Image.BILINEAR)) for k in range(3)], -1)


def apply_light(c, amb, lights, glows, bgglow, gk):
    arr = np.asarray(c.convert('RGB')).astype(np.float32)
    if amb != (1, 1, 1) or lights:
        arr *= upscale(field(lights, amb))
    E = None
    if glows:
        E = upscale(field([('pt',) + g for g in glows], (0, 0, 0)))
    if gk > 0:
        E = bgglow * gk if E is None else E + bgglow * gk
    if E is not None:
        arr = 255 - (255 - np.clip(arr, 0, 255)) * np.clip(1 - E, 0, 1)
    return np.clip(arr, 0, 255)


# ------------------------------------------------------------------ snow
rng = np.random.RandomState(77)
NP = 500
SNOW = dict(x=rng.uniform(0, W, NP), y=rng.uniform(0, H, NP), d=rng.uniform(0.25, 1.0, NP) ** 1.6, ph=rng.uniform(0, 6.28, NP))


def draw_snow(ov_img, T, density, wind, speed):
    d = ImageDraw.Draw(ov_img)
    n = int(NP * density)
    Dd = SNOW['d'][:n]
    ys = (SNOW['y'][:n] + T * speed * (0.35 + Dd)) % (H + 60) - 30
    xs = (SNOW['x'][:n] + T * wind * (0.35 + Dd) + 22 * np.sin(T * 0.9 + SNOW['ph'][:n])) % (W + 60) - 30
    for x, y, dd in zip(xs, ys, Dd):
        r = 1.6 + 5 * dd; a = int(110 + 140 * dd)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))


# ------------------------------------------------------------------ scenes
NIGHT = dict(amb=(0.36, 0.4, 0.66), lights=[('pt', TREE[0], 1150, 430, 0.85, C_WARM), ('pt', 245, 850, 260, 0.35, C_MOON)], glows=[(TREE[0], 1100, 260, 0.18, C_WARM)], gk=1.0)
DAY = dict(amb=(1, 1, 1), lights=[], glows=[], gk=0.45)


def rel(key, scene):
    return LK[key]['start'] - SCN_START[scene]


def cone_on_tree(c, t, s=110, wiggle=0.0, open_=0.0, mitten_clue=False, blink=False, sway=1.0):
    x, y = HANG
    a = 3 * sway * math.sin(t * 1.7)
    anchor_y = y + 1.35 * s
    if mitten_clue:
        ov(c, lambda pp: (pp.poly(ell_pts(x + 48, y + 120, 34, 22, 0.5, 0.03, 3), fill=MITTEN, outline=OUT, ow=3), pp.poly([(x + 62, y + 100), (x + 88, y + 112), (x + 80, y + 136), (x + 55, y + 124)], fill=rgb('f8e6e6'), outline=OUT, ow=3)))
    put(c, bramble(s, t, 1, open_, 'surprised', blink=blink, wiggle=wiggle, ribbon=True), x + a, anchor_y)


def sc_yard(c, t, T):
    up = ease((t - 0.7) / 0.5)
    pose = 'down' if up < 0.5 else 'raise'
    put(c, maya(560, t, 1, 'curious' if up < 0.5 else 'joy', pose, coat=True, blink=blinking(t)), 430, 1930)
    if up >= 0.5:
        hx, hy = hand_pos(560, 430, 1930, 'raise', 1, 1)
        put(c, bramble(120, t, 1, 0.0), hx + 4, hy + 50)
        ov(c, lambda pp: [sparkle(pp, hx + 110 * math.cos(k * 2.1 + t * 3), hy - 10 + 70 * math.sin(k * 2.1 + t * 3), 20, (255, 245, 190, 230)) for k in range(3)])
    else:
        put(c, bramble(120, t, 1, 0.0), 560, 1920)
    return dict(amb=(1, 1, 1), lights=[], glows=[], gk=0.5, snow=(0.25, 20, 70))


def sc_hang(c, t, T):
    clap = t > rel('hang_m', 'hang') - 0.1
    cone_on_tree(c, t, sway=1.0 if not clap else 2.0)
    if not clap:
        put(c, maya(560, t, 1, 'happy', 'reach', tiptoe=1.0, blink=blinking(t)), 560, 1900)
    else:
        put(c, maya(560, t, 1, 'joy', 'clap', bob=-0.02 * abs(math.sin(t * 8))), 520, 1900)
        ov(c, lambda pp: [sparkle(pp, HANG[0] + 100 * math.cos(k * 2.1 + t * 3), HANG[1] + 160 + 80 * math.sin(k * 2.1 + t * 3), 18, (255, 245, 190, 230)) for k in range(3)])
    return dict(DAY, snow=(0, 0, 0))


def cookie(pp, x, y, r, bites, seed):
    pp.poly(ell_pts(x, y, r, r * 0.55, 0, 0.03, seed), fill=rgb('d99a55'), outline=OUT, ow=3)
    for k in range(4):
        pp.circle(x + r * 0.5 * math.cos(k * 1.7 + seed), y + r * 0.25 * math.sin(k * 1.7 + seed), 6, rgb('5a3420'))
    for (bx, by) in bites:   # tiny bite marks cut into the edge
        for j in range(3):
            pp.circle(x + bx * r + j * 9 - 9, y + by * r * 0.55, 10, rgb('f6f3ee'))


def sc_cookies(c, t, T):
    cone_on_tree(c, t)
    look = t > 0.6
    put(c, maya(600, t, 1, 'surprised' if look else 'happy', 'cheeks' if look else 'down', blink=blinking(t, 1)), 330, 1850)

    def table(pp):
        pp.poly([(-20, 1480), (900, 1480), (930, 2160), (-20, 2160)], fill=rgb('f6efe2'), outline=OUT, ow=4)
        for k in range(10):
            pp.line([(k * 100, 1540), (k * 100 + 20, 2160)], rgb('e8c8c8'), 18)
        pp.line([(-20, 1560), (905, 1560)], rgb('d93a4c'), 14)
        for k in range(9):
            pp.line([(k * 110, 1482), (k * 110 + 30, 1560)], rgb('e3d6c0'), 4)
        pp.poly(ell_pts(520, 1500, 170, 52, 0, 0.01, 1), fill=rgb('f6f3ee'), outline=OUT, ow=4)
        pp.poly(ell_pts(520, 1500, 130, 38, 0, 0.01, 2), fill=rgb('e5ecf5'))
        cookie(pp, 460, 1490, 55, [(0.9, -0.3)], 1)
        cookie(pp, 580, 1482, 55, [(-0.2, -0.95), (0.85, 0.3)], 2)
        cookie(pp, 525, 1515, 55, [(0.95, 0.1)], 3)
        r2 = np.random.RandomState(3)
        n = int(18 * ease(t / 1.2))
        for k in range(n):   # crumb trail toward the tree
            u = k / 18
            pp.circle(680 + u * 200 + r2.uniform(-10, 10), 1500 + u * 30 + r2.uniform(-8, 8), r2.uniform(4, 8), rgb('c88a45'))
    ov(c, table)
    return dict(DAY, snow=(0, 0, 0))


def mitten_sp(s, ang=0):
    img = Image.new('RGBA', (int(s * 1.4), int(s * 1.4)), (0, 0, 0, 0)); pp = Pen(img, 1)
    cx, cy = s * 0.7, s * 0.7
    blob(pp, cx, cy, s * 0.28, s * 0.38, MITTEN, ow=4, shade=MITTEN_S, seed=3)
    blob(pp, cx + s * 0.27, cy - s * 0.05, s * 0.1, s * 0.16, MITTEN, ang=0.5, ow=4, seed=4)
    pp.poly([(cx - s * 0.3, cy + s * 0.28), (cx + s * 0.3, cy + s * 0.28), (cx + s * 0.3, cy + s * 0.45), (cx - s * 0.3, cy + s * 0.45)], fill=rgb('f8e6e6'), outline=OUT, ow=4)
    img = img.rotate(ang, resample=Image.BICUBIC)
    return img, img.width / 2, img.height / 2


def sc_mitten(c, t, T):
    cone_on_tree(c, t, mitten_clue=True)
    put(c, mitten_sp(110, 8), 512, 1270)   # one mitten still on the hook; the other peg is empty
    hips = t > rel('mitten_m', 'mitten') - 0.15
    if not hips:
        hx, hy = hand_pos(600, 400, 1960, 'mitten', 1, 0)
        put(c, maya(600, t, 1, 'puzzled' if t > 0.5 else 'surprised', 'mitten', blink=blinking(t, 2)), 400, 1960)
        put(c, mitten_sp(110, -15), hx - 5, hy - 20)
    else:
        put(c, maya(600, t, 1, 'puzzled', 'hips', look=(0.01, -0.01)), 400, 1960)
        ov(c, lambda pp: [sparkle(pp, 560 + k * 45, 1180 - 30 * abs(math.sin(t * 4 + k)), 14, (255, 255, 255, 200)) for k in range(3)])
        F = ImageFont.truetype(FONT_TITLE, 150)
        ov(c, lambda pp: pp.d.text((640, 1200), '?', font=F, fill=(255, 230, 110, 255), stroke_width=8, stroke_fill=(60, 40, 90, 255), anchor='mm'))
    return dict(DAY, snow=(0, 0, 0))


def couch(pp, top=1665):
    pp.poly([(-40, top), (900, top + 10), (920, 2160), (-40, 2160)], fill=rgb('5b6fb8'), outline=OUT, ow=5)
    pp.poly([(-40, top), (900, top + 10), (902, top + 60), (-40, top + 50)], fill=rgb('7184cc'))
    pp.poly(ell_pts(920, top + 160, 90, 170, 0, 0.03, 4), fill=rgb('5b6fb8'), outline=OUT, ow=5)
    for k in range(3):
        pp.line([(150 + k * 280, top + 120), (160 + k * 280, 2100)], rgb('4a5c9e'), 6)


def sc_hide(c, t, T):
    cone_on_tree(c, t, sway=0.3)
    peek = ease((t - 0.2) / 0.6)
    put(c, maya(640, t, 1, 'shh' if t < 1.8 else 'curious', 'peek', look=(0.015, -0.005), blink=blinking(t, 3)), 400, lerp(2160, 2000, peek))
    ov(c, couch)
    return dict(NIGHT, snow=(0, 0, 0))


def sc_move(c, t, T):
    wig = 1.0 if t > 1.0 else 0.0
    cone_on_tree(c, t, wiggle=wig, sway=0.2)
    if t > 1.0:
        ov(c, lambda pp: [sparkle(pp, HANG[0] + 90 * math.cos(k * 2.1 + t * 4), HANG[1] + 165 + 90 * math.sin(k * 2.1 + t * 4), 14, (255, 245, 190, 220)) for k in range(4)])
    return dict(NIGHT, snow=(0, 0, 0))


BR = (600, 760)   # branch tie point on the close-up set


def sc_uncurl(c, t, T):
    s = 430
    o = 0.0 if t < 1.2 else lerp(0.0, 0.45, ease((t - 1.2) / 1.2))
    eyes = t > 3.0
    put(c, bramble(s, t, 1, o, 'surprised', blink=not eyes, wiggle=1.0 if t < 2.4 else 0.2, ribbon=True), BR[0] + 6 * math.sin(t * 1.5), BR[1] + 1.35 * s)
    if eyes:
        ov(c, lambda pp: [sparkle(pp, BR[0] + 120 + 60 * k, BR[1] + 370 - 40 * k, 22 * (1 - ease((t - 3.0) / 1.0)) + 4, (255, 250, 200, 230)) for k in range(2)])
    return dict(amb=(0.75, 0.75, 0.85), lights=[('pt', BR[0], BR[1] + 600, 500, 0.45, C_WARM)], glows=[], gk=0.9, snow=(0, 0, 0))


def sc_reveal(c, t, T):
    s = 430
    o = lerp(0.45, 1.0, ease(t / 0.6))
    expr = 'surprised' if t < 1.6 else 'scared'
    put(c, bramble(s, t, 1, o, expr, ribbon=True, hold_mitten=t > 1.6, shiver=1.0 if t > 2.2 else 0.0, blink=blinking(t, 1)), BR[0], BR[1] + 1.35 * s)
    if t > 2.2:   # a few snowflakes still melting off him
        ov(c, lambda pp: [pp.circle(BR[0] - 140 + 70 * k, BR[1] + 360 + ((t * 120 + k * 70) % 260), 7, (255, 255, 255, 200)) for k in range(5)])
    return dict(amb=(0.75, 0.75, 0.88), lights=[('pt', BR[0], BR[1] + 600, 500, 0.45, C_WARM)], glows=[], gk=0.9, snow=(0, 0, 0))


def sc_plead(c, t, T):
    s = 560
    put(c, bramble(s, t, 1, 1.0, 'sad', ribbon=True, paws_up=True, shiver=0.5, blink=blinking(t, 2)), BR[0] - 40, BR[1] + 1.35 * s)
    return dict(amb=(0.7, 0.72, 0.88), lights=[('pt', BR[0], BR[1] + 700, 520, 0.4, C_WARM)], glows=[], gk=0.9, snow=(0, 0, 0))


def sc_kneel(c, t, T):
    talk = rel('kneel_m', 'kneel')
    put(c, maya(640, t, 1, 'happy' if t < talk else 'love', 'offer', blink=blinking(t, 4)), 330, 2080)
    hx, hy = hand_pos(640, 330, 2080, 'offer', 1, 1)
    u = ease((t - talk) / 1.6)
    x = lerp(860, hx + 70, u)
    put(c, bramble(230, t, -1, 1.0, 'shy' if t < talk else 'joy', blink=blinking(t, 1)), x, lerp(1840, hy + 40, u))
    if t > talk + 1.2:
        ov(c, lambda pp: [pp.poly(heart_pts(hx + 60 + 50 * math.sin(i * 2 + t), hy - 150 - ((t * 60 + i * 50) % 200), 22), fill=(255, 110, 150, 210)) for i in range(3)])
    return dict(NIGHT, snow=(0, 0, 0))


def sc_hammock(c, t, T):
    s = 520
    put(c, mitten_bed(s, t), BR[0], BR[1] + 1.55 * s)
    F = ImageFont.truetype(FONT_TITLE, 70)

    def zz(pp):
        for k in range(3):
            ph = (t * 0.5 + k / 3) % 1
            pp.d.text((BR[0] + 200 + ph * 120, BR[1] + 560 - ph * 260), 'z', font=F, fill=(255, 255, 255, int(255 * math.sin(math.pi * ph))), stroke_width=4, stroke_fill=(60, 40, 90, int(255 * math.sin(math.pi * ph))))
    ov(c, zz)
    return dict(amb=(0.85, 0.78, 0.72), lights=[('pt', BR[0], BR[1] + 600, 520, 0.5, C_WARM)], glows=[(BR[0], BR[1] + 650, 300, 0.12, C_WARM)], gk=1.0, snow=(0, 0, 0))


def sc_moral(c, t, T):
    put(c, mitten_bed(190, t, awake=True), HANG[0], HANG[1] + 1.55 * 190)
    put(c, maya(600, t, 1, 'love' if (t % 2.4) > 0.3 else 'happy', 'clap' if t < 2.5 else 'down', bob=-0.02 * abs(math.sin(t * 5))), 400, 1960)

    def hearts(pp):
        for i in range(6):
            ph = (t * 0.45 + i / 6) % 1
            pp.poly(heart_pts(HANG[0] - 150 + math.sin(i * 2.3 + t) * 220 * (0.4 + ph), 1500 - ph * 480, 22 + 8 * (i % 3)), fill=(255, 110, 150, int(230 * math.sin(math.pi * ph))))
    ov(c, hearts)
    return dict(DAY, snow=(0, 0, 0))


SC = {
    'yard': (sc_yard, 'yard', ((560, 1180, 1.0), (520, 1230, 1.08))),
    'hang': (sc_hang, 'day', ((640, 1180, 1.04), (660, 1150, 1.1))),
    'cookies': (sc_cookies, 'day', ((560, 1240, 1.06), (580, 1300, 1.14))),
    'mitten': (sc_mitten, 'day', ((600, 1220, 1.04), (620, 1250, 1.1))),
    'hide': (sc_hide, 'night', ((620, 1200, 1.02), (640, 1180, 1.08))),
    'move': (sc_move, 'night', ((720, 1150, 1.0), (735, 1130, 1.22))),
    'uncurl': (sc_uncurl, 'branch', ((605, 1075, 1.0), (620, 1060, 1.08))),
    'reveal': (sc_reveal, 'branch', ((605, 1075, 1.08), (605, 1075, 1.0))),
    'plead': (sc_plead, 'branch', ((580, 1150, 1.04), (580, 1150, 1.1))),
    'kneel': (sc_kneel, 'night', ((560, 1240, 1.06), (560, 1260, 1.1))),
    'hammock': (sc_hammock, 'branch', ((605, 1100, 1.08), (605, 1075, 1.0))),
    'moral': (sc_moral, 'day', ((620, 1180, 1.1), (605, 1075, 1.0))),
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

CAP_COL = {'N': ((255, 255, 255, 255), (30, 30, 60, 255)), 'M': ((255, 160, 200, 255), (90, 20, 50, 255)), 'H': ((255, 200, 120, 255), (80, 45, 10, 255))}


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
    lh_ = int(size * 1.15)
    img = Image.new('RGBA', (W, lh_ * len(lines) + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        d.text((W / 2, 40 + i * lh_), ln, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor='ma')
    back = Image.new('RGBA', img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(back)
    gc = glow or (10, 10, 40, 150)
    for i, ln in enumerate(lines):
        bd.text((W / 2, 40 + i * lh_), ln, font=font, fill=gc, stroke_width=sw + (10 if glow else 3), stroke_fill=gc, anchor='ma')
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
    _a['end'] = min(_a['end'], _b['start'] - 0.25)
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.35 * np.clip((((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2) - 0.3, 0, 1)).astype(np.float32)[..., None]
GRAIN = [np.random.RandomState(i).normal(0, 3.0, (H, W, 1)).astype(np.float32) for i in range(4)]
del yy, xx


def render_scene(key, t, Tglob):
    fn, bgk, cam = SC[key]
    info = next(s for s in SCN if s['key'] == key)
    T = info['end'] - info['start']
    base, gl = BG(bgk)
    c = base.convert('RGBA')
    L = fn(c, t, T)
    arr = apply_light(c, L['amb'], L['lights'], L['glows'], gl, L.get('gk', 0))
    img = Image.fromarray(arr.astype(np.uint8))
    (cx0, cy0, z0), (cx1, cy1, z1) = cam
    u = ease(t / T)
    cx, cy, z = lerp(cx0, cx1, u), lerp(cy0, cy1, u), lerp(z0, z1, u)
    cw, ch = W / z, H / z
    cx = min(max(cx, cw / 2), BW - cw / 2); cy = min(max(cy, ch / 2), BH - ch / 2)
    fr = img.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert('RGBA')
    dens, wind, spd = L.get('snow', (0, 0, 0))
    if dens > 0:
        o = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        draw_snow(o, Tglob, dens, wind, spd)
        fr.alpha_composite(o)
    return np.asarray(fr.convert('RGB')).astype(np.float32)


TITLE = 'Her Pinecone… MOVED?!'
END_TEXT = 'Kindness is the best gift!'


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
        tb = text_block(TITLE, 118, FONT_TITLE, (255, 230, 110, 255), (120, 30, 50, 255), 9, glow=(255, 140, 120, 150))
        fr.alpha_composite(with_alpha(tb, a), (0, 540))
    for cp in CAPS:
        if cp['start'] - 0.1 <= T < cp['end'] + 0.1:
            a = ease((T - cp['start'] + 0.1) / 0.15) * (1 - ease((T - cp['end']) / 0.1))
            fill, stroke = CAP_COL[cp['sp']]
            img = text_block(cp['text'], 64 if cp['sp'] == 'N' else 72, FONT_CAP, fill, stroke, 7, maxw=900)
            fr.alpha_composite(with_alpha(img, a), (0, 300 - img.height // 2 + 40))
    if T > TOTAL - 1.1:
        a = ease((T - (TOTAL - 1.1)) / 0.4)
        tb = text_block(END_TEXT, 100, FONT_TITLE, (255, 230, 110, 255), (120, 30, 50, 255), 9, glow=(255, 140, 120, 150))
        fr.alpha_composite(with_alpha(tb, a), (0, 860))
    if T > TOTAL - 0.45:
        k = 1 - ease((T - (TOTAL - 0.45)) / 0.45) * 0.9
        fr = Image.fromarray((np.asarray(fr.convert('RGB')).astype(np.float32) * k).astype(np.uint8)).convert('RGBA')
    return fr.convert('RGB')
