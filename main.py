#!/usr/bin/env python3
"""Draw the Cutest Puppy -- entry for make.fun §437.

Draws one cute puppy entirely with code (shapes / polygons / procedural
rasterisation) and writes it to /output/entry.png.

Stdlib only: math, os, struct, zlib.  The PNG encoder is hand-written
(no third-party imaging library), the picture is rendered with 2x
supersampling and box-downsampled for smooth anti-aliased edges, and the
whole program is deterministic: two runs produce byte-identical output.
No network, no randomness, no file reads.
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------- canvas
W = 1024
H = 1024
SS = 2                      # supersampling factor
SW = W * SS
SH = H * SS

# One big RGB buffer at supersampled resolution.
BUF = bytearray(SW * SH * 3)


# ---------------------------------------------------------------- palette
def C(r, g, b):
    return bytes((r, g, b))


BG_TOP = (255, 246, 232)
BG_BOT = (255, 223, 192)
GLOW_IN = (255, 253, 248)
GLOW_OUT = (255, 236, 216)
RUG = C(247, 184, 196)
RUG_RIM = C(238, 158, 176)
FUR = C(246, 193, 119)        # golden honey fur
FUR_DARK = C(169, 112, 63)    # floppy ears / eye patch
FUR_DARKER = C(140, 90, 43)
FUR_INNER = C(201, 138, 84)   # inner ear
CREAM = C(253, 235, 200)      # muzzle / chest / paws
DARK = C(58, 36, 21)          # eyes / nose / mouth
WHITE = C(255, 255, 255)
BLUSH = (244, 154, 168)
TONGUE = C(242, 125, 141)
TONGUE_DARK = C(214, 92, 110)
BOW = C(232, 93, 117)
BOW_DARK = C(205, 62, 88)
GOLD = C(255, 209, 102)
HEART_PINK = C(244, 130, 160)
HEART_SOFT = C(250, 178, 192)
PAW_BG = C(238, 201, 160)
SHADOW = (120, 70, 40)


# ---------------------------------------------------------------- raster
def fill_span(y, x0, x1, color):
    """Fill pixels [x0, x1) of supersampled row y with a solid RGB color."""
    if x1 <= x0 or y < 0 or y >= SH:
        return
    if x0 < 0:
        x0 = 0
    if x1 > SW:
        x1 = SW
    if x1 <= x0:
        return
    o0 = (y * SW + x0) * 3
    o1 = (y * SW + x1) * 3
    BUF[o0:o1] = color * (x1 - x0)


def fill_ellipse(cx, cy, rx, ry, color):
    """Filled axis-aligned ellipse; coordinates in 1024-space."""
    cx *= SS
    cy *= SS
    rx *= SS
    ry *= SS
    y0 = max(0, int(cy - ry))
    y1 = min(SH, int(cy + ry) + 1)
    for y in range(y0, y1):
        dy = (y + 0.5 - cy) / ry
        t = 1.0 - dy * dy
        if t <= 0.0:
            continue
        dx = rx * math.sqrt(t)
        fill_span(y, int(cx - dx), int(cx + dx) + 1, color)


def fill_ellipse_alpha(cx, cy, rx, ry, rgb, alpha):
    """Filled ellipse blended over what is already drawn (0 < alpha <= 1)."""
    cx *= SS
    cy *= SS
    rx *= SS
    ry *= SS
    a = int(alpha * 255)
    ia = 255 - a
    r, g, b = rgb
    y0 = max(0, int(cy - ry))
    y1 = min(SH, int(cy + ry) + 1)
    for y in range(y0, y1):
        dy = (y + 0.5 - cy) / ry
        t = 1.0 - dy * dy
        if t <= 0.0:
            continue
        dx = rx * math.sqrt(t)
        x0 = max(0, int(cx - dx))
        x1 = min(SW, int(cx + dx) + 1)
        base = y * SW * 3
        for x in range(x0, x1):
            o = base + x * 3
            BUF[o] = (r * a + BUF[o] * ia) // 255
            BUF[o + 1] = (g * a + BUF[o + 1] * ia) // 255
            BUF[o + 2] = (b * a + BUF[o + 2] * ia) // 255


def fill_poly(pts, color):
    """Filled polygon (even-odd scanline); points in 1024-space."""
    P = [(x * SS, y * SS) for (x, y) in pts]
    ys = [p[1] for p in P]
    y0 = max(0, int(math.ceil(min(ys))))
    y1 = min(SH, int(math.floor(max(ys))) + 1)
    n = len(P)
    for y in range(y0, y1):
        xs = []
        for i in range(n):
            x1, y1p = P[i]
            x2, y2p = P[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            fill_span(y, int(math.ceil(xs[k])), int(math.floor(xs[k + 1])) + 1,
                      color)


def rot_ellipse_points(cx, cy, rx, ry, deg, n=72):
    """Points of a rotated ellipse (for floppy ears, patches, ...)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        x = rx * math.cos(t)
        y = ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def heart_points(cx, cy, s, rot=0.0, n=56):
    """Points of a heart, s ~ half-width/16."""
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        x = 16.0 * math.sin(t) ** 3
        y = 13.0 * math.cos(t) - 5.0 * math.cos(2 * t) \
            - 2.0 * math.cos(3 * t) - math.cos(4 * t)
        y = -y  # image y grows downwards
        pts.append((cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s))
    return pts


def disc(cx, cy, r, color):
    fill_ellipse(cx, cy, r, r, color)


def stroke_polyline(pts, width, color):
    """Thick polyline drawn as a chain of discs (mouth, collar, tail)."""
    r = width / 2.0
    step = max(1.0, width / 3.0)
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        dist = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(dist / step))
        for k in range(n + 1):
            t = k / n
            disc(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color)


def arc_points(cx, cy, rx, ry, a0, a1, n=48):
    """Points along an ellipse arc, angles in degrees."""
    pts = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
    return pts


def paw_print(cx, cy, s, color):
    """A tiny paw print: one pad + three toes."""
    fill_ellipse(cx, cy, 13 * s, 10 * s, color)
    disc(cx - 13 * s, cy - 13 * s, 5.5 * s, color)
    disc(cx, cy - 16 * s, 5.5 * s, color)
    disc(cx + 13 * s, cy - 13 * s, 5.5 * s, color)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- drawing
def draw_background():
    # Vertical warm gradient, one solid colour per row.
    for y in range(SH):
        t = y / (SH - 1)
        fill_span(y, 0, SW, C(*lerp(BG_TOP, BG_BOT, t)))
    # Soft spotlight behind the puppy: concentric ellipses, centre bright.
    steps = 60
    for i in range(steps):
        t = i / (steps - 1)          # 0 = outermost, 1 = innermost
        col = lerp(GLOW_OUT, GLOW_IN, t)
        r = 1.0 - 0.82 * t
        fill_ellipse(512, 470, 445 * r, 405 * r, C(*col))


def draw_decor():
    # Floating hearts (fixed positions -- deterministic).
    for (x, y, s, rot, col) in [
        (128, 168, 1.15, -14, HEART_PINK),
        (896, 150, 1.0, 12, HEART_SOFT),
        (928, 430, 0.8, 18, HEART_PINK),
        (96, 480, 0.9, -10, HEART_SOFT),
        (858, 838, 1.05, 8, HEART_PINK),
        (150, 812, 0.85, -16, HEART_SOFT),
        (700, 96, 0.7, 10, HEART_PINK),
        (330, 92, 0.6, -8, HEART_SOFT),
    ]:
        fill_poly(heart_points(x, y, s, rot), col)
    # Tiny paw prints tucked into the corners.
    for (x, y, s, rot) in [(210, 250, 0.9, 0), (830, 250, 0.9, 0),
                           (250, 700, 0.8, 0), (790, 700, 0.8, 0)]:
        paw_print(x, y, s, PAW_BG)


def draw_rug_and_shadow():
    fill_ellipse(512, 902, 385, 112, RUG_RIM)
    fill_ellipse(512, 898, 368, 100, RUG)
    # Soft contact shadow under the puppy.
    fill_ellipse_alpha(512, 906, 300, 62, SHADOW, 0.16)


def draw_tail():
    pts = arc_points(812, 700, 78, 96, -95, 55, 40)
    stroke_polyline(pts, 36, FUR)
    # Darker curled tip.
    tip = arc_points(812, 700, 78, 96, 18, 55, 12)
    stroke_polyline(tip, 36, FUR_DARK)


def draw_body():
    # Back paws peeking out at the sides.
    fill_ellipse(298, 928, 62, 42, FUR)
    fill_ellipse(726, 928, 62, 42, FUR)
    # Sitting body.
    fill_ellipse(512, 772, 252, 198, FUR)
    # Cream belly / chest.
    fill_ellipse(512, 806, 148, 138, CREAM)


def draw_collar():
    # Red collar band across the neck (head drawn later covers its top).
    pts = arc_points(512, 668, 205, 74, 18, 162, 48)
    stroke_polyline(pts, 34, BOW)
    # Little gold heart tag hanging from the collar.
    fill_poly(heart_points(512, 716, 1.05, 0), GOLD)
    fill_poly(heart_points(512, 714, 0.55, 0), BOW)


def draw_head():
    fill_ellipse(512, 438, 288, 268, FUR)
    # Forehead tuft: three soft spikes of fur.
    fill_poly([(468, 186), (492, 138), (508, 184)], FUR)
    fill_poly([(496, 182), (522, 132), (540, 182)], FUR)
    fill_poly([(524, 184), (548, 140), (566, 188)], FUR)


def draw_ears():
    # Left floppy ear.
    fill_poly(rot_ellipse_points(258, 486, 96, 178, 24), FUR_DARK)
    fill_poly(rot_ellipse_points(272, 500, 58, 128, 24), FUR_INNER)
    # Right floppy ear.
    fill_poly(rot_ellipse_points(766, 486, 96, 178, -24), FUR_DARK)
    fill_poly(rot_ellipse_points(752, 500, 58, 128, -24), FUR_INNER)


def draw_eye_patch():
    # A darker patch over the left eye -- instant character.
    fill_poly(rot_ellipse_points(398, 392, 100, 108, -12), FUR_DARK)


def draw_eyes():
    for cx in (402, 622):
        # Big glossy eye.
        disc(cx, 442, 58, DARK)
        # Catchlights: one big, one small.
        disc(cx - 18, 420, 19, WHITE)
        disc(cx + 20, 464, 9, WHITE)
    # Gentle curved brows.
    stroke_polyline(arc_points(402, 372, 52, 26, 195, 345, 24), 8, FUR_DARKER)
    stroke_polyline(arc_points(622, 372, 52, 26, 195, 345, 24), 8, FUR_DARKER)


def draw_muzzle():
    # Cream muzzle: two overlapping cheeks + chin.
    fill_ellipse(456, 566, 96, 76, CREAM)
    fill_ellipse(568, 566, 96, 76, CREAM)
    fill_ellipse(512, 592, 72, 56, CREAM)
    # Nose: soft rounded triangle.
    fill_poly([(464, 508), (560, 508), (544, 550), (512, 566),
               (480, 550)], DARK)
    disc(512, 540, 26, DARK)
    # Nose shine.
    fill_ellipse(494, 516, 15, 9, WHITE)
    # Mouth: a little "w" under the nose.
    stroke_polyline([(512, 566), (512, 596), (488, 620), (458, 616)], 7, DARK)
    stroke_polyline([(512, 566), (512, 596), (536, 620), (566, 616)], 7, DARK)
    # Tongue peeking out, happy puppy.
    fill_ellipse(512, 646, 40, 44, TONGUE)
    stroke_polyline([(512, 622), (512, 678)], 5, TONGUE_DARK)


def draw_blush():
    fill_ellipse_alpha(332, 542, 56, 32, BLUSH, 0.5)
    fill_ellipse_alpha(692, 542, 56, 32, BLUSH, 0.5)


def draw_bow():
    # A little pink bow on the right ear.
    cx, cy = 792, 322
    fill_poly([(cx - 12, cy - 6), (cx - 62, cy - 42), (cx - 58, cy + 30)],
              BOW)
    fill_poly([(cx + 12, cy - 6), (cx + 62, cy - 42), (cx + 58, cy + 30)],
              BOW)
    disc(cx, cy, 15, BOW_DARK)


def draw_front_paws():
    for cx in (420, 604):
        fill_ellipse(cx, 932, 86, 56, CREAM)
        # Three toe lines on each paw.
        for dx in (-30, 0, 30):
            stroke_polyline([(cx + dx, 912), (cx + dx, 948)], 5, FUR_DARK)
    # A small heart resting between the paws.
    fill_poly(heart_points(512, 946, 0.85, 0), HEART_PINK)


def draw_puppy():
    draw_tail()
    draw_body()
    draw_collar()
    draw_head()
    draw_ears()
    draw_eye_patch()
    draw_eyes()
    draw_muzzle()
    draw_blush()
    draw_bow()
    draw_front_paws()


# ---------------------------------------------------------------- downsample
def downsample():
    """Box-average the 2x buffer down to W x H RGB bytes."""
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = BUF[(2 * y) * SW * 3:(2 * y + 1) * SW * 3]
        r1 = BUF[(2 * y + 1) * SW * 3:(2 * y + 2) * SW * 3]
        o = y * W * 3
        for x in range(W):
            i = x * 6
            out[o + x * 3] = (r0[i] + r0[i + 3] + r1[i] + r1[i + 3]) // 4
            out[o + x * 3 + 1] = (r0[i + 1] + r0[i + 4] + r1[i + 1]
                                  + r1[i + 4]) // 4
            out[o + x * 3 + 2] = (r0[i + 2] + r0[i + 5] + r1[i + 2]
                                  + r1[i + 5]) // 4
    return bytes(out)


# ---------------------------------------------------------------- PNG write
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(rgb, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: None
        raw += rgb[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw_background()
    draw_decor()
    draw_rug_and_shadow()
    draw_puppy()
    rgb = downsample()
    size = write_png(rgb, "/output/entry.png")
    print("wrote /output/entry.png (%d bytes)" % size)


if __name__ == "__main__":
    main()
