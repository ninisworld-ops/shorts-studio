"""Storybook drawing engine: primitives, characters, props, backgrounds."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 2                      # supersampling factor
OUT = (38, 30, 58, 255)     # ink outline (deep plum-navy)
W, H = 1080, 1920           # final frame
BW, BH = 1210, 2150         # background canvas (allows camera moves)


def rgb(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


class Pen:
    """Draw in unit coordinates: px = ox + x*k (already supersampled)."""
    def __init__(self, img, k, ox=0, oy=0):
        self.img, self.d, self.k, self.ox, self.oy = img, ImageDraw.Draw(img), k, ox, oy

    def P(self, pts):
        return [(self.ox + x * self.k, self.oy + y * self.k) for x, y in pts]

    def poly(self, pts, fill=None, outline=None, ow=0):
        p = self.P(pts)
        if fill is not None:
            self.d.polygon(p, fill=fill)
        if outline is not None and ow > 0:
            w = max(1, int(round(ow * self.k)))
            self.d.line(p + [p[0], p[1]], fill=outline, width=w, joint='curve')

    def line(self, pts, fill, w, caps=True):
        ww = max(1, int(round(w * self.k)))
        p = self.P(pts)
        self.d.line(p, fill=fill, width=ww, joint='curve')
        if caps:
            for (x, y) in (p[0], p[-1]):
                r = ww / 2
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def circle(self, x, y, r, fill):
        X, Y = self.ox + x * self.k, self.oy + y * self.k
        R = r * self.k
        self.d.ellipse([X - R, Y - R, X + R, Y + R], fill=fill)


def ell_pts(cx, cy, rx, ry, ang=0.0, jit=0.025, seed=0, n=56):
    rng = np.random.RandomState(abs(int(seed)) % (2**31))
    ph = rng.rand(3) * 6.283
    amp = (rng.rand(3) * 0.6 + 0.4) * jit
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + amp[0] * math.sin(2 * a + ph[0]) + amp[1] * math.sin(3 * a + ph[1]) + amp[2] * 0.5 * math.sin(5 * a + ph[2])
        x, y = rx * r * math.cos(a), ry * r * math.sin(a)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def blob(pen, cx, cy, rx, ry, fill, ang=0.0, ow=None, shade=None, seed=0, jit=0.025, outline=OUT):
    pts = ell_pts(cx, cy, rx, ry, ang, jit, seed)
    if shade is not None:
        pen.poly(pts, fill=shade)
        inner = ell_pts(cx - rx * 0.09, cy - ry * 0.11, rx * 0.86, ry * 0.84, ang, jit, seed)
        pen.poly(inner, fill=fill)
        pen.poly(pts, outline=outline, ow=ow or 0)
    else:
        pen.poly(pts, fill=fill, outline=outline, ow=ow or 0)


def limb(pen, p1, p2, w, fill, ow, outline=OUT):
    pen.line([p1, p2], outline, w + 2 * ow)
    pen.line([p1, p2], fill, w)


# ---------------------------------------------------------------- faces
def eye(pen, x, y, rx, ry, mode='open', look=(0.0, 0.0), ow=0.012):
    if mode == 'happy':
        pts = [(x + rx * math.cos(a), y + ry * 0.25 - ry * 0.75 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 14)]
        pen.line(pts, OUT, ow * 2.0)
        return
    if mode == 'blink':
        pts = [(x + rx * math.cos(a), y + ry * 0.1 + ry * 0.3 * math.sin(a)) for a in np.linspace(0.1, math.pi - 0.1, 12)]
        pen.line(pts, OUT, ow * 1.8)
        return
    if mode == 'gentle':   # half-lidded loving eyes
        pen.poly(ell_pts(x, y + ry * 0.15, rx, ry * 0.75, 0, 0.01, 3), fill=rgb('2a1a22'))
        pen.circle(x - rx * 0.25 + look[0], y - ry * 0.05, rx * 0.3, rgb('ffffff'))
        lid = [(x - rx * 1.15, y - ry * 0.05)] + [(x + rx * 1.15 * math.cos(a), y - ry * 0.05 - ry * 0.9 * math.sin(a)) for a in np.linspace(math.pi, 0, 16)][1:]
        pen.poly(lid + [(x + rx * 1.15, y - ry * 0.05)], fill=None)
        pen.line([(x - rx * 1.1, y - ry * 0.1), (x - rx * 0.3, y - ry * 0.35), (x + rx * 0.4, y - ry * 0.32), (x + rx * 1.1, y - ry * 0.05)], OUT, ow * 1.6)
        return
    pen.poly(ell_pts(x, y, rx, ry, 0, 0.01, 7), fill=rgb('2a1a22'))
    pen.poly(ell_pts(x + look[0] * 0.5, y + ry * 0.28 + look[1] * 0.5, rx * 0.62, ry * 0.5, 0, 0.01, 8), fill=rgb('5b3a3a'))
    pen.circle(x - rx * 0.30 + look[0], y - ry * 0.36 + look[1], rx * 0.40, rgb('ffffff'))
    pen.circle(x + rx * 0.34 + look[0], y + ry * 0.36 + look[1], rx * 0.17, rgb('ffffff'))
    if mode == 'teary':
        pen.poly(ell_pts(x, y + ry * 0.78, rx * 0.95, ry * 0.25, 0, 0.0, 1), fill=rgb('bfe3fb'))


def brows(pen, xl, xr, y, rx, kind, ow):
    if kind is None:
        return
    t = {'sad': 0.55, 'worried': 0.4, 'determined': -0.45, 'surprised': 0.0}[kind] * rx
    lift = -rx * 0.5 if kind == 'surprised' else 0
    pen.line([(xl - rx * 0.8, y + t * 0.3 + lift), (xl + rx * 0.7, y - t + lift)], OUT, ow * 1.7)
    pen.line([(xr - rx * 0.7, y - t + lift), (xr + rx * 0.8, y + t * 0.3 + lift)], OUT, ow * 1.7)


def tears(pen, x, y, rx, t, scale=1.0):
    col = rgb('9fd6fb')
    # stream
    pen.line([(x, y), (x - rx * 0.1, y + rx * 1.6 * scale)], col, rx * 0.35)
    # falling drop
    ph = (t * 1.3) % 1.0
    dy = y + rx * (0.6 + 2.6 * ph) * scale
    pts = [(x - rx * 0.3 * math.sin(a) * (1 if a < math.pi else 1), dy + rx * 0.35 * (1 - math.cos(a)) ) for a in np.linspace(0, 2 * math.pi, 18)]
    pen.poly(ell_pts(x - rx * 0.15, dy, rx * 0.24, rx * 0.32, 0, 0, 1), fill=col, outline=rgb('5d95c9'), ow=0.006)


def mouth(pen, x, y, w, kind, ow):
    if kind == 'smile':
        pts = [(x + w * math.cos(a), y - w * 0.15 + w * 0.6 * math.sin(a)) for a in np.linspace(0.2, math.pi - 0.2, 14)]
        pen.line(pts, OUT, ow * 1.6)
    elif kind == 'big':
        pts = [(x + w * math.cos(a), y - w * 0.1 + w * 0.8 * math.sin(a)) for a in np.linspace(0, math.pi, 16)]
        pen.poly(pts, fill=rgb('7a2f3c'), outline=OUT, ow=ow * 1.3)
        pen.poly(ell_pts(x, y + w * 0.45, w * 0.45, w * 0.22, 0, 0, 2), fill=rgb('f28aa0'))
    elif kind == 'frown':
        pts = [(x + w * math.cos(a), y + w * 0.35 - w * 0.45 * math.sin(a)) for a in np.linspace(0.3, math.pi - 0.3, 14)]
        pen.line(pts, OUT, ow * 1.6)
    elif kind == 'wobble':
        pts = [(x - w + 2 * w * i / 12, y + w * 0.12 * math.sin(i * 1.6) + w * 0.15) for i in range(13)]
        pen.line(pts, OUT, ow * 1.5)
    elif kind == 'o':
        pen.poly(ell_pts(x, y + w * 0.2, w * 0.38, w * 0.48, 0, 0.02, 4), fill=rgb('7a2f3c'), outline=OUT, ow=ow * 1.3)
    elif kind == 'w':
        pts = [(x - w * 0.6, y), (x - w * 0.3, y + w * 0.3), (x, y), (x + w * 0.3, y + w * 0.3), (x + w * 0.6, y)]
        pen.line(pts, OUT, ow * 1.4)


def sprite_canvas(s, wu=2.2, hu=1.9):
    w, h = int(wu * s * SS), int(hu * s * SS)
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    pen = Pen(img, s * SS, w / 2, h - 0.12 * s * SS)
    return img, pen


def finish_sprite(img, s, facing, wu, hu):
    out = img.resize((img.width // SS, img.height // SS), Image.LANCZOS)
    if facing < 0:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    ax, ay = out.width / 2, out.height - 0.12 * s
    return out, ax, ay


# ---------------------------------------------------------------- Snowy
SNOW_W, SNOW_S, SNOW_D = rgb('fbfcff'), rgb('d3dcf0'), rgb('b9c3e0')
PINK, PINK_D = rgb('f7aec4'), rgb('e58aa6')
SCARF, SCARF_D, SCARF_S = rgb('d7263d'), rgb('a51b30'), rgb('f2c14e')


def snowy(s, t=0.0, facing=1, expr='happy', droop=0.0, hop=0.0, arm_up=0.0, look=(0, 0), blink=False, tear=False, shadow=True, wu=2.2, hu=1.9):
    """Snowy the rabbit. Returns (sprite, anchor_x, anchor_y). hop: 0..1 phase height."""
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.016
    by = -abs(hop) * 0.18
    sq = 1 - 0.06 * abs(hop)
    if shadow:
        sh = 1 - abs(hop) * 0.35
        pen.poly(ell_pts(0, 0, 0.36 * sh, 0.06 * sh, 0, 0, 1), fill=(40, 50, 110, 70))
    # tail
    blob(pen, -0.31, -0.26 + by, 0.12, 0.11, SNOW_W, ow=ow, shade=SNOW_S, seed=11, jit=0.08)
    # feet
    blob(pen, -0.16, -0.045 + by * 0.6, 0.14, 0.07, SNOW_W, ow=ow, shade=SNOW_S, seed=12)
    blob(pen, 0.18, -0.045 + by * 0.6, 0.14, 0.07, SNOW_W, ow=ow, shade=SNOW_S, seed=13)
    # body
    blob(pen, 0, -0.29 + by, 0.31 * (2 - sq), 0.29 * sq, SNOW_W, ow=ow, shade=SNOW_S, seed=14)
    pen.poly(ell_pts(0.04, -0.25 + by, 0.17, 0.16, 0, 0.02, 15), fill=rgb('fff9f1'))
    # left arm
    blob(pen, -0.25, -0.31 + by, 0.07, 0.12, SNOW_W, ang=0.4, ow=ow, shade=SNOW_S, seed=16)
    # right arm (can be raised)
    def right_arm():
        a = -0.4 - arm_up * 2.0
        ax, ay = 0.24 + 0.16 * arm_up, -0.36 + by - 0.42 * arm_up
        blob(pen, ax, ay, 0.07, 0.14, SNOW_W, ang=a, ow=ow, shade=SNOW_S, seed=17)
    if arm_up < 0.3:
        right_arm()
    # ears (behind head)
    hx, hy = 0.02, -0.80 + by
    for side, seed in ((-1, 21), (1, 22)):
        base = (hx + side * 0.13, hy - 0.19)
        ang = side * (0.16 + droop * 1.25) + 0.05 * math.sin(t * 2.2 + side)
        L = 0.45 * (1 - 0.1 * droop)
        dx, dy = math.sin(ang), -math.cos(ang)
        cx, cy = base[0] + dx * L * 0.5, base[1] + dy * L * 0.5
        blob(pen, cx, cy, 0.105, L * 0.52, SNOW_W, ang=ang, ow=ow, shade=SNOW_S, seed=seed, jit=0.03)
        pen.poly(ell_pts(cx + dx * 0.02, cy + dy * 0.02, 0.055, L * 0.38, ang, 0.03, seed + 5), fill=PINK)
    # scarf
    blob(pen, 0.02, -0.53 + by, 0.28, 0.085, SCARF, ow=ow, shade=SCARF_D, seed=31)
    sway = 0.04 * math.sin(t * 3.0)
    tail = [(0.10, -0.52 + by), (0.21, -0.52 + by), (0.24 + sway, -0.33 + by), (0.12 + sway, -0.33 + by)]
    pen.poly(tail, fill=SCARF, outline=OUT, ow=ow)
    pen.line([(0.13 + sway, -0.40 + by), (0.23 + sway, -0.40 + by)], SCARF_S, 0.025, caps=False)
    pen.line([(0.0, -0.53 + by), (0.06, -0.53 + by)], SCARF_S, 0.025, caps=False)
    # head
    blob(pen, hx, hy, 0.35, 0.305, SNOW_W, ow=ow, shade=SNOW_S, seed=41, jit=0.02)
    # cheek fluff
    pen.poly(ell_pts(hx - 0.26, hy + 0.12, 0.09, 0.07, 0, 0.1, 42), fill=SNOW_W)
    fx = hx + 0.045
    ey = hy + 0.0
    em = 'blink' if blink else ({'happy': 'open', 'joy': 'happy', 'sad': 'teary', 'worried': 'teary', 'determined': 'open', 'surprised': 'open', 'smile_closed': 'happy', 'tired': 'teary'}[expr])
    erx, ery = 0.078, 0.10 if expr != 'surprised' else 0.11
    eye(pen, fx - 0.125, ey, erx, ery, em, look, ow)
    eye(pen, fx + 0.135, ey, erx, ery, em, look, ow)
    brows(pen, fx - 0.125, fx + 0.135, ey - 0.15, erx, {'sad': 'sad', 'worried': 'worried', 'determined': 'determined', 'surprised': 'surprised', 'tired': 'sad'}.get(expr), ow)
    pen.poly(ell_pts(fx - 0.23, hy + 0.1, 0.06, 0.035, 0, 0, 43), fill=rgb('fbc5d3'))
    pen.poly(ell_pts(fx + 0.25, hy + 0.1, 0.06, 0.035, 0, 0, 44), fill=rgb('fbc5d3'))
    pen.poly(ell_pts(fx + 0.005, hy + 0.085, 0.034, 0.024, 0, 0.05, 45), fill=PINK_D, outline=OUT, ow=ow * 0.7)
    mk = {'happy': 'w', 'joy': 'big', 'sad': 'frown', 'worried': 'wobble', 'determined': 'smile', 'surprised': 'o', 'smile_closed': 'smile', 'tired': 'frown'}[expr]
    if mk == 'w':
        mouth(pen, fx + 0.005, hy + 0.125, 0.06, 'w', ow)
    else:
        mouth(pen, fx + 0.005, hy + 0.14, 0.06, mk, ow)
    if tear:
        tears(pen, fx - 0.15, ey + 0.09, 0.05, t)
        tears(pen, fx + 0.16, ey + 0.09, 0.05, t + 0.5)
    if arm_up >= 0.3:
        right_arm()
    return finish_sprite(img, s, facing, wu, hu)


# ---------------------------------------------------------------- Deer
def deer(s, t=0.0, facing=1, adult=False, expr='happy', walk=0.0, run=False, head=(0.0, 0.0), blink=False, tear=False, shadow=True, wu=2.4, hu=2.1):
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.014
    if adult:
        C, Cs, Cd = rgb('a8683a'), rgb('8a522b'), rgb('6f4122')
        hip, L, bx, by_, brx, bry = 0.62, 0.62, 0.0, -0.74, 0.42, 0.22
        neck0 = (0.26, -0.86)
        hx, hy = 0.44 + head[0], -1.16 + head[1]
        hr = (0.19, 0.17)
    else:
        C, Cs, Cd = rgb('cf9157'), rgb('b0743f'), rgb('8f5a2e')
        hip, L, bx, by_, brx, bry = 0.42, 0.42, 0.0, -0.52, 0.34, 0.19
        neck0 = (0.20, -0.6)
        hx, hy = 0.33 + head[0], -0.92 + head[1]
        hr = (0.21, 0.19)
    CREAM = rgb('f6e3c6')
    amp = (0.55 if run else 0.32) if walk else 0.0
    bob = -abs(math.sin(walk * math.pi * 2)) * (0.05 if run else 0.02) if walk else 0.0
    if shadow:
        pen.poly(ell_pts(0.02, 0, brx * 1.15, 0.06, 0, 0, 1), fill=(40, 50, 110, 70))
    legs = [(-0.26, 0.0), (0.22, 0.5), (-0.16, 0.5), (0.30, 0.0)]  # x, phase
    if adult:
        legs = [(-0.32, 0.0), (0.26, 0.5), (-0.22, 0.5), (0.36, 0.0)]
    def leg(x, ph, col):
        a = amp * math.sin((walk + ph) * math.pi * 2)
        top = (x, by_ + bry * 0.4 + bob)
        knee = (x + math.sin(a) * L * 0.5, top[1] + L * 0.5)
        foot = (knee[0] + math.sin(a * 0.4) * L * 0.5 - (0.03 if a < 0 else 0), -0.02 + (max(0, math.sin(a)) * 0.06 if walk else 0))
        limb(pen, top, knee, 0.07 if adult else 0.075, col, ow)
        limb(pen, knee, foot, 0.055 if adult else 0.06, col, ow)
        pen.poly(ell_pts(foot[0] + 0.01, foot[1] - 0.005, 0.038, 0.026, 0, 0, 2), fill=rgb('3a2626'), outline=OUT, ow=ow * 0.7)
    # far legs
    leg(legs[2][0], legs[2][1], Cd)
    leg(legs[3][0] - 0.03, legs[3][1], Cd)
    # tail
    blob(pen, bx - brx * 0.95, by_ - bry * 0.55 + bob, 0.06, 0.08, CREAM, ang=-0.6, ow=ow, seed=5, jit=0.08)
    # body
    blob(pen, bx, by_ + bob, brx, bry, C, ow=ow, shade=Cs, seed=6)
    pen.poly(ell_pts(bx + 0.03, by_ + bry * 0.45 + bob, brx * 0.7, bry * 0.33, 0, 0.03, 7), fill=CREAM)
    if not adult:
        for i, (sx, sy) in enumerate([(-0.18, -0.08), (-0.06, -0.12), (0.06, -0.1), (-0.12, 0.0), (0.0, -0.02), (0.12, -0.03), (-0.24, 0.02)]):
            pen.poly(ell_pts(bx + sx, by_ + sy + bob, 0.028, 0.022, 0.3, 0.05, 50 + i), fill=rgb('fff3e2'))
    # near legs
    leg(legs[0][0], legs[0][1], C)
    leg(legs[1][0], legs[1][1], C)
    # neck
    n1 = (neck0[0], neck0[1] + bob)
    n2 = (hx - 0.04, hy + 0.06 + bob)
    limb(pen, n1, n2, 0.17 if adult else 0.16, C, ow)
    pen.line([(n1[0] + 0.05, n1[1] + 0.02), (n2[0] + 0.06, n2[1] + 0.05)], CREAM, 0.07)
    hy += bob
    # ears
    for side, seed in ((-1, 61), (1, 62)):
        ang = side * 1.05 + 0.06 * math.sin(t * 2 + side) - (0.2 if expr in ('cry', 'sad') else 0) * side * -1
        ex, ey = hx + side * 0.15 + 0.02, hy - 0.13
        cx, cy = ex + math.sin(ang) * 0.11, ey - math.cos(ang) * 0.11
        blob(pen, cx, cy, 0.065, 0.135, C, ang=ang, ow=ow, shade=Cs, seed=seed)
        pen.poly(ell_pts(cx, cy, 0.035, 0.09, ang, 0.03, seed + 3), fill=rgb('f3b8a6'))
    # head + snout
    blob(pen, hx, hy, hr[0], hr[1], C, ow=ow, shade=Cs, seed=63, jit=0.02)
    blob(pen, hx + 0.15, hy + 0.08, 0.11, 0.08, CREAM, ow=ow, seed=64, jit=0.02)
    pen.poly(ell_pts(hx + 0.235, hy + 0.055, 0.04, 0.03, 0, 0.03, 65), fill=rgb('2a1a22'))
    pen.circle(hx + 0.225, hy + 0.045, 0.01, rgb('ffffff'))
    # face
    if adult:
        em = 'blink' if blink else ('happy' if expr == 'joy' else 'open')
        eye(pen, hx - 0.03, hy - 0.02, 0.05, 0.065, em, (0.01, 0), ow)
        eye(pen, hx + 0.10, hy - 0.025, 0.045, 0.06, em, (0.01, 0), ow)
        if em == 'open':
            for ex_, r_ in ((hx - 0.03, 0.05), (hx + 0.10, 0.045)):
                pen.line([(ex_ + r_ * 0.7, hy - 0.07), (ex_ + r_ * 1.25, hy - 0.1)], OUT, ow * 1.1)
        pen.poly(ell_pts(hx - 0.1, hy + 0.07, 0.04, 0.025, 0, 0, 66), fill=rgb('d98a70'))
        mouth(pen, hx + 0.15, hy + 0.13, 0.04, 'smile', ow)
    else:
        em = 'blink' if blink else {'cry': 'teary', 'sad': 'teary', 'happy': 'open', 'joy': 'happy', 'surprised': 'open'}[expr]
        eye(pen, hx - 0.05, hy - 0.02, 0.065, 0.085, em, (0.01, 0), ow)
        eye(pen, hx + 0.10, hy - 0.025, 0.058, 0.08, em, (0.01, 0), ow)
        if expr in ('cry', 'sad'):
            brows(pen, hx - 0.05, hx + 0.10, hy - 0.14, 0.055, 'sad', ow)
        pen.poly(ell_pts(hx - 0.12, hy + 0.07, 0.045, 0.028, 0, 0, 66), fill=rgb('eea08c'))
        mk = {'cry': 'wobble', 'sad': 'frown', 'happy': 'smile', 'joy': 'smile', 'surprised': 'o'}[expr]
        mouth(pen, hx + 0.14, hy + 0.14, 0.045, mk, ow)
        if tear:
            tears(pen, hx - 0.07, hy + 0.06, 0.045, t)
            tears(pen, hx + 0.09, hy + 0.055, 0.042, t + 0.45)
    return finish_sprite(img, s, facing, wu, hu)


# ---------------------------------------------------------------- props
def bell_sprite(s, angle=0.0, glow=1.0):
    """Golden bell hanging from its ribbon; pivot at top. Returns (img, pivot_x, pivot_y)."""
    w, h = int(1.6 * s * SS), int(1.8 * s * SS)
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    pen = Pen(img, s * SS, w / 2, 0.15 * s * SS)
    ow = 0.02
    G, Gs, Gh = rgb('f5b82e'), rgb('c98512'), rgb('ffe89a')
    pen.line([(0, -0.1), (0, 0.38)], rgb('c8203a'), 0.07)
    # bow
    blob(pen, -0.16, 0.3, 0.16, 0.09, rgb('d7263d'), ang=-0.3, ow=ow, shade=rgb('a51b30'), seed=1)
    blob(pen, 0.16, 0.3, 0.16, 0.09, rgb('d7263d'), ang=0.3, ow=ow, shade=rgb('a51b30'), seed=2)
    pen.poly([(-0.04, 0.33), (-0.14, 0.62), (-0.06, 0.58), (-0.02, 0.66), (0.0, 0.36)], fill=rgb('d7263d'), outline=OUT, ow=ow)
    pen.poly([(0.04, 0.33), (0.14, 0.62), (0.06, 0.58), (0.02, 0.66), (0.0, 0.36)], fill=rgb('d7263d'), outline=OUT, ow=ow)
    blob(pen, 0, 0.31, 0.06, 0.06, rgb('e23a4f'), ow=ow, seed=3)
    # bell body profile
    prof = []
    for i in range(21):
        u = i / 20
        y = 0.38 + u * 0.62
        r = 0.12 + 0.18 * u ** 1.6 + (0.08 * max(0, u - 0.82) / 0.18)
        prof.append((r, y))
    pts = [(-r, y) for r, y in prof] + [(r, y) for r, y in reversed(prof)]
    pen.poly(pts, fill=Gs)
    pts2 = [(-r * 0.85 - 0.02, y) for r, y in prof[:-1]] + [(r * 0.55 - 0.02, y) for r, y in reversed(prof[:-1])]
    pen.poly(pts2, fill=G)
    pen.poly([(-0.07, 0.48), (-0.03, 0.47), (-0.1, 0.9), (-0.17, 0.9)], fill=Gh)
    pen.poly(pts, outline=OUT, ow=ow)
    pen.poly(ell_pts(0, 1.0, 0.38, 0.06, 0, 0.01, 4), fill=Gs, outline=OUT, ow=ow)
    blob(pen, 0.0, 1.05, 0.08, 0.075, rgb('e39a1c'), ow=ow, seed=5)
    pen.line([(-0.25, 0.86), (0.25, 0.86)], Gs, 0.025, caps=False)
    out = img.resize((w // SS, h // SS), Image.LANCZOS)
    if angle:
        out = out.rotate(math.degrees(angle), resample=Image.BICUBIC, center=(out.width / 2, 0.15 * s), expand=False)
    return out, out.width / 2, 0.15 * s


def heart_pts(cx, cy, r):
    pts = []
    for a in np.linspace(0, 2 * math.pi, 40):
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * r / 16, cy - y * r / 16))
    return pts


# ---------------------------------------------------------------- background helpers
def gradient(w, h, stops):
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, 3))
    pos = [p for p, _ in stops]
    for c in range(3):
        out[:, c] = np.interp(ys, pos, [col[c] for _, col in stops])
    arr = np.repeat(out[:, None, :], w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), 'RGB').convert('RGBA')


def add_glow(base, glow_img, strength=1.0):
    a = np.asarray(base).astype(np.float32)
    g = np.asarray(glow_img.convert('RGB')).astype(np.float32) * strength
    a[..., :3] = 255 - (255 - a[..., :3]) * (1 - g / 255)       # screen blend
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def hill(pen, y0, amp, col, seed, w=BW, ow=0, snowline=None):
    rng = np.random.RandomState(abs(int(seed)) % (2**31))
    ph = rng.rand(4) * 6.28
    fr = [1.3, 2.7, 4.9, 8.1]
    pts = []
    for i in range(81):
        x = -20 + (w + 40) * i / 80
        u = x / w
        y = y0 + amp * sum(math.sin(u * fr[j] * 3.1 + ph[j]) * (0.6 ** j) for j in range(4))
        pts.append((x, y))
    pen.poly(pts + [(w + 40, BH + 40), (-40, BH + 40)], fill=col)
    if snowline:
        pen.line(pts, snowline, 5)
    return pts


def pine(pen, x, base, h, col, shade, snow, seed=0, ow=0, tiers=4, trunk=None):
    rng = np.random.RandomState(abs(int(seed)) % (2**31))
    wbase = h * 0.42
    if trunk:
        pen.poly([(x - h * 0.035, base), (x + h * 0.035, base), (x + h * 0.03, base - h * 0.15), (x - h * 0.03, base - h * 0.15)], fill=trunk)
    for i in range(tiers):
        u0 = i / tiers
        yb = base - h * 0.12 - u0 * h * 0.78
        yt = yb - h * (0.42 - 0.05 * i)
        hw = wbase * (1 - u0 * 0.72)
        j = lambda v: v + rng.uniform(-1, 1) * h * 0.012
        tri = [(j(x - hw), j(yb)), (j(x), yt), (j(x + hw), j(yb))]
        # drooping bottom edge
        bottom = [(x + hw * math.cos(a), yb + h * 0.04 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
        pen.poly([tri[1], tri[2]] + bottom[1:-1] + [tri[0]], fill=col, outline=OUT if ow else None, ow=ow)
        pen.poly([tri[1], (x + hw * 0.15, yb + h * 0.02), tri[2]], fill=shade)
        if snow:
            sw = [(x - hw * 0.92 + 2 * hw * 0.92 * k / 8, yb - h * 0.015 + (h * 0.028 if k % 2 else 0) - abs(k - 4) * h * 0.004) for k in range(9)]
            pen.line(sw, snow, h * 0.035)
            pen.poly([(x - hw * 0.25, yt + (yb - yt) * 0.28), (x, yt - h * 0.005), (x + hw * 0.22, yt + (yb - yt) * 0.25), (x, yt + (yb - yt) * 0.2)], fill=snow)


def bare_tree(pen, x, base, h, col, seed, depth=6, ow=0):
    rng = np.random.RandomState(abs(int(seed)) % (2**31))
    def br(x0, y0, ang, L, w, d):
        x1, y1 = x0 + math.sin(ang) * L, y0 - math.cos(ang) * L
        pen.line([(x0, y0), ((x0 + x1) / 2 + rng.uniform(-1, 1) * L * 0.08, (y0 + y1) / 2), (x1, y1)], col, w)
        if d > 0:
            for k in range(2 if d < depth else 3):
                br(x1, y1, ang + rng.uniform(-0.75, 0.75), L * rng.uniform(0.6, 0.78), w * 0.66, d - 1)
    br(x, base, rng.uniform(-0.08, 0.08), h * 0.3, h * 0.06, depth)


def string_lights(pen, glowpen, p0, p1, sag, n, r, seed=0, colors=None, wire=rgb('2a2640')):
    colors = colors or [rgb('ff4d5e'), rgb('ffd24a'), rgb('4fe08a'), rgb('5ab8ff'), rgb('ff8ad8'), rgb('ffa63d')]
    pts = []
    for i in range(41):
        u = i / 40
        pts.append((p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u + sag * 4 * u * (1 - u)))
    pen.line(pts, wire, max(1.5, r * 0.25))
    bulbs = []
    for i in range(n):
        u = (i + 0.5) / n
        bx = p0[0] + (p1[0] - p0[0]) * u
        by = p0[1] + (p1[1] - p0[1]) * u + sag * 4 * u * (1 - u) + r * 1.1
        c = colors[(i + seed) % len(colors)]
        pen.poly(ell_pts(bx, by, r * 0.7, r, 0, 0.02, i), fill=c)
        pen.circle(bx - r * 0.2, by - r * 0.35, r * 0.25, rgb('ffffff'))
        glowpen.circle(bx, by, r * 2.6, c)
        bulbs.append((bx, by, c))
    return bulbs


def stars(pen, glowpen, n, ymax, seed, w=BW):
    rng = np.random.RandomState(abs(int(seed)) % (2**31))
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, ymax) ** 1.0
        r = rng.choice([1.2, 1.6, 2.2, 3.0], p=[0.5, 0.3, 0.15, 0.05])
        pen.circle(x, y, r, rgb('fff8e6'))
        if r > 2:
            glowpen.circle(x, y, r * 5, rgb('a0a8ff'))


def moon(pen, glowpen, x, y, r):
    glowpen.circle(x, y, r * 3.2, rgb('7f8fd8'))
    glowpen.circle(x, y, r * 1.8, rgb('cdd4ff'))
    pen.circle(x, y, r, rgb('fff6dc'))
    pen.circle(x - r * 0.3, y - r * 0.2, r * 0.18, rgb('f1e6c4'))
    pen.circle(x + r * 0.35, y + r * 0.25, r * 0.12, rgb('f1e6c4'))
    pen.circle(x + r * 0.1, y - r * 0.45, r * 0.08, rgb('f1e6c4'))


def sparkle(pen, x, y, r, col):
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((x + rr * math.sin(a), y - rr * math.cos(a)))
    pen.poly(pts, fill=col)
