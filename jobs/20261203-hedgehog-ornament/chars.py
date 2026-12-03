"""Characters for 'Bramble the Pinecone Ornament': Maya (girl) + Bramble (hedgehog that curls into a pinecone)."""
import sys, math
sys.path.insert(0, '/home/claude/shorts-studio/studio')
import numpy as np
from PIL import Image
from art import Pen, ell_pts, blob, limb, eye, brows, tears, mouth, sprite_canvas, finish_sprite, rgb, OUT, SS

# ------------------------------------------------------------------ Maya
SKIN, SKIN_S = rgb('c98d62'), rgb('a8704a')
HAIR, HAIR_S = rgb('2e1f19'), rgb('1f1410')
BOBBLE = rgb('3fbf7f')
SWEATER, SWEATER_S = rgb('d93a4c'), rgb('b02a3b')
COAT, COAT_S = rgb('f2b632'), rgb('d6951c')
LEGS = rgb('2f5d73')
BOOTS = rgb('6b3f2a')
MITTEN, MITTEN_S = rgb('e02f45'), rgb('a81f33')

# where the hands are, in unit coords (before mirroring), per pose
HANDS = {
    'down': [(-0.2, -0.3), (0.2, -0.3)],
    'reach': [(-0.2, -0.32), (0.26, -1.12)],
    'raise': [(-0.2, -0.32), (0.28, -1.0)],
    'hold': [(-0.07, -0.47), (0.09, -0.47)],
    'cheeks': [(-0.2, -0.62), (0.2, -0.62)],
    'hips': [(-0.25, -0.36), (0.25, -0.36)],
    'offer': [(-0.2, -0.3), (0.36, -0.36)],
    'peek': [(-0.2, -0.56), (0.2, -0.56)],
    'clap': [(-0.03, -0.44), (0.05, -0.46)],
    'mitten': [(-0.26, -0.5), (0.2, -0.62)],
}


def hand_pos(s, x, y, pose, facing=1, which=1, bob=0.0):
    hx, hy = HANDS[pose][which]
    return x + facing * hx * s, y + (hy + bob) * s


def maya(s, t=0.0, facing=1, expr='happy', pose='down', look=(0, 0), blink=False, tear=False, bob=0.0, coat=False, tiptoe=0.0, wu=2.0, hu=1.9):
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.014
    by = bob - tiptoe * 0.06
    top, top_s = (COAT, COAT_S) if coat else (SWEATER, SWEATER_S)
    pen.poly(ell_pts(0, 0, 0.26, 0.045, 0, 0, 1), fill=(20, 10, 40, 70))
    for sx in (-0.075, 0.075):
        limb(pen, (sx, -0.3 + by), (sx * 1.1, -0.07 - tiptoe * 0.04), 0.09, LEGS, ow)
        blob(pen, sx * 1.15 + 0.02, -0.045 - tiptoe * 0.05, 0.075, 0.05 if not tiptoe else 0.06, BOOTS if coat else rgb('f2f2f2'), ow=ow, seed=int(sx * 100) + 3)
    # hair puffs (behind head)
    sw = 0.03 * math.sin(t * 2.5)
    for side in (-1, 1):
        blob(pen, side * 0.24, -0.98 + by + sw * side, 0.15, 0.14, HAIR, ow=ow, shade=HAIR_S, seed=10 + side, jit=0.06)
        blob(pen, side * 0.17, -0.89 + by, 0.045, 0.035, BOBBLE, ow=ow, seed=20 + side)
    blob(pen, 0, -0.75 + by, 0.31, 0.3, HAIR, ow=ow, shade=HAIR_S, seed=2, jit=0.05)
    # body
    blob(pen, 0, -0.37 + by, 0.18 if not coat else 0.2, 0.17, top, ow=ow, shade=top_s, seed=4)
    if coat:
        pen.line([(0, -0.52 + by), (0, -0.22 + by)], COAT_S, 0.012)
        for yy in (-0.46, -0.38, -0.3):
            pen.circle(0.03, yy + by, 0.014, rgb('8a5a20'))
        pen.poly(ell_pts(0, -0.51 + by, 0.13, 0.04, 0, 0, 5), fill=rgb('2f8f9a'))   # scarf
        pen.poly([(0.04, -0.5 + by), (0.1, -0.5 + by), (0.12, -0.36 + by), (0.06, -0.35 + by)], fill=rgb('2f8f9a'), outline=OUT, ow=ow * 0.7)
    else:
        pen.line([(-0.15, -0.36 + by), (0.15, -0.36 + by)], rgb('fbe9d0'), 0.03, caps=False)
        for k in range(5):
            x = -0.12 + k * 0.06
            pen.poly(ell_pts(x, -0.36 + by, 0.012, 0.012, 0, 0, k), fill=rgb('3fbf7f'))
        pen.poly(ell_pts(0, -0.51 + by, 0.08, 0.03, 0, 0, 5), fill=top_s)
    gloves = coat

    def hand(p):
        blob(pen, p[0], p[1], 0.048, 0.048, MITTEN if gloves else SKIN, ow=ow, seed=int(p[0] * 99) % 50 + 30)
    sh_l, sh_r = (-0.14, -0.47 + by), (0.14, -0.47 + by)
    tgt = [(hx, hy + by) for hx, hy in HANDS[pose]]
    late = pose in ('cheeks', 'hold', 'clap', 'peek')

    def draw_arms():
        for shp, tg in ((sh_l, tgt[0]), (sh_r, tgt[1])):
            limb(pen, shp, tg, 0.085, top, ow)
            hand(tg)
    if not late:
        draw_arms()
    # head
    hx, hy = 0, -0.72 + by
    blob(pen, hx, hy, 0.28, 0.27, SKIN, ow=ow, shade=SKIN_S, seed=6)
    # hairline
    pen.poly([(hx - 0.29, hy - 0.04)] + [(hx + 0.29 * math.cos(a), hy - 0.06 - 0.24 * math.sin(a)) for a in np.linspace(math.pi, 0, 20)] +
             [(hx + 0.29, hy - 0.04), (hx + 0.2, hy - 0.14), (hx + 0.05, hy - 0.17), (hx - 0.12, hy - 0.14)], fill=HAIR)
    for i, bx in enumerate((-0.2, -0.08, 0.06, 0.18)):
        pen.poly(ell_pts(bx, hy - 0.16, 0.08, 0.05, 0, 0.06, 40 + i), fill=HAIR)
    pen.line([(-0.14, hy - 0.24), (0.0, hy - 0.27)], rgb('5a4034'), 0.02)
    fx = 0.03
    ey = hy + 0.03
    em = 'blink' if blink else {'curious': 'open', 'happy': 'open', 'joy': 'happy', 'surprised': 'open', 'worried': 'teary', 'gentle': 'gentle',
                                'puzzled': 'open', 'sleepy': 'blink', 'sad': 'teary', 'shh': 'open', 'love': 'happy'}[expr]
    erx, ery = 0.06, (0.085 if expr == 'surprised' else 0.074)
    eye(pen, fx - 0.105, ey, erx, ery, em, look, ow)
    eye(pen, fx + 0.105, ey, erx, ery, em, look, ow)
    if expr == 'puzzled':
        pen.line([(fx - 0.16, ey - 0.1), (fx - 0.05, ey - 0.12)], OUT, ow * 1.6)
        pen.line([(fx + 0.05, ey - 0.15), (fx + 0.16, ey - 0.12)], OUT, ow * 1.6)
    else:
        bk = {'worried': 'worried', 'surprised': 'surprised', 'sad': 'sad', 'shh': 'determined'}.get(expr)
        brows(pen, fx - 0.105, fx + 0.105, ey - 0.12, erx * 0.9, bk, ow * 0.9)
    pen.poly(ell_pts(fx - 0.19, hy + 0.11, 0.05, 0.03, 0, 0, 8), fill=rgb('e98b8b', 200))
    pen.poly(ell_pts(fx + 0.19, hy + 0.11, 0.05, 0.03, 0, 0, 9), fill=rgb('e98b8b', 200))
    pen.line([(fx, hy + 0.08), (fx + 0.012, hy + 0.1)], SKIN_S, 0.016)
    mk = {'curious': 'o', 'happy': 'smile', 'joy': 'big', 'surprised': 'o', 'worried': 'wobble', 'gentle': 'smile', 'puzzled': 'wobble',
          'sleepy': 'smile', 'sad': 'frown', 'shh': 'o', 'love': 'big'}[expr]
    mouth(pen, fx, hy + 0.15, 0.045, mk, ow)
    if tear:
        tears(pen, fx - 0.12, ey + 0.07, 0.04, t)
    if late:
        draw_arms()
    return finish_sprite(img, s, facing, wu, hu)


# ------------------------------------------------------------------ Bramble (hedgehog / pinecone)
CONE, CONE_D, CONE_L = rgb('8a5a34'), rgb('5e3a20'), rgb('b88452')
FACE, FACE_S = rgb('f1d6b4'), rgb('d8b48e')
PAW = rgb('f0a9a0')


def scales(pen, cx, cy, rx, ry, seed=0, ow=0.012, sc=1.0, skip=None):
    """Pinecone-style pointed scales filling an ellipse, drawn top row first so lower rows overlap."""
    rows = 8
    rng = np.random.RandomState(seed)
    for i in range(rows + 1):
        v = -1 + 2 * i / rows
        yy = cy + v * ry * 0.92
        half = rx * math.sqrt(max(0.0, 1 - (v * 0.95) ** 2))
        n = max(2, int(round(half / (rx * 0.16 * sc))))
        for k in range(n + 1):
            xx = cx - half + 2 * half * k / max(n, 1) + (0.5 * (i % 2) - 0.25) * (2 * half / max(n, 1))
            if abs(xx - cx) > half * 1.02:
                continue
            if skip is not None and skip(xx, yy):
                continue
            w = rx * 0.16 * sc
            h = ry * 0.24
            col = [CONE, CONE_L, rgb('9a6a3e')][int(rng.randint(0, 3))]
            pts = [(xx - w, yy - h * 0.2)] + [(xx + w * math.cos(a), yy - h * 0.2 - h * 0.6 * math.sin(a)) for a in np.linspace(math.pi, 0, 8)][1:-1] + [(xx + w, yy - h * 0.2), (xx + w * 0.15, yy + h * 0.75)]
            pen.poly(pts, fill=col, outline=CONE_D, ow=ow * 0.8)
            pen.line([(xx - w * 0.4, yy - h * 0.25), (xx + w * 0.4, yy - h * 0.3)], CONE_L if col != CONE_L else rgb('d3a06a'), ow * 0.8)


def bramble(s, t=0.0, facing=1, open_=1.0, expr='happy', blink=False, shiver=0.0, wiggle=0.0, ribbon=False, hold_mitten=False, paws_up=False, sleep=False, wu=1.5, hu=1.5):
    """open_=0: a pinecone (no face). 0.3..0.6: peeking face. 1: hedgehog sitting with face and paws."""
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.016
    sx = shiver * 0.018 * math.sin(t * 60)
    ang = wiggle * 0.25 * math.sin(t * 14)
    cx, cy = sx, -0.42
    if ribbon:
        pen.line([(cx, cy - 0.42), (cx, -1.35)], rgb('c8243a'), 0.025, caps=False)
    if not ribbon:
        pen.poly(ell_pts(0, 0, 0.34, 0.05, 0, 0, 1), fill=(20, 10, 40, 60))
    if hold_mitten and not sleep:
        pass
    # back body = pinecone
    rx, ry = 0.34 + 0.06 * open_, 0.4 - 0.04 * open_
    body = ell_pts(cx, cy, rx, ry, ang, 0.02, 3)
    if open_ < 0.5:   # teardrop pinecone: pointed bottom, little stem on top
        pts = [(x, y + max(0, (y - cy)) * 0.25 * (1 - 2 * open_)) for x, y in body]
        pen.poly(pts, fill=CONE_D, outline=OUT, ow=ow)
        pen.poly([(cx - 0.03, cy - ry - 0.01), (cx + 0.03, cy - ry - 0.01), (cx + 0.02, cy - ry - 0.08), (cx - 0.02, cy - ry - 0.08)], fill=rgb('6b4a2a'), outline=OUT, ow=ow * 0.7)
    else:
        pen.poly(body, fill=CONE_D, outline=OUT, ow=ow)
    fxc = cx + 0.24 * open_
    face_skip = (lambda x, y: (x - fxc) ** 2 / 0.06 + (y - (cy + 0.06)) ** 2 / 0.05 < 1) if open_ > 0.25 else None
    scales(pen, cx, cy, rx * 0.95, ry * 0.95, seed=5, ow=ow, skip=face_skip)
    if ribbon:   # bow on top
        for side in (-1, 1):
            blob(pen, cx + side * 0.09, cy - ry - 0.04, 0.09, 0.05, rgb('e0304a'), ang=side * 0.4, ow=ow, seed=30 + side)
        pen.circle(cx, cy - ry - 0.04, 0.035, rgb('b81d33'))
    if open_ <= 0.05:
        return finish_sprite(img, s, facing, wu, hu)
    o = min(1.0, open_)
    # face: cream mask with a pointy snout poking out to the right
    fy = cy + 0.08
    blob(pen, fxc, fy, 0.2 * o, 0.19 * o, FACE, ow=ow, shade=FACE_S, seed=7)
    snout = [(fxc + 0.08 * o, fy - 0.07 * o), (fxc + 0.3 * o, fy + 0.02 * o), (fxc + 0.08 * o, fy + 0.11 * o)]
    pen.poly(snout, fill=FACE, outline=OUT, ow=ow)
    pen.poly(ell_pts(fxc + 0.06 * o, fy + 0.02 * o, 0.08 * o, 0.07 * o, 0, 0, 9), fill=FACE)
    pen.poly(ell_pts(fxc + 0.3 * o, fy + 0.02 * o, 0.04 * o, 0.035 * o, 0, 0, 10), fill=rgb('2a1a22'))
    pen.circle(fxc + 0.29 * o, fy + 0.005 * o, 0.012 * o, rgb('ffffff'))
    # ears
    if o > 0.6:
        for ex in (-0.12, 0.05):
            blob(pen, fxc + ex, fy - 0.17, 0.045, 0.045, FACE_S, ow=ow, seed=int(ex * 100) + 50)
            pen.poly(ell_pts(fxc + ex, fy - 0.165, 0.02, 0.02, 0, 0, 3), fill=PAW)
    # eyes
    eopen = o > 0.35
    em = 'blink' if (blink or sleep or not eopen) else {'happy': 'open', 'scared': 'teary', 'joy': 'happy', 'surprised': 'open', 'sad': 'teary', 'shy': 'open'}[expr]
    erx, ery = 0.045 * o, 0.06 * o
    eye(pen, fxc - 0.08 * o, fy - 0.05 * o, erx, ery, em, (0.01, 0), ow * 0.9)
    eye(pen, fxc + 0.06 * o, fy - 0.05 * o, erx * 0.9, ery * 0.95, em, (0.01, 0), ow * 0.9)
    if o > 0.6 and not sleep:
        bk = {'scared': 'worried', 'sad': 'sad', 'surprised': 'surprised'}.get(expr)
        brows(pen, fxc - 0.08, fxc + 0.06, fy - 0.13, 0.035, bk, ow * 0.8)
    pen.poly(ell_pts(fxc - 0.13 * o, fy + 0.05 * o, 0.035 * o, 0.022 * o, 0, 0, 8), fill=rgb('f2a0a8', 220))
    if o > 0.6:
        mk = {'happy': 'smile', 'scared': 'wobble', 'joy': 'big', 'surprised': 'o', 'sad': 'wobble', 'shy': 'smile'}[expr]
        if sleep:
            mk = 'smile'
        mouth(pen, fxc + 0.06, fy + 0.08, 0.03, mk, ow * 0.8)
    if expr in ('scared', 'sad') and o > 0.6 and not sleep:
        tears(pen, fxc - 0.09, fy - 0.01, 0.03, t)
    # paws / feet
    if o > 0.75:
        for k, px in enumerate((-0.12, 0.12)):
            blob(pen, cx + px + 0.05, -0.04, 0.06, 0.035, PAW, ow=ow, seed=60 + k)
        if hold_mitten:
            blob(pen, fxc - 0.02, cy + 0.27, 0.2, 0.13, MITTEN, ang=-0.2, ow=ow, shade=MITTEN_S, seed=70)
            pen.line([(fxc - 0.17, cy + 0.33), (fxc + 0.12, cy + 0.27)], rgb('f8e6e6'), 0.03)
        if paws_up:
            for k, px in enumerate((-0.03, 0.08)):
                blob(pen, fxc + px, fy + 0.2, 0.04, 0.045, PAW, ow=ow, seed=62 + k)
        elif hold_mitten:
            for k, px in enumerate((-0.12, 0.1)):
                blob(pen, fxc + px, cy + 0.2, 0.04, 0.04, PAW, ow=ow, seed=64 + k)
    return finish_sprite(img, s, facing, wu, hu)


def mitten_bed(s, t=0.0, sleeper=True, awake=False):
    """Red mitten hung as a little hammock (two ribbons up to a branch) with Bramble asleep inside."""
    img, pen = sprite_canvas(s, 1.8, 1.9)
    ow = 0.016
    sway = 0.03 * math.sin(t * 1.6)
    for side in (-1, 1):
        pen.line([(side * 0.36 + sway, -0.42), (side * 0.2, -1.55)], rgb('c8243a'), 0.02, caps=False)
    if sleeper:
        hb, ax, ay = bramble(s * 0.62, t, 1, 1.0, 'happy' if awake else 'happy', sleep=not awake, wu=1.5, hu=1.5)
        img.alpha_composite(hb.resize((hb.width * SS, hb.height * SS)), (int(img.width / 2 - ax * SS + 0.05 * s * SS + sway * s * SS), int(img.height - 0.12 * s * SS - 0.26 * s * SS - ay * SS)))
    # mitten (front), opening at the top
    pts = ell_pts(sway, -0.32, 0.42, 0.2, 0, 0.03, 4)
    pts = [(x, max(y, -0.38)) for x, y in pts]
    pen.poly(pts, fill=MITTEN, outline=OUT, ow=ow)
    blob(pen, 0.38 + sway, -0.42, 0.1, 0.09, MITTEN, ang=0.6, ow=ow, shade=MITTEN_S, seed=5)   # thumb
    pen.poly([(-0.42 + sway, -0.42), (-0.3 + sway, -0.42), (-0.3 + sway, -0.18), (-0.42 + sway, -0.2)], fill=rgb('f8e6e6'), outline=OUT, ow=ow)   # cuff
    for k in range(4):
        pen.line([(-0.2 + k * 0.12 + sway, -0.34), (-0.15 + k * 0.12 + sway, -0.2)], MITTEN_S, 0.012)
    return finish_sprite(img, s, 1, 1.8, 1.9)
