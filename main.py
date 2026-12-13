#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A serene, haloed cat sits perfectly upright with both paws raised in
surrender -- while one paw is coated in red paint, and a trail of red
pawprints leads straight from a tipped paint can to its feet.
Drawn entirely with PIL shapes at 3x and downscaled for clean edges.
"""
import math
import os

from PIL import Image, ImageDraw

S = 3  # supersampling factor
W = H = 1024

# palette
TEAL_DARK = (23, 92, 102)
TEAL = (38, 128, 138)
TEAL_LIGHT = (92, 178, 182)
CREAM = (255, 243, 219)
FLOOR = (196, 132, 82)
FLOOR_DARK = (164, 104, 62)
FLOOR_LINE = (140, 86, 50)
CAT = (247, 178, 92)
CAT_LIGHT = (255, 214, 150)
CAT_DARK = (214, 126, 58)
CAT_CREAM = (255, 238, 205)
PINK = (244, 130, 145)
RED = (220, 38, 48)
RED_DARK = (178, 24, 38)
RED_LIGHT = (245, 92, 92)
GOLD = (255, 199, 44)
INK = (43, 36, 40)
WHITE = (255, 252, 245)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(points):
    return [(sc(x), sc(y)) for x, y in points]


def ellipse(d, x0, y0, x1, y1, **kw):
    d.ellipse(box(x0, y0, x1, y1), **kw)


def rrect(d, x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), **kw)


def line(d, points, fill, width):
    d.line(pts(points), fill=fill, width=int(sc(width)), joint="curve")


def poly(d, points, **kw):
    d.polygon(pts(points), **kw)


def rot_ellipse_pts(cx, cy, rx, ry, angle_deg, n=40):
    a = math.radians(angle_deg)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    return out


def pawprint(d, cx, cy, size, angle, color=RED):
    """One clear pawprint: big pad + four toes, rotated to face `angle`."""
    a = math.radians(angle)
    # main pad: big and unmistakable, toes tucked close ahead of it
    poly(d, rot_ellipse_pts(cx, cy, size * 0.60, size * 0.50, angle), fill=color)
    for off, dist, r in ((-48, 0.72, 0.21), (-16, 0.86, 0.24),
                         (16, 0.86, 0.24), (48, 0.72, 0.21)):
        ta = a + math.radians(off)
        tx = cx + math.cos(ta) * size * dist
        ty = cy + math.sin(ta) * size * dist
        ellipse(d, tx - size * r, ty - size * r, tx + size * r, ty + size * r,
                fill=color)


def sparkle(d, cx, cy, r, color=GOLD):
    poly(d, [(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
             (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
             (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
             (cx - r * 0.22, cy - r * 0.22)], fill=color)


def draw_room(d):
    # wall: soft vertical gradient bands
    for i in range(64):
        t = i / 63
        c = tuple(int(TEAL_LIGHT[j] + (TEAL[j] - TEAL_LIGHT[j]) * t)
                  for j in range(3))
        d.rectangle(box(0, i * 11, W, i * 11 + 12), fill=c)
    # faint wallpaper dots
    for row, y in enumerate(range(46, 660, 72)):
        for x in range(40 + (36 if row % 2 else 0), W, 72):
            ellipse(d, x - 5, y - 5, x + 5, y + 5, fill=(110, 190, 192))
    # skirting board
    d.rectangle(box(0, 668, W, 700), fill=CREAM)
    d.rectangle(box(0, 668, W, 678), fill=(232, 214, 182))
    # floor
    d.rectangle(box(0, 700, W, H), fill=FLOOR)
    for i, y in enumerate(range(700, H, 54)):
        d.rectangle(box(0, y, W, y + 27), fill=FLOOR if i % 2 else (205, 141, 90))
        line(d, [(0, y), (W, y)], FLOOR_LINE, 3)
    for x in range(-200, W + 200, 210):
        line(d, [(x, 700), (x - 90, H)], FLOOR_LINE, 3)
    # a crooked picture frame, knocked askew (quiet background joke)
    cx, cy, ang = 178, 228, -9
    corners = []
    for dx, dy in ((-118, -92), (118, -92), (118, 92), (-118, 92)):
        a = math.radians(ang)
        corners.append((cx + dx * math.cos(a) - dy * math.sin(a),
                        cy + dx * math.sin(a) + dy * math.cos(a)))
    poly(d, corners, fill=(120, 74, 44))
    inner = []
    for dx, dy in ((-96, -70), (96, -70), (96, 70), (-96, 70)):
        a = math.radians(ang)
        inner.append((cx + dx * math.cos(a) - dy * math.sin(a),
                      cy + dx * math.sin(a) + dy * math.cos(a)))
    poly(d, inner, fill=(250, 238, 205))
    ellipse(d, cx - 58, cy - 8, cx + 58, cy + 52, fill=(140, 196, 196))
    ellipse(d, cx + 28, cy - 52, cx + 72, cy - 8, fill=GOLD)
    poly(d, [(cx - 96, cy + 44), (cx - 30, cy - 6), (cx + 26, cy + 44)],
         fill=(96, 160, 140))
    # round rug under the cat (cream/blue so the red paint pops against it)
    ellipse(d, 392, 796, 968, 986, fill=(52, 110, 128))
    ellipse(d, 416, 812, 944, 970, fill=(240, 220, 188))
    ellipse(d, 448, 830, 912, 954, fill=(250, 236, 204))


def draw_paint_trail(d):
    # glossy spill blob by the can
    blob = [(58, 884), (120, 846), (216, 838), (292, 862), (306, 902),
            (252, 940), (150, 950), (74, 930), (46, 906)]
    poly(d, blob, fill=RED)
    ellipse(d, 96, 862, 196, 892, fill=RED_LIGHT)
    ellipse(d, 316, 884, 352, 906, fill=RED)
    ellipse(d, 66, 946, 96, 964, fill=RED)
    # (the pawprint trail itself is drawn last, in the foreground)
    # tipped paint can, lying on its side, mouth toward the spill
    # body
    poly(d, [(96, 742), (238, 742), (238, 852), (96, 852)], fill=(226, 232, 236))
    poly(d, [(96, 742), (150, 742), (150, 852), (96, 852)], fill=(196, 206, 214))
    # label band
    d.rectangle(box(118, 766, 238, 828), fill=RED)
    ellipse(d, 158, 778, 208, 818, fill=WHITE)
    pawprint(d, 183, 802, 17, -90, color=RED)
    # open rim + paint surface
    ellipse(d, 214, 736, 262, 858, fill=(168, 180, 190))
    ellipse(d, 224, 748, 254, 846, fill=RED_DARK)
    ellipse(d, 228, 760, 248, 820, fill=RED)
    # drips running out of the mouth
    poly(d, [(238, 830), (268, 856), (300, 878), (262, 884), (232, 858)],
         fill=RED)
    # lid leaning nearby
    ellipse(d, 286, 786, 356, 818, fill=(196, 206, 214))
    ellipse(d, 296, 792, 346, 812, fill=RED)


def draw_cat(d):
    cx = 682
    # soft shadow
    ellipse(d, cx - 208, 884, cx + 222, 956, fill=(0, 0, 0, 0))
    ellipse(d, cx - 200, 888, cx + 214, 950, fill=(150, 84, 52))
    # tail sweeping out to the right and curling in front of the haunch,
    # sampled along a smooth curve so it reads as one tapered ribbon
    tail_pts = []
    for i in range(41):
        t = i / 40
        # quadratic bezier: haunch -> sweeping right -> tip curling up
        # beside the body, silhouetted against the wall and floor
        x = (1 - t) ** 2 * (cx + 146) + 2 * (1 - t) * t * (cx + 316) \
            + t ** 2 * (cx + 262)
        y = (1 - t) ** 2 * 838 + 2 * (1 - t) * t * 820 + t ** 2 * 632
        tail_pts.append((x, y))
    for i, (x, y) in enumerate(tail_pts):
        r = 28 - 10 * (i / 40)
        ellipse(d, x - r, y - r, x + r, y + r, fill=CAT)
    for i in (18, 28, 36):
        x, y = tail_pts[i]
        ellipse(d, x - 20, y - 9, x + 20, y + 9, fill=CAT_DARK)
    tx, ty = tail_pts[-1]
    ellipse(d, tx - 19, ty - 19, tx + 19, ty + 19, fill=CAT_LIGHT)
    # haunches
    ellipse(d, cx - 196, 726, cx - 38, 932, fill=CAT)
    ellipse(d, cx + 38, 726, cx + 196, 932, fill=CAT)
    # body: a prim pear
    poly(d, rot_ellipse_pts(cx, 742, 158, 196, 0, 64), fill=CAT)
    # cream belly
    poly(d, rot_ellipse_pts(cx, 784, 102, 140, 0, 64), fill=CAT_CREAM)
    # back stripes peeking at the sides
    for dy in (-70, -18, 34):
        line(d, [(cx - 150, 730 + dy), (cx - 112, 744 + dy)], CAT_DARK, 15)
        line(d, [(cx + 150, 730 + dy), (cx + 112, 744 + dy)], CAT_DARK, 15)
    # hind feet, toes neat
    for fx in (cx - 138, cx + 138):
        ellipse(d, fx - 62, 884, fx + 62, 940, fill=CAT_LIGHT)
        for t in (-30, 0, 30):
            line(d, [(fx + t, 902), (fx + t, 928)], CAT_DARK, 6)
    # raised arms: surrender pose
    line(d, [(cx - 118, 668), (cx - 216, 540)], CAT, 62)
    line(d, [(cx + 118, 668), (cx + 216, 540)], CAT, 62)
    # clean left paw (viewer's left), pads pink
    ellipse(d, cx - 272, 452, cx - 160, 564, fill=CAT_LIGHT)
    ellipse(d, cx - 246, 508, cx - 186, 552, fill=PINK)
    for dx, dy in ((-256, 486), (-228, 472), (-200, 472), (-176, 486)):
        ellipse(d, cx + dx - 13, dy - 15, cx + dx + 13, dy + 15, fill=PINK)
    # THE paw: coated in red paint, held highest
    ellipse(d, cx + 160, 438, cx + 272, 550, fill=RED)
    ellipse(d, cx + 182, 456, cx + 252, 506, fill=RED_LIGHT)
    ellipse(d, cx + 186, 494, cx + 246, 538, fill=RED_DARK)
    for dx, dy in ((176, 472), (204, 458), (232, 458), (256, 472)):
        ellipse(d, cx + dx - 13, dy - 15, cx + dx + 13, dy + 15, fill=RED_DARK)
    # one small drip escaping the guilty paw
    poly(d, [(cx + 216, 546), (cx + 227, 546), (cx + 221, 574)], fill=RED)
    ellipse(d, cx + 213, 572, cx + 230, 592, fill=RED)
    # ears
    poly(d, [(cx - 148, 392), (cx - 168, 248), (cx - 52, 316)], fill=CAT)
    poly(d, [(cx + 148, 392), (cx + 168, 248), (cx + 52, 316)], fill=CAT)
    poly(d, [(cx - 132, 366), (cx - 142, 282), (cx - 76, 326)], fill=PINK)
    poly(d, [(cx + 132, 366), (cx + 142, 282), (cx + 76, 326)], fill=PINK)
    # head
    poly(d, rot_ellipse_pts(cx, 446, 178, 158, 0, 72), fill=CAT)
    poly(d, rot_ellipse_pts(cx, 500, 118, 92, 0, 64), fill=CAT_LIGHT)
    # forehead stripes
    for dx in (-52, 0, 52):
        line(d, [(cx + dx, 300), (cx + dx, 344)], CAT_DARK, 16)
    # cheeks
    ellipse(d, cx - 158, 486, cx - 96, 528, fill=(250, 170, 150))
    ellipse(d, cx + 96, 486, cx + 158, 528, fill=(250, 170, 150))
    # serenely closed eyes
    d.arc(box(cx - 118, 414, cx - 34, 478), start=15, end=165,
          fill=INK, width=int(sc(11)))
    d.arc(box(cx + 34, 414, cx + 118, 478), start=15, end=165,
          fill=INK, width=int(sc(11)))
    # tiny raised brows: pure innocence
    d.arc(box(cx - 112, 380, cx - 42, 424), start=200, end=330,
          fill=CAT_DARK, width=int(sc(8)))
    d.arc(box(cx + 42, 380, cx + 112, 424), start=210, end=340,
          fill=CAT_DARK, width=int(sc(8)))
    # nose + small, smug mouth
    poly(d, [(cx - 17, 486), (cx + 17, 486), (cx, 506)], fill=PINK)
    d.arc(box(cx - 40, 492, cx, 532), start=20, end=140,
          fill=INK, width=int(sc(8)))
    d.arc(box(cx, 492, cx + 40, 532), start=40, end=160,
          fill=INK, width=int(sc(8)))
    # whiskers (kept short so they never cross the raised paws)
    for dy, tilt in ((-16, -12), (2, 0), (20, 12)):
        line(d, [(cx - 88, 500 + dy), (cx - 168, 500 + dy + tilt)], WHITE, 6)
        line(d, [(cx + 88, 500 + dy), (cx + 168, 500 + dy + tilt)], WHITE, 6)
    # halo, floating with sparkles
    d.ellipse(box(cx - 96, 196, cx + 96, 252), outline=GOLD,
              width=int(sc(17)))
    d.ellipse(box(cx - 96, 196, cx + 96, 252), outline=(255, 228, 130),
              width=int(sc(6)))
    sparkle(d, cx - 150, 208, 26)
    sparkle(d, cx + 154, 196, 32)
    sparkle(d, cx + 128, 268, 18)
    sparkle(d, cx - 132, 282, 16)


def draw_trail_foreground(d):
    """Big red pawprints marching across the foreground, spill -> cat.

    Drawn last so nothing hides them: this trail is the punchline, so it
    must stay readable even at thumbnail size. Prints alternate left/right
    and point toward the cat, the last one landing right at its feet.
    """
    trail = [(318, 956, 44, -24), (428, 922, 46, -38), (536, 956, 48, -22),
             (640, 924, 50, -36)]
    for x, y, size, ang in trail:
        pawprint(d, x, y, size, ang)


def main():
    img = Image.new("RGB", (W * S, H * S), TEAL)
    d = ImageDraw.Draw(img, "RGBA")
    draw_room(d)
    draw_paint_trail(d)
    draw_cat(d)
    draw_trail_foreground(d)
    img = img.resize((W, H), Image.LANCZOS)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
