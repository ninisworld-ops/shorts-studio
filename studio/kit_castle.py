"""Characters and sets for 'The Boy Who Opened a Forbidden Door'."""
import sys, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from art import (Pen, ell_pts, blob, limb, eye, brows, tears, mouth, sprite_canvas, finish_sprite, rgb, OUT, SS,
                 gradient, sparkle, heart_pts)

BW, BH = 1210, 2150
SKIN, SKIN_S = rgb('f6cfae'), rgb('e3ad88')
HAIR, HAIR_S = rgb('c4642c'), rgb('9c4a1e')
TUNIC, TUNIC_S = rgb('4f8f52'), rgb('3a6e3e')
PANTS, BOOT = rgb('7a5a3c'), rgb('5a3a26')
GOLD, GOLD_S, GOLD_D, GOLD_B = rgb('efb83c'), rgb('c48a1e'), rgb('9a6510'), rgb('fbe39a')
FONT_RUNE = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'assets', 'fonts', 'baloo-2-latin-700-normal.ttf')


# ---------------------------------------------------------------- Oliver
def oliver(s, t=0.0, facing=1, expr='curious', pose='down', look=(0, 0), blink=False, tear=False, bob=0.0, lean=0.0, key_glow=0.0, wu=2.0, hu=1.7):
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.014
    by = bob
    pen.poly(ell_pts(0, 0, 0.25, 0.045, 0, 0, 1), fill=(20, 10, 30, 70))
    lx = lean
    for sx in (-0.07, 0.07):
        limb(pen, (sx + lx * 0.3, -0.3 + by), (sx * 1.1, -0.08), 0.085, PANTS, ow)
        blob(pen, sx * 1.15 + 0.03, -0.045, 0.075, 0.05, BOOT, ow=ow, seed=int(sx * 100) + 3)
    # satchel strap behind
    blob(pen, -0.16 + lx, -0.33 + by, 0.07, 0.06, rgb('8a5a32'), ow=ow, seed=9)
    blob(pen, lx * 0.6, -0.38 + by, 0.17, 0.16, TUNIC, ow=ow, shade=TUNIC_S, seed=4)
    pen.line([(-0.15 + lx * 0.6, -0.3 + by), (0.15 + lx * 0.6, -0.31 + by)], rgb('6b4423'), 0.035, caps=False)
    pen.circle(0.02 + lx * 0.6, -0.305 + by, 0.025, rgb('e8c25a'))
    pen.line([(0.1 + lx * 0.6, -0.5 + by), (-0.14 + lx * 0.6, -0.33 + by)], rgb('8a5a32'), 0.025)
    sh_l, sh_r = (-0.13 + lx * 0.7, -0.47 + by), (0.13 + lx * 0.7, -0.47 + by)
    tg = {'down': [(-0.2, -0.3), (0.2, -0.3)], 'reach': [(-0.2, -0.3), (0.36, -0.5)], 'back': [(-0.05, -0.62), (0.2, -0.66)],
          'key': [(-0.2, -0.3), (0.28, -0.72)], 'cheer': [(-0.3, -0.95), (0.3, -0.95)], 'wave': [(-0.2, -0.3), (0.3, -0.9 + 0.05 * math.sin(t * 9))],
          'ear': [(-0.2, -0.3), (0.24, -0.55)]}[pose]
    tg = [(x + lx * 0.7, y + by) for x, y in tg]
    late = pose in ('back',)
    def arms():
        for shp, tp in ((sh_l, tg[0]), (sh_r, tg[1])):
            limb(pen, shp, tp, 0.075, TUNIC, ow)
            blob(pen, tp[0], tp[1], 0.045, 0.045, SKIN, ow=ow, seed=int(abs(tp[0]) * 99) % 40 + 30)
    if not late:
        arms()
    if pose == 'key':
        kx, ky = tg[1]
        pen.line([(kx, ky - 0.02), (kx, ky - 0.2)], rgb('6fd8ff'), 0.03)
        pen.poly(ell_pts(kx, ky - 0.24, 0.05, 0.05, 0, 0, 3), fill=rgb('9fe8ff'), outline=OUT, ow=ow)
        pen.circle(kx, ky - 0.24, 0.02, rgb('2a4a7a'))
        pen.poly([(kx, ky - 0.08), (kx + 0.05, ky - 0.08), (kx + 0.05, ky - 0.05), (kx, ky - 0.05)], fill=rgb('6fd8ff'))
        blob(pen, kx, ky, 0.045, 0.045, SKIN, ow=ow, seed=77)
    # head
    hx, hy = lx, -0.72 + by
    # hair back tufts
    for i, (dx, dy, a) in enumerate([(-0.26, -0.05, -0.8), (0.26, -0.06, 0.8), (-0.18, -0.2, -0.4), (0.2, -0.2, 0.4), (0.0, -0.27, 0.0)]):
        pen.poly([(hx + dx - 0.08, hy + dy + 0.04), (hx + dx + math.sin(a) * 0.14, hy + dy - math.cos(a) * 0.14 - 0.02), (hx + dx + 0.08, hy + dy + 0.04)], fill=HAIR, outline=OUT, ow=ow)
    blob(pen, hx, hy, 0.28, 0.26, SKIN, ow=ow, shade=SKIN_S, seed=6)
    for sx in (-1, 1):
        blob(pen, hx + sx * 0.28, hy + 0.02, 0.045, 0.06, SKIN, ow=ow, seed=60 + sx)
    blob(pen, hx, hy - 0.15, 0.29, 0.13, HAIR, ow=ow, seed=7)
    for i, (bx, a) in enumerate(((-0.16, -0.4), (-0.05, -0.1), (0.07, 0.2), (0.18, 0.5))):
        pen.poly([(hx + bx - 0.07, hy - 0.16), (hx + bx + math.sin(a) * 0.1, hy - 0.04), (hx + bx + 0.07, hy - 0.16)], fill=HAIR)
    pen.line([(hx - 0.1, hy - 0.22), (hx + 0.03, hy - 0.24)], rgb('e08a4a'), 0.02)
    fx = hx + 0.03
    ey = hy + 0.03
    em = 'blink' if blink else {'curious': 'open', 'worried': 'teary', 'scared': 'teary', 'determined': 'open', 'shock': 'open', 'joy': 'happy',
                                'gentle': 'open', 'listen': 'open', 'surprised': 'open', 'happy': 'open'}[expr]
    erx, ery = 0.06, (0.085 if expr in ('shock', 'surprised', 'scared') else 0.072)
    eye(pen, fx - 0.1, ey, erx, ery, em, look, ow)
    eye(pen, fx + 0.1, ey, erx, ery, em, look, ow)
    bk = {'worried': 'worried', 'scared': 'surprised', 'determined': 'determined', 'shock': 'surprised', 'listen': 'worried', 'surprised': 'surprised'}.get(expr)
    brows(pen, fx - 0.1, fx + 0.1, ey - 0.12, erx * 0.9, bk, ow)
    for sx in (-0.18, 0.18):
        pen.poly(ell_pts(fx + sx, hy + 0.11, 0.045, 0.026, 0, 0, 8), fill=rgb('f2a28c'))
    for k in range(3):
        pen.circle(fx - 0.16 + k * 0.03, hy + 0.08 + (k % 2) * 0.015, 0.008, rgb('c98a5a'))
        pen.circle(fx + 0.12 + k * 0.03, hy + 0.08 + (k % 2) * 0.015, 0.008, rgb('c98a5a'))
    mk = {'curious': 'o', 'worried': 'wobble', 'scared': 'wobble', 'determined': 'smile', 'shock': 'o', 'joy': 'big', 'gentle': 'smile',
          'listen': 'frown', 'surprised': 'o', 'happy': 'smile'}[expr]
    if expr == 'shock':
        pen.poly(ell_pts(fx, hy + 0.17, 0.05, 0.07, 0, 0.02, 3), fill=rgb('6e2433'), outline=OUT, ow=ow)
    else:
        mouth(pen, fx, hy + 0.15, 0.045, mk, ow)
    if tear:
        tears(pen, fx - 0.12, ey + 0.07, 0.04, t)
    if late:
        arms()
    return finish_sprite(img, s, facing, wu, hu)


# ---------------------------------------------------------------- Dragon
EYE_U = (0.5, -0.81)


def dragon(s, t=0.0, facing=-1, expr='fierce', head=(0.0, 0.0), jaw=0.0, chain=1.0, chain_fall=0.0, lock_open=False, glow=0.0, wu=2.4, hu=1.45):
    """Gigantic golden dragon, side view facing right in units (mirrored when facing=-1). Returns ((img,ax,ay), eye_pos)."""
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.008
    br = 0.004 * math.sin(t * 1.6)  # breathing
    pen.poly(ell_pts(-0.1, 0, 0.75, 0.06, 0, 0, 1), fill=(10, 5, 20, 80))
    # tail
    tail = [(-0.45, -0.15), (-0.7, -0.08), (-0.9, -0.12), (-1.0, -0.25), (-0.95, -0.36)]
    for k in range(len(tail) - 1):
        limb(pen, tail[k], tail[k + 1], 0.16 * (1 - k / 5), GOLD_S, ow)
    pen.poly([(-0.95, -0.36), (-1.02, -0.47), (-0.88, -0.4)], fill=GOLD_D, outline=OUT, ow=ow)
    # far wing
    pen.poly([(-0.05, -0.5), (-0.3, -1.05), (-0.45, -0.92), (-0.62, -0.85), (-0.7, -0.6), (-0.4, -0.5)], fill=rgb('b87a1c'), outline=OUT, ow=ow)
    # far legs
    limb(pen, (0.2, -0.3), (0.28, -0.05), 0.1, GOLD_D, ow)
    # body
    blob(pen, -0.12, -0.33 + br, 0.48, 0.27 + br, GOLD, ow=ow, shade=GOLD_S, seed=11, jit=0.015)
    pen.poly(ell_pts(-0.05, -0.2 + br, 0.36, 0.11, 0.02, 0.02, 12), fill=GOLD_B)
    for k in range(7):
        x = -0.35 + k * 0.1
        pen.line([(x, -0.27), (x + 0.02, -0.12)], rgb('e2c06a'), 0.008, caps=False)
    # scales hint
    rng = np.random.RandomState(4)
    for k in range(26):
        x, y = rng.uniform(-0.5, 0.25), rng.uniform(-0.55, -0.32)
        pen.line([(x - 0.025, y), (x, y + 0.02), (x + 0.025, y)], GOLD_S, 0.006, caps=False)
    # haunch + back leg
    blob(pen, -0.38, -0.27, 0.2, 0.19, GOLD, ow=ow, shade=GOLD_S, seed=13)
    limb(pen, (-0.36, -0.15), (-0.3, -0.04), 0.12, GOLD, ow)
    for k in range(3):
        pen.poly([(-0.36 + k * 0.05, -0.02), (-0.33 + k * 0.05, 0.02), (-0.31 + k * 0.05, -0.02)], fill=rgb('f5f0e0'), outline=OUT, ow=ow * 0.6)
    # near wing (folded)
    pen.poly([(0.05, -0.52), (-0.18, -1.12), (-0.3, -0.98), (-0.48, -0.95), (-0.58, -0.68), (-0.3, -0.52)], fill=rgb('d99a2b'), outline=OUT, ow=ow)
    for (x2, y2) in [(-0.3, -0.98), (-0.48, -0.95), (-0.58, -0.68)]:
        pen.line([(0.0, -0.55), (x2, y2)], rgb('a86f18'), 0.012)
    # spikes along back
    for k in range(6):
        x = -0.45 + k * 0.1
        y = -0.58 - 0.03 * math.sin(k)
        pen.poly([(x - 0.035, y + 0.02), (x, y - 0.07), (x + 0.035, y + 0.02)], fill=rgb('e0704a'), outline=OUT, ow=ow * 0.7)
    # neck
    hx, hy = 0.5 + head[0], -0.84 + head[1]
    n0 = (0.18, -0.45)
    nm = ((n0[0] + hx) / 2 + 0.04, (n0[1] + hy) / 2 - 0.04)
    limb(pen, n0, nm, 0.2, GOLD, ow)
    limb(pen, nm, (hx - 0.06, hy + 0.04), 0.17, GOLD, ow)
    pen.line([n0, nm], GOLD_B, 0.08)
    pen.line([nm, (hx - 0.04, hy + 0.08)], GOLD_B, 0.06)
    # front leg
    limb(pen, (0.12, -0.28), (0.2, -0.04), 0.12, GOLD, ow)
    for k in range(3):
        pen.poly([(0.16 + k * 0.045, -0.02), (0.19 + k * 0.045, 0.025), (0.21 + k * 0.045, -0.02)], fill=rgb('f5f0e0'), outline=OUT, ow=ow * 0.6)
    # chain around neck
    if chain > 0:
        cx, cy = nm
        a = int(255 * chain)
        drop = chain_fall
        for k in range(9):
            u = k / 8
            lx = cx - 0.16 + 0.32 * u
            ly = cy + 0.03 + 0.06 * math.sin(u * math.pi) + drop * (0.4 + 0.5 * u) + drop * drop * 0.3
            pen.poly(ell_pts(lx, ly, 0.035, 0.022, 0.4 * (-1) ** k + drop * 2, 0, k), fill=rgb('8e94a3'), outline=OUT, ow=ow * 0.8)
            pen.poly(ell_pts(lx, ly, 0.02, 0.009, 0.4 * (-1) ** k + drop * 2, 0, k), fill=rgb('5a5f6c'))
        # padlock
        px, py = cx, cy + 0.13 + drop * 0.9
        pen.line([(px - 0.03, py - 0.04), (px - 0.03 - (0.03 if lock_open else 0), py - 0.08), (px + 0.03 - (0.03 if lock_open else 0), py - 0.08), (px + 0.03, py - 0.04 - (0.03 if lock_open else 0))], rgb('7a7f8c'), 0.016)
        pen.poly([(px - 0.06, py - 0.04), (px + 0.06, py - 0.04), (px + 0.06, py + 0.06), (px - 0.06, py + 0.06)], fill=rgb('6a6f7c'), outline=OUT, ow=ow)
        pen.circle(px, py + 0.005, 0.014, rgb('1a1a24'))
        pen.poly([(px - 0.006, py + 0.005), (px + 0.006, py + 0.005), (px + 0.004, py + 0.04), (px - 0.004, py + 0.04)], fill=rgb('1a1a24'))
    # horns: thick tapered curves sweeping back
    for (dx, dy, L, col) in ((-0.07, -0.07, 0.26, rgb('6e4a2a')), (-0.02, -0.1, 0.3, rgb('8a5e36'))):
        cpts = [(hx + dx - L * 1.05 * u, hy + dy - L * 0.55 * math.sin(u * 2.2)) for u in np.linspace(0, 1, 10)]
        left, right = [], []
        for i, (x, y) in enumerate(cpts):
            x2, y2 = cpts[min(i + 1, 9)]
            x1, y1 = cpts[max(i - 1, 0)]
            nx, ny = -(y2 - y1), (x2 - x1)
            nn = math.hypot(nx, ny) + 1e-6
            w = 0.035 * (1 - i / 9) + 0.003
            left.append((x + nx / nn * w, y + ny / nn * w)); right.append((x - nx / nn * w, y - ny / nn * w))
        pen.poly(left + right[::-1], fill=col, outline=OUT, ow=ow)
    # jaw (hinged, opens downward)
    ja = jaw * 0.5
    if jaw > 0.05:
        pen.poly(ell_pts(hx + 0.13, hy + 0.08 + 0.04 * jaw, 0.13, 0.05 + 0.04 * jaw, ja * 0.5, 0, 9), fill=rgb('5b1530'))
        for k in range(4):
            x = hx + 0.06 + k * 0.055
            pen.poly([(x - 0.014, hy + 0.06), (x + 0.014, hy + 0.06), (x, hy + 0.095)], fill=rgb('ffffff'))
    blob(pen, hx + 0.12 + 0.02 * math.sin(ja), hy + 0.085 + 0.12 * math.sin(ja), 0.15, 0.045, GOLD_S, ang=ja, ow=ow, seed=23, jit=0.01)
    # skull + snout
    blob(pen, hx, hy, 0.17, 0.13, GOLD, ow=ow, shade=GOLD_S, seed=21, jit=0.015)
    blob(pen, hx + 0.16, hy + 0.025, 0.15, 0.08, GOLD, ow=ow, shade=GOLD_S, seed=22, jit=0.015)
    pen.poly(ell_pts(hx + 0.27, hy + 0.0, 0.02, 0.012, 0.3, 0, 1), fill=rgb('5a3510'))
    pen.line([(hx + 0.05, hy + 0.08), (hx + 0.3, hy + 0.06)], OUT, 0.008)
    # frill
    for k in range(3):
        pen.poly([(hx - 0.14, hy - 0.02 + k * 0.05), (hx - 0.26, hy - 0.05 + k * 0.07), (hx - 0.13, hy + 0.02 + k * 0.05)], fill=rgb('e0704a'), outline=OUT, ow=ow * 0.7)
    # eye
    ex, ey = hx + 0.0, hy - 0.03
    if expr == 'closed':
        pen.line([(ex - 0.05, ey), (ex + 0.05, ey + 0.01)], OUT, 0.012)
    else:
        pen.poly(ell_pts(ex, ey, 0.058, 0.048, 0.1, 0.01, 30), fill=rgb('e8fbff'), outline=OUT, ow=ow)
        pen.poly(ell_pts(ex + 0.006, ey, 0.042, 0.042, 0, 0.0, 31), fill=rgb('41c8ff'))
        pw = 0.008 if expr == 'fierce' else 0.016
        pen.poly(ell_pts(ex + 0.008, ey, pw, 0.036, 0, 0, 32), fill=rgb('0b1a2e'))
        pen.circle(ex - 0.014, ey - 0.016, 0.011, rgb('ffffff'))
        if expr == 'gentle':
            pen.poly([(ex - 0.07, ey - 0.06), (ex + 0.07, ey - 0.06), (ex + 0.07, ey - 0.012), (ex - 0.07, ey - 0.02)], fill=GOLD)
            pen.line([(ex - 0.065, ey - 0.02), (ex + 0.065, ey - 0.012)], OUT, 0.01)
        if expr == 'sad':
            tears(pen, ex + 0.01, ey + 0.05, 0.02, t)
    # brow ridge
    if expr == 'fierce':
        pen.line([(ex - 0.08, ey - 0.07), (ex + 0.08, ey - 0.03)], OUT, 0.018)
    elif expr == 'sad':
        pen.line([(ex - 0.08, ey - 0.04), (ex + 0.08, ey - 0.08)], OUT, 0.014)
    else:
        pen.line([(ex - 0.08, ey - 0.065), (ex + 0.08, ey - 0.065)], OUT, 0.012)
    out = finish_sprite(img, s, facing, wu, hu)
    e = (ex * s * facing, ey * s)
    nose = ((hx + 0.29) * s * facing, (hy + 0.0) * s)
    lock = (nm[0] * s * facing, (nm[1] + 0.13 + chain_fall * 0.9) * s)
    return out, dict(eye=e, nose=nose, lock=lock, head=(hx * s * facing, hy * s))


# ---------------------------------------------------------------- Prince
def prince(s, t=0.0, facing=1, expr='gentle', blink=False, wu=1.6, hu=1.5):
    img, pen = sprite_canvas(s, wu, hu)
    ow = 0.012
    pen.poly(ell_pts(0, 0, 0.22, 0.04, 0, 0, 1), fill=(20, 10, 30, 60))
    sw = 0.03 * math.sin(t * 2)
    pen.poly([(-0.16, -0.85), (0.16, -0.85), (0.3 + sw, -0.05), (-0.3 + sw, -0.05)], fill=rgb('c8283c'), outline=OUT, ow=ow)
    for sx in (-0.06, 0.06):
        limb(pen, (sx, -0.42), (sx, -0.06), 0.075, rgb('f2efe6'), ow)
        blob(pen, sx * 1.2 + 0.02, -0.04, 0.065, 0.04, rgb('6b4423'), ow=ow, seed=3)
    blob(pen, 0, -0.6, 0.16, 0.22, rgb('fbf3dc'), ow=ow, shade=rgb('e8d7a8'), seed=4)
    pen.line([(0, -0.8), (0, -0.4)], GOLD, 0.03, caps=False)
    pen.line([(-0.14, -0.45), (0.14, -0.45)], GOLD, 0.035, caps=False)
    for sx in (-1, 1):
        limb(pen, (sx * 0.14, -0.76), (sx * 0.2, -0.48), 0.065, rgb('fbf3dc'), ow)
        blob(pen, sx * 0.2, -0.46, 0.035, 0.035, SKIN, ow=ow, seed=5)
    hx, hy = 0, -1.02
    blob(pen, hx, hy - 0.02, 0.2, 0.2, rgb('f2cf6a'), ow=ow, seed=6)
    blob(pen, hx, hy, 0.17, 0.18, SKIN, ow=ow, shade=SKIN_S, seed=7)
    blob(pen, hx, hy - 0.13, 0.19, 0.08, rgb('f2cf6a'), ow=ow, seed=8)
    pen.poly([(-0.14, -1.18), (-0.14, -1.28), (-0.08, -1.22), (0, -1.31), (0.08, -1.22), (0.14, -1.28), (0.14, -1.18)], fill=GOLD, outline=OUT, ow=ow)
    pen.circle(0, -1.22, 0.02, rgb('41c8ff'))
    em = 'blink' if blink else ('happy' if expr == 'joy' else 'open')
    eye(pen, -0.06, hy + 0.01, 0.035, 0.045, em, (0, 0), ow)
    eye(pen, 0.06, hy + 0.01, 0.035, 0.045, em, (0, 0), ow)
    mouth(pen, 0, hy + 0.09, 0.035, 'smile', ow)
    return finish_sprite(img, s, facing, wu, hu)


# ---------------------------------------------------------------- sets
def _bricks(p, x0, y0, x1, y1, col, line, bw=90, bh=44, seed=0):
    rng = np.random.RandomState(seed)
    p.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=col)
    y = y0
    r = 0
    while y < y1:
        off = (bw / 2) * (r % 2)
        x = x0 - off
        while x < x1:
            if rng.rand() < 0.3:
                c2 = tuple(int(v * rng.uniform(0.9, 1.08)) for v in col[:3]) + (255,)
                p.poly([(max(x, x0) + 3, y + 3), (min(x + bw, x1) - 3, y + 3), (min(x + bw, x1) - 3, y + bh - 3), (max(x, x0) + 3, y + bh - 3)], fill=c2)
            p.line([(x, y), (x, min(y + bh, y1))], line, 2.5, caps=False)
            x += bw
        p.line([(x0, y), (x1, y)], line, 2.5, caps=False)
        y += bh; r += 1


def tower(p, x, base, w, h, col, shade, roof=None, seed=0, broken=False):
    p.poly([(x - w / 2, base), (x + w / 2, base), (x + w / 2, base - h), (x - w / 2, base - h)], fill=col, outline=OUT, ow=3)
    p.poly([(x + w * 0.15, base), (x + w / 2, base), (x + w / 2, base - h), (x + w * 0.15, base - h)], fill=shade)
    n = 5
    for k in range(n):
        if broken and k in (1, 3):
            continue
        cx = x - w / 2 + (k + 0.5) * w / n
        p.poly([(cx - w / n * 0.35, base - h), (cx + w / n * 0.35, base - h), (cx + w / n * 0.35, base - h - w * 0.15), (cx - w / n * 0.35, base - h - w * 0.15)], fill=col, outline=OUT, ow=2)
    if roof:
        p.poly([(x - w * 0.6, base - h), (x, base - h - w * 1.1), (x + w * 0.6, base - h)], fill=roof, outline=OUT, ow=3)
    p.poly([(x - w * 0.08, base - h * 0.62), (x + w * 0.08, base - h * 0.62), (x + w * 0.08, base - h * 0.5), (x - w * 0.08, base - h * 0.5)], fill=rgb('1a1426'))


def castle_silhouette(p, cx, base, sc, col, shade, roof, broken=False, gate=True):
    tower(p, cx - 260 * sc, base, 150 * sc, 560 * sc, col, shade, roof, broken=broken)
    tower(p, cx + 260 * sc, base, 150 * sc, 520 * sc, col, shade, roof, broken=broken)
    p.poly([(cx - 200 * sc, base), (cx + 200 * sc, base), (cx + 200 * sc, base - 330 * sc), (cx - 200 * sc, base - 330 * sc)], fill=col, outline=OUT, ow=3)
    tower(p, cx, base - 300 * sc, 170 * sc, 420 * sc, col, shade, roof, broken=broken)
    if gate:
        pts = [(cx - 90 * sc, base)] + [(cx + 90 * sc * math.cos(a), base - 160 * sc - 90 * sc * math.sin(a)) for a in np.linspace(math.pi, 0, 20)] + [(cx + 90 * sc, base)]
        p.poly(pts, fill=rgb('1a1220'), outline=OUT, ow=3)


def village():
    img = gradient(BW * SS, BH * SS, [(0, rgb('3b3a7a')), (0.3, rgb('a05a8a')), (0.52, rgb('f09a6a')), (0.62, rgb('ffd59a')), (1, rgb('ffd59a'))])
    p = Pen(img, SS)
    p.circle(840, 1180, 120, rgb('fff0c0'))
    # far hill with castle
    pts = [(x, 1200 - 260 * math.exp(-((x - 900) / 300) ** 2)) for x in np.linspace(-20, BW + 20, 40)]
    p.poly(pts + [(BW + 20, BH), (-20, BH)], fill=rgb('8a6aa8'))
    castle_silhouette(p, 900, 950, 0.5, rgb('6d5590'), rgb('5d4880'), rgb('5d4880'), broken=True)
    hill_pts = [(x, 1450 + 40 * math.sin(x / 180)) for x in np.linspace(-20, BW + 20, 40)]
    p.poly(hill_pts + [(BW + 20, BH), (-20, BH)], fill=rgb('7fae5a'))
    # cottages
    rng = np.random.RandomState(2)
    for (x, y, s, roofc) in [(170, 1520, 1.0, 'b8453a'), (470, 1480, 0.8, 'c9783a'), (1040, 1530, 1.05, '8a5a9a'), (760, 1470, 0.7, 'b8453a')]:
        w, h = 220 * s, 170 * s
        p.poly([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y - h), (x - w / 2, y - h)], fill=rgb('f2e2c4'), outline=OUT, ow=3)
        p.poly([(x - w * 0.62, y - h), (x, y - h - 150 * s), (x + w * 0.62, y - h)], fill=rgb(roofc), outline=OUT, ow=3)
        p.poly([(x - 25 * s, y), (x + 25 * s, y), (x + 25 * s, y - 70 * s), (x - 25 * s, y - 70 * s)], fill=rgb('6b4423'), outline=OUT, ow=2)
        for dx in (-70, 70):
            p.poly([(x + dx * s - 22 * s, y - 110 * s), (x + dx * s + 22 * s, y - 110 * s), (x + dx * s + 22 * s, y - 70 * s), (x + dx * s - 22 * s, y - 70 * s)], fill=rgb('ffd36b'), outline=OUT, ow=2)
        p.poly([(x + w * 0.25, y - h - 60 * s), (x + w * 0.38, y - h - 60 * s), (x + w * 0.38, y - h - 150 * s), (x + w * 0.25, y - h - 150 * s)], fill=rgb('8a6a5a'), outline=OUT, ow=2)
    # path
    p.poly([(520, 1560), (690, 1560), (900, BH), (300, BH)], fill=rgb('d9b889'))
    for k in range(40):
        y = rng.uniform(1580, BH); xm = 605 + (y - 1560) * 0.0
        half = 85 + (y - 1560) * 0.5
        p.poly(ell_pts(rng.uniform(605 - half, 605 + half), y, 22 + (y - 1560) * 0.02, 10 + (y - 1560) * 0.01, 0, 0.1, k), fill=rgb('c7a274'))
    for (x, y, h) in [(60, 1650, 380), (1150, 1700, 420)]:
        p.poly(ell_pts(x, y - h * 0.65, h * 0.35, h * 0.4, 0, 0.06, int(x)), fill=rgb('4f8a42'), outline=OUT, ow=3)
        p.poly([(x - 18, y), (x + 18, y), (x + 14, y - h * 0.35), (x - 14, y - h * 0.35)], fill=rgb('6b4423'), outline=OUT, ow=3)
    return img.resize((BW, BH), Image.LANCZOS).convert('RGB')


def castle_ext(day=False):
    if day:
        img = gradient(BW * SS, BH * SS, [(0, rgb('ffcf6a')), (0.4, rgb('ffe7a8')), (0.7, rgb('fff3d6')), (1, rgb('fff3d6'))])
    else:
        img = gradient(BW * SS, BH * SS, [(0, rgb('1b1a44')), (0.4, rgb('4a3a7a')), (0.68, rgb('8a6aa0')), (1, rgb('8a6aa0'))])
    p = Pen(img, SS)
    if not day:
        p.circle(250, 330, 70, rgb('f6efd8'))
        rng = np.random.RandomState(1)
        for k in range(60):
            p.circle(rng.uniform(0, BW), rng.uniform(0, 900), rng.uniform(1.2, 2.6), rgb('fff6dc'))
    col, sh, roof = (rgb('b9b2c8'), rgb('9a92ae'), rgb('5b4a8a')) if not day else (rgb('e8dcc0'), rgb('cfbf9e'), rgb('3a5aa8'))
    castle_silhouette(p, 605, 1560, 1.55, col, sh, roof, broken=not day, gate=False)
    # gate opening (door drawn per frame)
    pts = [(605 - 150, 1560)] + [(605 + 150 * math.cos(a), 1560 - 260 - 150 * math.sin(a)) for a in np.linspace(math.pi, 0, 24)] + [(605 + 150, 1560)]
    p.poly(pts, fill=rgb('140c1c') if not day else rgb('fff1b8'), outline=OUT, ow=4)
    if not day:
        rng = np.random.RandomState(5)
        for k in range(40):  # ivy
            x, y = rng.uniform(150, 1060), rng.uniform(900, 1550)
            p.poly(ell_pts(x, y, 22, 14, rng.uniform(0, 3), 0.1, k), fill=rgb('3f7a4a'))
    else:
        for x in (330, 880):
            p.line([(x, 700), (x, 1000)], rgb('6b4423'), 6)
            p.poly([(x, 700), (x + 120, 730), (x, 790)], fill=rgb('c8283c'), outline=OUT, ow=3)
    p.poly([(0, 1560), (BW, 1560), (BW, BH), (0, BH)], fill=rgb('7a7a6a') if not day else rgb('c9b48a'))
    for k in range(10):
        y = 1580 + k ** 1.6 * 12
        p.line([(0, y), (BW, y)], rgb('5f5f52') if not day else rgb('a8946a'), 3)
    if day:
        p.poly([(455, 1560), (755, 1560), (1000, BH), (210, BH)], fill=rgb('e2cc98'))
    return img.resize((BW, BH), Image.LANCZOS).convert('RGB')


def corridor():
    img = gradient(BW * SS, BH * SS, [(0, rgb('2a2438')), (1, rgb('2a2438'))])
    p = Pen(img, SS)
    _bricks(p, 0, 0, BW, 1600, rgb('5a5470'), rgb('3a3450'), seed=3)
    # golden door frame (door leaf drawn per frame)
    p.poly([(300, 1600), (300, 760)] + [(605 + 305 * math.cos(a), 760 - 305 * math.sin(a) * 0.9) for a in np.linspace(math.pi, 0, 30)] + [(910, 760), (910, 1600)], fill=rgb('7a5a2a'), outline=OUT, ow=5)
    p.poly([(340, 1600), (340, 770)] + [(605 + 265 * math.cos(a), 770 - 265 * math.sin(a) * 0.9) for a in np.linspace(math.pi, 0, 30)] + [(870, 770), (870, 1600)], fill=rgb('0c0812'))
    # torches
    for x in (130, 1080):
        p.poly([(x - 18, 900), (x + 18, 900), (x + 10, 1000), (x - 10, 1000)], fill=rgb('5a3a26'), outline=OUT, ow=3)
        p.poly([(x - 30, 900), (x + 30, 900), (x + 22, 880), (x - 22, 880)], fill=rgb('8a8f9c'), outline=OUT, ow=2)
    # floor
    p.poly([(0, 1600), (BW, 1600), (BW, BH), (0, BH)], fill=rgb('4a4458'))
    for k in range(-8, 9):
        p.line([(605 + k * 70, 1600), (605 + k * 260, BH)], rgb('36304a'), 3)
    for k in range(8):
        y = 1600 + k ** 1.7 * 11
        p.line([(0, y), (BW, y)], rgb('36304a'), 3)
    # cobwebs
    for (cx, cy, sgn) in ((0, 0, 1), (BW, 0, -1)):
        for k in range(5):
            a = (k / 4) * math.pi / 2
            p.line([(cx, cy), (cx + sgn * 220 * math.cos(a), cy + 220 * math.sin(a))], (200, 200, 220, 255), 1.5)
        for r in (70, 140, 210):
            pts = [(cx + sgn * r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)]
            p.line(pts, (200, 200, 220, 255), 1.5)
    return img.resize((BW, BH), Image.LANCZOS).convert('RGB')


@__import__('functools').lru_cache(None)
def rune_text_img(w):
    F = ImageFont.truetype(FONT_RUNE, 64)
    im = Image.new('RGBA', (w, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((w / 2, 20), 'NEVER OPEN', font=F, fill=(120, 30, 20, 255), anchor='ma')
    d.text((w / 2, 100), 'THIS DOOR', font=F, fill=(120, 30, 20, 255), anchor='ma')
    return im


def golden_door(canvas, pen, f=0.0, t=0.0, text_glow=0.0, handle_turn=0.0):
    """Double golden door in the corridor arch; f opens both leaves."""
    x0, x1, yb, yt = 340, 870, 1600, 770
    mid = (x0 + x1) / 2
    hw = (x1 - x0) / 2 * math.cos(f * 1.35)
    for side in (-1, 1):
        xe = mid + side * 0 if f == 0 else mid
        outer = x0 if side < 0 else x1
        inner = outer + side * -1 * hw
        top = [(outer + (inner - outer) * u, yt + 10 - 230 * math.sin(math.acos(max(-1, min(1, ((outer + (inner - outer) * u) - mid) / 265)))) * 0.9 * (1 if f == 0 else 1)) for u in np.linspace(0, 1, 12)]
        pts = [(outer, yb)] + [(outer, yt)] + top[1:] + [(inner, yb)]
        pen.poly(pts, fill=rgb('e8b33a'), outline=OUT, ow=4)
        if hw > 40:
            for (ya, yb2) in ((900, 1180), (1230, 1540)):
                a_ = outer + (inner - outer) * 0.15
                b_ = outer + (inner - outer) * 0.85
                pen.poly([(a_, ya), (b_, ya), (b_, yb2), (a_, yb2)], outline=rgb('b8811c'), ow=6)
                for k in range(3):
                    sparkle(pen, (a_ + b_) / 2, ya + 60 + k * 80, 12, rgb('fff1b0'))
    if f < 0.05:
        pen.line([(mid, yt - 230 * 0.9 + 20), (mid, yb)], rgb('9a6510'), 5)
        tim = rune_text_img(500)
        if text_glow > 0:
            g = tim.filter(ImageFilter.GaussianBlur(10))
            arr = np.asarray(g).copy()
            arr[..., 0] = 255; arr[..., 1] = 80; arr[..., 2] = 40
            arr[..., 3] = (arr[..., 3] * min(1, text_glow * 1.5)).astype(np.uint8)
            canvas.alpha_composite(Image.fromarray(arr), (int(mid - 250), 960))
        canvas.alpha_composite(tim, (int(mid - 250), 960))
        # ring handle
        hx, hy = mid + 60, 1300
        pen.circle(hx, hy, 26, rgb('9a6510'))
        a = handle_turn * 1.4
        pen.line([(hx, hy), (hx + 70 * math.cos(a), hy + 70 * math.sin(a))], rgb('f6d36a'), 18)
        pen.line([(hx, hy), (hx + 70 * math.cos(a), hy + 70 * math.sin(a))], OUT, 3, caps=False)
        pen.circle(hx, hy, 16, rgb('f6d36a'))


def chamber():
    img = gradient(BW * SS, BH * SS, [(0, rgb('1e1830')), (1, rgb('3a2e48'))])
    p = Pen(img, SS)
    _bricks(p, 0, 0, BW, 1650, rgb('4c4560'), rgb('332c48'), bw=120, bh=60, seed=7)
    for x in (80, 1130):
        p.poly([(x - 70, 1650), (x + 70, 1650), (x + 60, 0), (x - 60, 0)], fill=rgb('6a6280'), outline=OUT, ow=4)
        p.poly([(x + 20, 1650), (x + 70, 1650), (x + 60, 0), (x + 20, 0)], fill=rgb('564e6c'))
    # tall windows with moonlight
    for x in (380, 830):
        pts = [(x - 80, 900)] + [(x + 80 * math.cos(a), 520 - 80 * math.sin(a)) for a in np.linspace(math.pi, 0, 14)] + [(x + 80, 900)]
        p.poly(pts, fill=rgb('2e3c78'), outline=OUT, ow=4)
        p.line([(x, 440), (x, 900)], OUT, 4)
    p.poly([(0, 1650), (BW, 1650), (BW, BH), (0, BH)], fill=rgb('5a5268'))
    for k in range(-8, 9):
        p.line([(605 + k * 80, 1650), (605 + k * 240, BH)], rgb('453e56'), 3)
    for k in range(8):
        p.line([(0, 1650 + k ** 1.7 * 11), (BW, 1650 + k ** 1.7 * 11)], rgb('453e56'), 3)
    rng = np.random.RandomState(3)
    for k in range(70):  # gold coins
        x = rng.uniform(700, 1210); y = rng.uniform(1700, 1900)
        p.poly(ell_pts(x, y, 16, 8, 0, 0, k), fill=rgb('f2c14e'), outline=rgb('a8770f'), ow=2)
    return img.resize((BW, BH), Image.LANCZOS).convert('RGB')


def king_silhouette(pen, x, y, sc, a=1.0):
    c = (12, 6, 18, int(240 * a))
    pen.poly([(x - 160 * sc, y), (x + 160 * sc, y), (x + 90 * sc, y - 420 * sc), (x - 90 * sc, y - 420 * sc)], fill=c)
    pen.poly(ell_pts(x, y - 480 * sc, 70 * sc, 80 * sc, 0, 0.03, 1), fill=c)
    pen.poly([(x - 75 * sc, y - 540 * sc), (x - 75 * sc, y - 620 * sc), (x - 40 * sc, y - 575 * sc), (x, y - 640 * sc), (x + 40 * sc, y - 575 * sc), (x + 75 * sc, y - 620 * sc), (x + 75 * sc, y - 540 * sc)], fill=c)
    pen.line([(x + 170 * sc, y), (x + 140 * sc, y - 600 * sc)], c, 16 * sc)
    pen.circle(x + 138 * sc, y - 620 * sc, 26 * sc, (255, 40, 50, int(255 * a)))
    for dx in (-25, 25):
        pen.poly(ell_pts(x + dx * sc, y - 485 * sc, 12 * sc, 6 * sc, 0, 0, 2), fill=(255, 50, 50, int(255 * a)))
