"""Backgrounds, scene choreography and frame compositor for 'The Little Rabbit Who Saved Christmas'."""
import json, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sys; sys.path.insert(0, '/home/claude/shorts-studio/studio'); from art import *

FPS = 30
WORK = __import__('os').environ.get('JOB', '.')
FONT_CAP = WORK + '/fonts/fredoka-latin-600-normal.ttf'
FONT_TITLE = WORK + '/fonts/baloo-2-latin-700-normal.ttf'


# ============================================================ backgrounds
class BG:
    def __init__(self, stops):
        self.img = gradient(BW * SS, BH * SS, stops)
        self.pen = Pen(self.img, SS)
        self.glow = Image.new('RGB', (BW, BH), (0, 0, 0))
        self.gpen = Pen(self.glow, 1)
        self.tw = Image.new('RGB', (BW, BH), (0, 0, 0))
        self.tpen = Pen(self.tw, 1)

    def done(self, glow_r=28, tw_r=14):
        base = self.img.resize((BW, BH), Image.LANCZOS)
        g = self.glow.filter(ImageFilter.GaussianBlur(glow_r))
        base = add_glow(base, g, 1.0)
        tw = self.tw.filter(ImageFilter.GaussianBlur(tw_r))
        has_tw = np.asarray(tw).max() > 0
        return base.convert('RGB'), (np.asarray(tw).astype(np.float32) if has_tw else None)


NIGHT = [(0, rgb('0a1030')), (0.32, rgb('1c2860')), (0.55, rgb('3f4790')), (0.70, rgb('8c86c6')), (1, rgb('8c86c6'))]


def scenery(b, seed=0, far_col='5c67a6', mid_tree='2c5068', near=True, ground='eef3fc', moonpos=(930, 360)):
    p = b.pen
    stars(p, b.gpen, 170, 1150, seed)
    if moonpos:
        moon(p, b.gpen, moonpos[0], moonpos[1], 88)
    hill(p, 1270, 38, rgb('7782bd'), seed + 1)
    rng = np.random.RandomState(seed)
    for x in np.linspace(-30, BW + 30, 16):
        pine(p, x + rng.uniform(-25, 25), 1300 + rng.uniform(-10, 20), rng.uniform(150, 250), rgb(far_col), rgb('4f5996'), rgb('aab3df'), seed=int(x))
    hill(p, 1420, 30, rgb('9aa8da'), seed + 2)
    for x in np.linspace(-40, BW + 40, 9):
        pine(p, x + rng.uniform(-40, 40), 1470 + rng.uniform(-10, 25), rng.uniform(300, 430), rgb(mid_tree), rgb('223f55'), rgb('dfe7f7'), seed=int(x) + 3, ow=3)
    gp = hill(p, 1575, 22, rgb(ground), seed + 3)
    rng2 = np.random.RandomState(seed + 9)
    for _ in range(14):
        x, y = rng2.uniform(0, BW), rng2.uniform(1640, BH)
        p.poly(ell_pts(x, y, rng2.uniform(80, 220), rng2.uniform(14, 30), 0, 0.05, int(x)), fill=rgb('d6def3'))
    for _ in range(40):
        x, y = rng2.uniform(0, BW), rng2.uniform(1600, BH)
        p.circle(x, y, rng2.uniform(1.5, 3.5), rgb('ffffff'))


@functools.lru_cache(None)
def background(key):
    if key == 'forest':
        b = BG(NIGHT)
        scenery(b, 3)
        pine(b.pen, 80, 1760, 1000, rgb('2f6b5a'), rgb('21503f'), rgb('f4f7fd'), seed=5, ow=4, tiers=5, trunk=rgb('5a3b2e'))
        pine(b.pen, 1150, 1720, 780, rgb('2f6b5a'), rgb('21503f'), rgb('f4f7fd'), seed=6, ow=4, tiers=5, trunk=rgb('5a3b2e'))
        b.gpen.circle(600, 1300, 260, rgb('2a2050'))
        return b.done()
    if key == 'darkforest':
        b = BG([(0, rgb('05071a')), (0.45, rgb('15183c')), (0.7, rgb('35386a')), (1, rgb('35386a'))])
        p = b.pen
        stars(p, b.gpen, 60, 900, 8)
        hill(p, 1250, 40, rgb('2b2f5c'), 21)
        rng = np.random.RandomState(4)
        for x in np.linspace(0, BW, 7):
            bare_tree(p, x + rng.uniform(-50, 50), 1330, rng.uniform(600, 800), rgb('2a2a52'), int(x) + 1, depth=5)
        hill(p, 1430, 28, rgb('4a5083'), 22)
        for x in (60, 330, 900, 1160):
            bare_tree(p, x, 1520, rng.uniform(900, 1150), rgb('1b1a33'), int(x) + 9, depth=6)
        hill(p, 1585, 20, rgb('b9c1e2'), 23)
        for _ in range(10):
            x, y = rng.uniform(0, BW), rng.uniform(1650, BH)
            p.poly(ell_pts(x, y, rng.uniform(80, 200), rng.uniform(12, 26), 0, 0.05, int(x)), fill=rgb('9aa3cc'))
        b.gpen.circle(600, 1200, 300, rgb('20183c'))
        return b.done()
    if key == 'river':
        b = BG(NIGHT)
        p = b.pen
        stars(p, b.gpen, 170, 1100, 12)
        moon(p, b.gpen, 260, 400, 80)
        hill(p, 1260, 35, rgb('7782bd'), 31)
        rng = np.random.RandomState(7)
        for x in np.linspace(-30, BW + 30, 15):
            pine(p, x + rng.uniform(-25, 25), 1300, rng.uniform(150, 240), rgb('5c67a6'), rgb('4f5996'), rgb('aab3df'), seed=int(x))
        hill(p, 1390, 20, rgb('dfe6f8'), 32)
        for x in np.linspace(-40, BW + 40, 8):
            pine(p, x + rng.uniform(-30, 30), 1420, rng.uniform(260, 360), rgb('2c5068'), rgb('223f55'), rgb('dfe7f7'), seed=int(x) + 3, ow=3)
        # frozen river
        top = [(x, 1450 + 12 * math.sin(x / 140)) for x in np.linspace(-20, BW + 20, 30)]
        bot = [(x, 1730 + 15 * math.sin(x / 170 + 1)) for x in np.linspace(BW + 20, -20, 30)]
        p.poly(top + bot, fill=rgb('a9d8ef'))
        for i, (y, c) in enumerate([(1480, 'bde4f5'), (1540, 'c9ebf8'), (1610, 'b6e0f3'), (1670, 'd3effa')]):
            p.poly(ell_pts(600 + (i - 1.5) * 120, y, 650, 22, 0.02, 0.03, i), fill=rgb(c))
        p.poly(ell_pts(260, 1530, 40, 90, 0, 0.1, 5), fill=rgb('eaf7ff'))
        b.gpen.circle(260, 1530, 70, rgb('6c88b8'))
        rng = np.random.RandomState(3)
        for _ in range(9):
            x0, y0 = rng.uniform(80, 1130), rng.uniform(1480, 1700)
            pts = [(x0, y0)]
            for k in range(4):
                pts.append((pts[-1][0] + rng.uniform(25, 60), pts[-1][1] + rng.uniform(-15, 15)))
            p.line(pts, rgb('ffffff'), 2.5)
            p.line([(x + 2, y + 3) for x, y in pts], rgb('7fb3d6'), 1.5)
        p.line(top, rgb('ffffff'), 6)
        p.poly([(x, y) for x, y in [(-20, 1760), (BW + 20, 1750), (BW + 20, BH + 20), (-20, BH + 20)]], fill=rgb('eef3fc'))
        hill(p, 1740, 18, rgb('eef3fc'), 33)
        return b.done()
    if key == 'lights':
        b = BG([(0, rgb('0c1234')), (0.35, rgb('25306a')), (0.62, rgb('5a4f92')), (0.72, rgb('b58aa8')), (1, rgb('b58aa8'))])
        p = b.pen
        stars(p, b.gpen, 150, 1100, 15)
        b.gpen.circle(605, 1330, 330, rgb('8a5a3a'))
        b.gpen.circle(605, 1330, 160, rgb('c98a4a'))
        hill(p, 1290, 30, rgb('7e7fb8'), 41)
        rng = np.random.RandomState(5)
        rows = [(1330, 160, 13, 5), (1420, 280, 9, 7), (1560, 460, 6, 10)]
        for (base, h, n, r) in rows:
            xs = np.linspace(-60, BW + 60, n) + rng.uniform(-20, 20, n)
            col, sh = (rgb('3b5f7c'), rgb('2f4d68')) if h < 300 else (rgb('2f6b5a'), rgb('21503f'))
            for i, x in enumerate(xs):
                pine(p, x, base + rng.uniform(-10, 10), h * rng.uniform(0.9, 1.1), col, sh, rgb('eef3fb'), seed=int(x) + base, ow=2 if h > 200 else 0)
            for i in range(n - 1):
                string_lights(p, b.tpen, (xs[i], base - h * 0.55), (xs[i + 1], base - h * 0.5), h * 0.18, 7, r, seed=i)
            if h < 300:
                hill(p, base + 25, 15, rgb('c3c6e8') if h < 200 else rgb('dbe0f4'), base)
        hill(p, 1600, 18, rgb('f3f5fc'), 43)
        rng2 = np.random.RandomState(1)
        for _ in range(12):
            x, y = rng2.uniform(0, BW), rng2.uniform(1660, BH)
            p.poly(ell_pts(x, y, rng2.uniform(80, 200), rng2.uniform(12, 26), 0, 0.05, int(x)), fill=rgb('e5d9ef'))
        return b.done()
    if key in ('storm', 'belltree'):
        b = BG([(0, rgb('2b3157')), (0.5, rgb('5b6390')), (0.75, rgb('9aa2c4')), (1, rgb('9aa2c4'))])
        p = b.pen
        hill(p, 1300, 35, rgb('8f97bb'), 51)
        rng = np.random.RandomState(9)
        for x in np.linspace(-30, BW + 30, 12):
            pine(p, x + rng.uniform(-30, 30), 1340, rng.uniform(220, 320), rgb('7d86ad'), rgb('737ca3'), rgb('b8bfdb'), seed=int(x))
        hill(p, 1450, 25, rgb('b3bad6'), 52)
        for x in np.linspace(-40, BW + 40, 7):
            pine(p, x + rng.uniform(-30, 30), 1500, rng.uniform(380, 480), rgb('56708a'), rgb('4b6279'), rgb('dfe5f2'), seed=int(x) + 7, ow=0)
        hill(p, 1590, 22, rgb('e7ebf5'), 53)
        rng2 = np.random.RandomState(2)
        for _ in range(16):
            x, y = rng2.uniform(0, BW), rng2.uniform(1640, BH)
            p.poly(ell_pts(x, y, rng2.uniform(80, 230), rng2.uniform(14, 32), 0, 0.05, int(x)), fill=rgb('cfd6e8'))
        if key == 'belltree':
            # big old tree on right with a curving branch that holds the bell
            bark, barkd = rgb('6a4535'), rgb('4e3128')
            p.poly([(880, 1720), (1180, 1720), (1110, 1560), (1100, 1100), (1130, 700), (1160, 250), (1010, 250), (1030, 700), (990, 1150), (960, 1560)], fill=bark, outline=OUT, ow=4)
            p.poly([(1040, 1700), (1100, 1700), (1060, 1300), (1070, 800), (1040, 800), (1020, 1300)], fill=barkd)
            pts = [(1040, 700), (900, 640), (760, 615), (620, 612), (480, 625), (340, 600), (250, 560)]
            ws = [70, 58, 48, 40, 32, 24, 14]
            for k in range(len(pts) - 1):
                limb(p, pts[k], pts[k + 1], ws[k + 1], bark, 4)
            for k in range(len(pts) - 1):
                p.line([pts[k], pts[k + 1]], bark, ws[k + 1] * 0.9)
            for (x0, y0, x1, y1) in [(760, 615, 820, 520), (480, 625, 430, 535), (900, 640, 980, 560), (340, 600, 300, 520)]:
                limb(p, (x0, y0), (x1, y1), 12, bark, 3)
            p.line([(250, 548), (340, 586), (480, 610), (620, 596), (760, 600), (900, 622), (1040, 680)], rgb('f2f5fb'), 12)
            for (x, y) in [(380, 590), (470, 600), (820, 592)]:
                for k in range(3):
                    blob(p, x + k * 22 - 22, y - 8, 20, 9, rgb('2f7a4b'), ang=(k - 1) * 0.6, ow=2, seed=k + x)
                p.circle(x, y - 2, 7, rgb('d7263d'))
                p.circle(x + 10, y + 4, 6, rgb('e23a4f'))
            p.line([(1140, 1500), (1150, 300)], rgb('f2f5fb'), 6)
            p.poly(ell_pts(1035, 1710, 240, 40, 0, 0.05, 9), fill=rgb('eef2f9'))
        b.gpen.circle(600, 900, 400, rgb('1e2340'))
        return b.done()
    if key == 'meadow':
        b = BG([(0, rgb('0b1132')), (0.4, rgb('243268')), (0.66, rgb('6d6aa8')), (0.75, rgb('c79bb0')), (1, rgb('c79bb0'))])
        p = b.pen
        stars(p, b.gpen, 200, 1150, 22)
        moon(p, b.gpen, 300, 330, 84)
        hill(p, 1330, 30, rgb('8a8cc4'), 61)
        rng = np.random.RandomState(11)
        for x in np.linspace(-30, BW + 30, 18):
            pine(p, x + rng.uniform(-25, 25), 1360, rng.uniform(140, 220), rgb('5c67a6'), rgb('4f5996'), rgb('aab3df'), seed=int(x))
        for i in range(6):
            string_lights(p, b.tpen, (700 + i * 90, 1250 + (i % 2) * 8), (790 + i * 90, 1255), 18, 4, 4, seed=i)
        hill(p, 1420, 26, rgb('d6dcf3'), 62)
        hill(p, 1520, 30, rgb('eaeefa'), 63)
        hill(p, 1610, 18, rgb('f5f7fd'), 64)
        rng2 = np.random.RandomState(4)
        for _ in range(12):
            x, y = rng2.uniform(0, BW), rng2.uniform(1660, BH)
            p.poly(ell_pts(x, y, rng2.uniform(80, 200), rng2.uniform(12, 26), 0, 0.05, int(x)), fill=rgb('dbe1f4'))
        pine(p, 1180, 1760, 900, rgb('2f6b5a'), rgb('21503f'), rgb('f4f7fd'), seed=8, ow=4, tiers=5, trunk=rgb('5a3b2e'))
        return b.done()
    if key == 'reunion':
        b = BG([(0, rgb('101538')), (0.35, rgb('2c2f6c')), (0.6, rgb('6a4f8c')), (0.72, rgb('e0a07e')), (1, rgb('e0a07e'))])
        p = b.pen
        stars(p, b.gpen, 200, 1150, 31)
        b.gpen.circle(605, 1350, 520, rgb('7a4a30'))
        b.gpen.circle(605, 1400, 300, rgb('b8743c'))
        hill(p, 1320, 28, rgb('9b86b8'), 71)
        rng = np.random.RandomState(13)
        xs = np.linspace(-60, BW + 60, 8)
        for x in xs:
            pine(p, x + rng.uniform(-20, 20), 1430, rng.uniform(330, 430), rgb('2f6b5a'), rgb('21503f'), rgb('f4f1f6'), seed=int(x) + 1, ow=3)
        for i in range(len(xs) - 1):
            string_lights(p, b.tpen, (xs[i], 1210), (xs[i + 1], 1215), 70, 7, 8, seed=i)
        hill(p, 1590, 20, rgb('f7efef'), 72)
        rng2 = np.random.RandomState(6)
        for _ in range(12):
            x, y = rng2.uniform(0, BW), rng2.uniform(1650, BH)
            p.poly(ell_pts(x, y, rng2.uniform(80, 200), rng2.uniform(12, 26), 0, 0.05, int(x)), fill=rgb('eadbe5'))
        string_lights(p, b.tpen, (-40, 380), (1250, 330), 260, 16, 13, seed=2)
        return b.done()
    if key == 'home':
        b = BG(NIGHT)
        scenery(b, 41, moonpos=(240, 420))
        p = b.pen
        # snowy mound burrow with round door
        arc = [(900 + 330 * math.cos(a), 1720 - 280 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
        p.poly(arc, fill=rgb('dfe7f8'))
        p.poly([(900 + 300 * math.cos(a) - 25, 1720 - 255 * math.sin(a) - 10) for a in np.linspace(0, math.pi, 40)], fill=rgb('f2f6fd'))
        p.line(arc, OUT, 4)
        p.poly(ell_pts(900, 1720, 360, 30, 0, 0.03, 8), fill=rgb('eef3fc'))
        p.poly(ell_pts(930, 1560, 120, 120, 0, 0.02, 4), fill=rgb('6b3f2a'), outline=OUT, ow=4)
        p.poly(ell_pts(930, 1560, 95, 95, 0, 0.02, 5), fill=rgb('c0392b'), outline=OUT, ow=3)
        p.circle(985, 1570, 9, rgb('f2c14e'))
        for k in range(14):
            a = k / 14 * 2 * math.pi
            blob(p, 930 + 55 * math.cos(a), 1530 + 55 * math.sin(a), 16, 9, rgb('2f7a4b'), ang=a + 1.57, ow=2, seed=k)
        p.circle(930, 1585, 10, rgb('d7263d'))
        p.poly(ell_pts(760, 1560, 42, 42, 0, 0.02, 6), fill=rgb('ffd36b'), outline=OUT, ow=4)
        p.line([(720, 1560), (800, 1560)], rgb('8a5a2e'), 4)
        p.line([(760, 1520), (760, 1600)], rgb('8a5a2e'), 4)
        b.gpen.circle(760, 1560, 120, rgb('d08a30'))
        b.gpen.circle(930, 1560, 150, rgb('6a3520'))
        string_lights(p, b.tpen, (-40, 700), (1250, 760), 230, 15, 12, seed=1)
        string_lights(p, b.tpen, (640, 1420), (1180, 1440), 60, 9, 7, seed=3)
        return b.done()
    if key == 'finale':
        b = BG([(0, rgb('071030')), (0.3, rgb('15305a')), (0.55, rgb('3a4f8c')), (0.7, rgb('9a8cc0')), (1, rgb('9a8cc0'))])
        p = b.pen
        stars(p, b.gpen, 260, 1250, 44)
        # aurora ribbons
        for i, (y, c) in enumerate([(520, '2fd8a0'), (600, '3fb3e0'), (470, '9a6df0')]):
            pts = [(x, y + 90 * math.sin(x / 230 + i) + 40 * math.sin(x / 90 + i * 2)) for x in np.linspace(-50, BW + 50, 40)]
            b.gpen.line(pts, rgb(c), 60)
        # big star
        sparkle(p, 600, 250, 60, rgb('fff3c4'))
        b.gpen.circle(600, 250, 130, rgb('c6b070'))
        hill(p, 1350, 30, rgb('6f79b6'), 81)
        rng = np.random.RandomState(3)
        for i in range(26):  # village windows
            x, y = rng.uniform(80, 1130), rng.uniform(1390, 1480)
            p.poly([(x - 22, y), (x + 22, y), (x + 22, y - 30), (x, y - 50), (x - 22, y - 30)], fill=rgb('3d4478'))
            p.poly([(x - 30, y - 28), (x, y - 56), (x + 30, y - 28), (x, y - 44)], fill=rgb('eef2fb'))
            p.poly(ell_pts(x, y - 14, 7, 8, 0, 0, i), fill=rgb('ffd36b'))
            b.gpen.circle(x, y - 14, 30, rgb('a0662a'))
        for i in range(5):
            string_lights(p, b.tpen, (80 + i * 220, 1390), (300 + i * 220, 1400), 25, 6, 4, seed=i)
        hill(p, 1520, 25, rgb('a7b2df'), 82)
        # foreground hill for Snowy
        pts = [(x, 1650 - 160 * math.exp(-((x - 380) / 330) ** 2)) for x in np.linspace(-20, BW + 20, 50)]
        p.poly(pts + [(BW + 20, BH + 20), (-20, BH + 20)], fill=rgb('eef3fc'))
        p.line(pts, rgb('ffffff'), 5)
        pine(p, 1120, 1800, 760, rgb('2f6b5a'), rgb('21503f'), rgb('f4f7fd'), seed=12, ow=4, tiers=5, trunk=rgb('5a3b2e'))
        string_lights(p, b.tpen, (880, 1230), (1180, 1330), 40, 6, 9, seed=4)
        return b.done(glow_r=34)
    raise KeyError(key)


# ============================================================ snow
rng = np.random.RandomState(77)
NP = 900
SNOW = dict(x=rng.uniform(0, W, NP), y=rng.uniform(0, H, NP), d=rng.uniform(0.25, 1.0, NP) ** 1.6, ph=rng.uniform(0, 6.28, NP))


def draw_snow(ov, T, density, wind, speed, streak=False):
    d = ImageDraw.Draw(ov)
    n = int(NP * density)
    D = SNOW['d'][:n]
    ys = (SNOW['y'][:n] + T * speed * (0.35 + D)) % (H + 60) - 30
    xs = (SNOW['x'][:n] + T * wind * (0.35 + D) + 22 * np.sin(T * 0.9 + SNOW['ph'][:n])) % (W + 60) - 30
    for x, y, dd in zip(xs, ys, D):
        r = 1.6 + 5.5 * dd
        a = int(110 + 140 * dd)
        if streak:
            L = 0.035
            d.line([(x, y), (x - wind * L * (0.35 + dd), y - speed * L * (0.35 + dd))], fill=(255, 255, 255, a), width=max(2, int(r * 0.9)))
        else:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))


# ============================================================ helpers
def put(canvas, sp, x, y):
    img, ax, ay = sp
    px, py = int(round(x - ax)), int(round(y - ay))
    x0, y0 = max(0, px), max(0, py)
    x1, y1 = min(canvas.width, px + img.width), min(canvas.height, py + img.height)
    if x1 <= x0 or y1 <= y0:
        return
    canvas.alpha_composite(img.crop((x0 - px, y0 - py, x1 - px, y1 - py)), (x0, y0))


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def blinking(t, seed=0):
    ph = (t + seed * 1.7) % 3.1
    return ph < 0.12


def overlay_draw(canvas, fn):
    ov = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(ov), Pen(ov, 1))
    canvas.alpha_composite(ov)


# ============================================================ scenes
# each scene: bg, cam(t)->(cx,cy,z), snow params, grade, draw(canvas,t,T)

def s_title(c, t, T):
    x = lerp(200, 520, ease(t / 2.2))
    hop = abs(math.sin(t * 5.5)) if t < 2.2 else 0
    put(c, snowy(330, t, 1, 'happy' if t < 2.2 else 'joy', hop=hop, blink=blinking(t)), x, 1650)


def s_find(c, t, T):
    walk = t < 1.6
    x = lerp(230, 400, ease(t / 1.6))
    hop = abs(math.sin(t * 5.5)) if walk else 0
    expr = 'happy' if t < 1.5 else ('surprised' if t < 3.2 else 'worried')
    put(c, deer(380, t, -1, False, 'cry', tear=True, head=(0, 0.04 * math.sin(t * 6)), blink=False), 840, 1670)
    put(c, snowy(320, t, 1, expr, hop=hop, droop=0.25 if expr == 'worried' else 0, blink=blinking(t, 1), look=(0.01, 0)), x, 1650)


def s_lost(c, t, T):
    put(c, deer(640, t, -1, False, 'cry', tear=True, head=(0, 0.02 * math.sin(t * 7)), blink=False), 700, 1730)


def s_decide(c, t, T):
    put(c, deer(300, t, -1, False, 'surprised' if t > 0.5 else 'sad', tear=t < 0.5), 950, 1620)
    nod = 0.03 * math.sin(t * 9) if 0.3 < t < 1.0 else 0
    put(c, snowy(580, t, 1, 'determined', arm_up=0.25, blink=blinking(t, 2)), 470, 1740 + nod * 300)
    if t > 0.4:
        a = min(1, (t - 0.4) * 3)
        overlay_draw(c, lambda d, p: sparkle(p, 690, 1030, 30 * a, (255, 240, 170, 230)))


def walkers(c, t, T, x0s, x1s, sny_expr, deer_expr, y=1650, s1=340, s2=370, droop=0.0, speed=1.0):
    u = t / T
    xs = lerp(x0s, x1s, u)
    put(c, deer(s2, t, 1, False, deer_expr, walk=t * 1.6 * speed, blink=blinking(t, 3)), xs - 300, y + 10)
    put(c, snowy(s1, t, 1, sny_expr, hop=abs(math.sin(t * 6 * speed)), droop=droop, blink=blinking(t, 4)), xs, y)


def s_forest(c, t, T):
    # glowing eyes in the dark
    def eyes(d, p):
        for i, (x, y) in enumerate([(160, 1380), (1020, 1300), (880, 1480), (330, 1250)]):
            if (t * 1.3 + i * 0.7) % 2.0 < 0.12:
                continue
            for dx in (-14, 14):
                d.ellipse([x + dx - 16, y - 10, x + dx + 16, y + 10], fill=(255, 210, 60, 60))
                d.ellipse([x + dx - 8, y - 5, x + dx + 8, y + 5], fill=(255, 225, 90, 255))
    overlay_draw(c, eyes)
    walkers(c, t, T, 420, 640, 'worried', 'sad', y=1660, droop=0.2)


def s_river(c, t, T):
    walkers(c, t, T, 480, 660, 'worried', 'surprised', y=1640, speed=0.7)


def s_lights(c, t, T):
    walkers(c, t, T, 470, 700, 'joy' if t > 0.6 else 'surprised', 'happy', y=1690)


def s_storm(c, t, T):
    lean = 0.02 * math.sin(t * 9)
    put(c, deer(340, t, 1, False, 'sad', walk=t * 0.9, blink=False), 360, 1680)
    put(c, snowy(320, t, 1, 'worried', droop=0.55 + 0.35 * math.sin(t * 7), hop=0.2 * abs(math.sin(t * 4))), 680 + lean * 400, 1665)


def s_giveup(c, t, T):
    put(c, deer(380, t, 1, False, 'sad', tear=True, head=(0, 0.06)), 300, 1690)
    sink = ease(t / 1.2)
    put(c, snowy(520, t, -1, 'tired', droop=0.4 + 0.5 * sink, tear=t > 0.6), 740, 1740 + sink * 30)


BELL_POS = (560, 690)


def s_bell(c, t, T):
    glow = 0.5 + 0.5 * ease((t - 1.6) / 0.8)
    ang = 0.05 * math.sin(t * 2.2)
    draw_bell(c, t, ang, glow)
    put(c, deer(320, t, -1, False, 'surprised' if t > 1.8 else 'sad', blink=blinking(t, 5)), 900, 1680)
    put(c, snowy(360, t, 1, 'surprised' if t > 1.6 else 'tired', droop=0.7 * (1 - ease((t - 1.6) / 0.6)), look=(0.01, -0.03), blink=blinking(t, 6)), 420, 1680)


@functools.lru_cache(None)
def bell_glow_img(r):
    g = Image.new('RGBA', (r * 4, r * 4), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([r, r, 3 * r, 3 * r], fill=(255, 200, 90, 255))
    return g.filter(ImageFilter.GaussianBlur(r * 0.45))


def draw_bell(c, t, ang, glow):
    bx, by = BELL_POS
    s = 250
    gimg = bell_glow_img(200)
    a = np.asarray(gimg).copy()
    a[..., 3] = (a[..., 3] * (0.35 + 0.55 * glow) * (0.9 + 0.1 * math.sin(t * 6))).astype(np.uint8)
    gi = Image.fromarray(a)
    put(c, (gi, gi.width / 2, gi.height / 2), bx - math.sin(ang) * 160, by + 170)
    put(c, bell_sprite(s, ang), bx, by)

    def sp(d, p):
        for i in range(6):
            ph = (t * 0.7 + i / 6) % 1
            a2 = 2 * math.pi * i / 6 + t
            x = bx + math.cos(a2) * (150 + 60 * ph)
            y = by + 170 + math.sin(a2) * (150 + 60 * ph)
            sparkle(p, x, y, 14 * glow * (1 - ph), (255, 236, 160, int(240 * (1 - ph))))
    overlay_draw(c, sp)


RING_T0 = 0.45


def s_ring(c, t, T):
    period = 0.62
    k = max(0.0, t - RING_T0)
    ang = 0.42 * math.sin(2 * math.pi * k / period) * min(1, k * 3) if t > RING_T0 else 0
    draw_bell(c, t, ang, 1.0)
    bx, by = BELL_POS

    def waves(d, p):
        for n in range(8):
            t0 = RING_T0 + n * period / 2
            age = t - t0
            if 0 < age < 1.6:
                r = 120 + age * 520
                a = int(200 * (1 - age / 1.6))
                cy = by + 200
                d.arc([bx - r, cy - r * 0.8, bx + r, cy + r * 0.8], 200, 340, fill=(255, 215, 110, a), width=10)
                d.arc([bx - r, cy - r * 0.8, bx + r, cy + r * 0.8], 20, 160, fill=(255, 215, 110, int(a * 0.6)), width=8)
    overlay_draw(c, waves)
    pull = 0.5 + 0.5 * math.sin(2 * math.pi * k / period) if t > RING_T0 else 0
    sx, sy, s = 455, 1700 - pull * 25, 400
    paw = (sx + 0.40 * s, sy - 0.86 * s)
    clap = (bx - math.sin(ang) * 270, by + math.cos(ang) * 270)

    def rope(d, p):
        d.line([clap, paw], fill=OUT, width=11)
        d.line([clap, paw], fill=(215, 38, 61, 255), width=6)
    overlay_draw(c, rope)
    put(c, snowy(s, t, 1, 'joy' if t > 1.2 else 'determined', arm_up=1.0, hop=0.15 * pull, blink=False), sx, sy)
    put(c, deer(300, t, -1, False, 'joy' if t > 1.5 else 'surprised'), 930, 1690)


def s_hear(c, t, T):
    lift = ease(t / 0.8)
    run_u = ease((t - 1.0) / (T - 1.0))
    if t < 1.0:
        put(c, deer(170, t, 1, True, 'happy', head=(0, -0.08 * lift)), 170, 1440)
    else:
        s = lerp(170, 430, run_u)
        put(c, deer(s, t, 1, True, 'happy', walk=t * 2.4, run=True), lerp(170, 420, run_u), lerp(1440, 1690, run_u))
    put(c, deer(320, t, -1, False, 'surprised' if t < 2.0 else 'joy', blink=blinking(t, 7)), 830, 1700)
    put(c, snowy(300, t, -1, 'surprised' if t < 2.0 else 'joy', hop=abs(math.sin(t * 6)) if t > 2.6 else 0, blink=blinking(t, 8)), 1040, 1690)


def hearts(c, t, origin, n=7, spread=260):
    def h(d, p):
        for i in range(n):
            ph = (t * 0.45 + i / n) % 1
            x = origin[0] + math.sin(i * 2.3 + t) * spread * 0.5 * (0.3 + ph)
            y = origin[1] - ph * 520
            r = (16 + 10 * (i % 3)) * (0.6 + 0.6 * ph)
            a = int(235 * math.sin(math.pi * ph))
            p.poly(heart_pts(x, y, r), fill=(255, 110, 150, a))
    overlay_draw(c, h)


def s_reunite(c, t, T):
    close = ease(t / 1.0)
    put(c, deer(560, t, 1, True, 'joy' if t > 0.8 else 'happy', head=(0.02, 0.36)), lerp(250, 330, close), 1720)
    put(c, deer(380, t, -1, False, 'joy', head=(0, 0.02 * math.sin(t * 5))), lerp(860, 770, close), 1720)
    put(c, snowy(250, t, -1, 'joy', hop=abs(math.sin(t * 5)) * 0.5), 1060, 1700)
    hearts(c, t, (560, 1250))


def s_touch(c, t, T):
    reach = ease((t - 0.4) / 1.2)
    put(c, deer(300, t, -1, False, 'joy'), 1000, 1660)
    put(c, deer(560, t, 1, True, 'happy' if t < 1.5 else 'joy', head=(0.04 + 0.10 * reach, 0.20 + 0.30 * reach)), 250, 1760)
    put(c, snowy(420, t, -1, 'surprised' if t < 1.3 else 'smile_closed', look=(-0.01, -0.02), blink=False), 700, 1760)
    if t > 1.3:
        a = min(1.0, (t - 1.3) * 2)
        def glow(d, p):
            for i in range(5):
                ang = t * 1.5 + i * 1.26
                sparkle(p, 700 + 150 * math.cos(ang), 1330 + 90 * math.sin(ang), 18 * a, (255, 236, 170, int(230 * a)))
        overlay_draw(c, glow)


def s_home(c, t, T):
    x = lerp(330, 760, t / T)
    put(c, snowy(300, t, 1, 'joy' if (t % 2.4) < 1.2 else 'happy', hop=abs(math.sin(t * 5.5)), blink=blinking(t, 9)), x, 1690)


def s_moral(c, t, T):
    wave = 0.6 + 0.4 * math.sin(t * 6) if 1.0 < t < 3.0 else 0.0
    put(c, snowy(230, t, -1, 'joy' if t > 1 else 'happy', arm_up=wave, blink=blinking(t, 10)), 380, 1500)


SCENES = {
    'title': dict(bg='forest', draw=s_title, cam=((605, 920, 1.0), (605, 1130, 1.04)), snow=(0.45, 25, 90)),
    'find': dict(bg='forest', draw=s_find, cam=((560, 1140, 1.0), (640, 1150, 1.07)), snow=(0.45, 25, 90)),
    'lost': dict(bg='forest', draw=s_lost, cam=((605, 1150, 1.02), (605, 1170, 1.12)), snow=(0.55, 20, 80)),
    'decide': dict(bg='forest', draw=s_decide, cam=((560, 1170, 1.1), (580, 1160, 1.02)), snow=(0.5, 25, 90)),
    'forest': dict(bg='darkforest', draw=s_forest, cam=((520, 1150, 1.05), (620, 1150, 1.08)), snow=(0.3, 30, 80), grade=(0.85, 0.85, 1.0)),
    'river': dict(bg='river', draw=s_river, cam=((560, 1150, 1.03), (640, 1150, 1.06)), snow=(0.35, 40, 90)),
    'lights': dict(bg='lights', draw=s_lights, cam=((605, 1150, 1.0), (605, 1150, 1.09)), snow=(0.4, 20, 80)),
    'storm': dict(bg='storm', draw=s_storm, cam=((605, 1150, 1.04), (605, 1150, 1.06)), snow=(1.0, 720, 520), streak=True, shake=6),
    'giveup': dict(bg='storm', draw=s_giveup, cam=((605, 1160, 1.06), (605, 1170, 1.12)), snow=(0.9, 520, 380), streak=True, grade=(0.88, 0.9, 1.0)),
    'bell': dict(bg='belltree', draw=s_bell, cam=((605, 1180, 1.04), (605, 1060, 1.0)), snow=(0.7, 360, 260), streak=True),
    'ring': dict(bg='belltree', draw=s_ring, cam=((605, 1075, 1.0), (605, 1075, 1.03)), snow=(0.5, 200, 180), shake=3),
    'hear': dict(bg='meadow', draw=s_hear, cam=((605, 1150, 1.02), (605, 1150, 1.0)), snow=(0.3, 20, 70)),
    'reunite': dict(bg='reunion', draw=s_reunite, cam=((605, 1150, 1.0), (620, 1170, 1.07)), snow=(0.3, 15, 60), grade=(1.04, 1.0, 0.96)),
    'touch': dict(bg='reunion', draw=s_touch, cam=((560, 1190, 1.05), (530, 1220, 1.14)), snow=(0.3, 15, 60), grade=(1.05, 1.0, 0.95)),
    'home': dict(bg='home', draw=s_home, cam=((560, 1150, 1.03), (660, 1150, 1.05)), snow=(0.4, 20, 70)),
    'moral': dict(bg='finale', draw=s_moral, cam=((605, 1100, 1.12), (605, 1075, 1.0)), snow=(0.35, 15, 60)),
}


# ============================================================ captions & titles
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
    lh = int(size * 1.18)
    img = Image.new('RGBA', (W, lh * len(lines) + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        d.text((W / 2, 40 + i * lh), ln, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor='ma')
    if glow:
        g = Image.new('RGBA', img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for i, ln in enumerate(lines):
            gd.text((W / 2, 40 + i * lh), ln, font=font, fill=glow, stroke_width=sw + 10, stroke_fill=glow, anchor='ma')
        g = g.filter(ImageFilter.GaussianBlur(16))
        g.alpha_composite(img)
        img = g
    else:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        for i, ln in enumerate(lines):
            sd.text((W / 2 + 4, 46 + i * lh), ln, font=font, fill=(10, 8, 30, 150), stroke_width=sw, stroke_fill=(10, 8, 30, 150), anchor='ma')
        sh = sh.filter(ImageFilter.GaussianBlur(5))
        sh.alpha_composite(img)
        img = sh
    return img


def with_alpha(img, a):
    if a >= 0.999:
        return img
    arr = np.asarray(img).copy()
    arr[..., 3] = (arr[..., 3] * a).astype(np.uint8)
    return Image.fromarray(arr)


def build_timeline():
    L = json.load(open(WORK + '/timeline.json'))
    total = 57.95
    scenes = []
    for i, l in enumerate(L):
        st = 0.0 if i == 0 else l['start'] - 0.2
        en = (L[i + 1]['start'] - 0.2) if i + 1 < len(L) else total
        scenes.append(dict(key=l['key'], start=st, end=en))
    caps = []
    for l in L:
        if l['key'] == 'title':
            continue
        text, st, du = l['text'], l['start'], l['dur']
        chunks = [text]
        if len(text) > 70:
            cut = None
            for sep in ['. ', ', crying', ', ']:
                if sep in text:
                    j = text.index(sep) + (1 if sep != ', crying' else 1)
                    cut = j; break
            chunks = [text[:cut].strip().rstrip(','), text[cut:].strip()]
        tot = sum(len(c) for c in chunks)
        t0 = st
        for k, ch in enumerate(chunks):
            d = du * len(ch) / tot
            caps.append(dict(text=ch, start=t0 - 0.05, end=t0 + d + (0.25 if k == len(chunks) - 1 else 0.0)))
            t0 += d
    return scenes, caps, total


SCN, CAPS, TOTAL = build_timeline()

# vignette & grain
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.38 * np.clip((((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.48) / (H * 0.6)) ** 2) - 0.35, 0, 1) ** 1.2).astype(np.float32)[..., None]
GRAIN = [np.random.RandomState(i).normal(0, 4.5, (H, W, 1)).astype(np.float32) for i in range(4)]
del yy, xx


def render_scene(key, t):
    sc = SCENES[key]
    info = next(s for s in SCN if s['key'] == key)
    T = info['end'] - info['start']
    bg, tw = background(sc['bg'])
    if tw is not None:
        a = np.asarray(bg).astype(np.float32)
        k = 0.55 + 0.25 * math.sin(t * 3.1) + 0.1 * math.sin(t * 7.3)
        a = 255 - (255 - a) * (1 - tw * k / 255)
        canvas = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    else:
        canvas = bg.convert('RGBA')
    sc['draw'](canvas, t, T)
    (cx0, cy0, z0), (cx1, cy1, z1) = sc['cam']
    u = ease(t / T) if T > 0 else 0
    cx, cy, z = lerp(cx0, cx1, u), lerp(cy0, cy1, u), lerp(z0, z1, u)
    if sc.get('shake'):
        cx += sc['shake'] * math.sin(t * 23); cy += sc['shake'] * math.sin(t * 19 + 1)
    cw, ch = W / z, H / z
    cx = min(max(cx, cw / 2), BW - cw / 2); cy = min(max(cy, ch / 2), BH - ch / 2)
    frame = canvas.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    dens, wind, spd = sc['snow']
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_snow(ov, info['start'] + t, dens, wind, spd, sc.get('streak', False))
    frame.alpha_composite(ov)
    arr = np.asarray(frame.convert('RGB')).astype(np.float32)
    if sc.get('grade'):
        arr *= np.array(sc['grade'], dtype=np.float32)
    return arr


def render_frame(i):
    T = i / FPS
    h = 0.22
    parts = []
    for s in SCN:
        if s['start'] - h <= T < s['end'] + h and not (s['start'] == 0 and T < 0) :
            parts.append(s)
    parts = [s for s in parts if (T >= s['start'] - h if s['start'] > 0 else True) and (T < s['end'] + h if s['end'] < TOTAL else True)]
    if len(parts) == 1:
        s = parts[0]
        arr = render_scene(s['key'], T - s['start'])
    else:
        a, b = parts[0], parts[1]
        u = ease((T - (b['start'] - h)) / (2 * h))
        arr = render_scene(a['key'], T - a['start']) * (1 - u) + render_scene(b['key'], T - b['start']) * u
    arr = arr * VIG + GRAIN[i % 4]
    frame = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    # title
    if T < 3.4:
        a = ease(T / 0.6) * (1 - ease((T - 2.8) / 0.5))
        if a > 0:
            t1 = text_block('The Little Rabbit', 112, FONT_TITLE, (255, 222, 110, 255), (150, 28, 40, 255), 9, glow=(255, 190, 80, 150))
            t2 = text_block('Who Saved Christmas', 90, FONT_TITLE, (255, 255, 255, 255), (150, 28, 40, 255), 9, glow=(255, 190, 80, 130))
            frame.alpha_composite(with_alpha(t1, a), (0, 250 - int(20 * (1 - a))))
            frame.alpha_composite(with_alpha(t2, a), (0, 385 - int(20 * (1 - a))))
    for c in CAPS:
        if c['start'] - 0.15 <= T < c['end'] + 0.15:
            a = ease((T - c['start'] + 0.15) / 0.2) * (1 - ease((T - c['end']) / 0.15))
            img = text_block(c['text'], 66, FONT_CAP, (255, 255, 255, 255), (38, 30, 58, 255), 8, maxw=880)
            frame.alpha_composite(with_alpha(img, a), (0, 300 - img.height // 2 + 40))
    if T > 56.4:
        a = ease((T - 56.4) / 0.6)
        t3 = text_block('Merry Christmas!', 120, FONT_TITLE, (255, 222, 110, 255), (150, 28, 40, 255), 9, glow=(255, 190, 80, 170))
        frame.alpha_composite(with_alpha(t3, a), (0, 300))
    if T > TOTAL - 0.5:
        k = 1 - ease((T - (TOTAL - 0.5)) / 0.5) * 0.85
        frame = Image.fromarray((np.asarray(frame.convert('RGB')).astype(np.float32) * k).astype(np.uint8)).convert('RGBA')
    return frame.convert('RGB')
