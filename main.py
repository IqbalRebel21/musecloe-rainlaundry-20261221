#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out.

A single flat-illustration frame drawn with Pillow at 3x supersampling:
the sun still shines on the left half of the yard while one smug dark
cloud parks exactly over the fresh laundry line and lets go of the
first fat raindrops. The owner is frozen mid-peg, staring up at the
drop that just landed on the whitest shirt. No text, no panels.
"""
import math
import os

from PIL import Image, ImageDraw

S = 3                      # supersampling factor
W = H = 1024               # final gate size
OUTLINE = (38, 48, 74)     # deep navy ink used for every bold shape


def sc(v):
    return v * S


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


def ellipse(d, box, **kw):
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], **kw)


def rrect(d, box, radius, **kw):
    d.rounded_rectangle(
        [sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
        radius=sc(radius), **kw)


def poly(d, coords, **kw):
    d.polygon(pts(coords), **kw)


def line(d, coords, fill, width):
    d.line(pts(coords), fill=fill, width=int(sc(width)), joint="curve")
    for x, y in (coords[0], coords[-1]):
        r = width / 2
        ellipse(d, (x - r, y - r, x + r, y + r), fill=fill)


def arc(d, box, start, end, fill, width):
    d.arc([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
          start, end, fill=fill, width=int(sc(width)))


def shape(d, coords, fill, width=7):
    """Filled polygon with a bold ink outline (drawn as a closed line)."""
    poly(d, coords, fill=fill)
    line(d, list(coords) + [coords[0]], OUTLINE, width)


def blob(d, cx, cy, rx, ry, fill, width=7):
    ellipse(d, (cx - rx, cy - ry, cx + rx, cy + ry),
            fill=fill, outline=OUTLINE, width=int(sc(width)))


# ---------------------------------------------------------------- sky
def draw_sky(d):
    top = (86, 178, 240)
    bottom = (214, 242, 255)
    for y in range(H):
        t = y / H
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, sc(y)), (sc(W), sc(y) + S)], fill=col, width=S + 1)
    # a couple of innocent white puffs on the sunny side only
    for cx, cy, r in ((300, 120, 42), (345, 105, 52), (395, 122, 38),
                      (120, 300, 30), (158, 288, 38), (196, 302, 28)):
        ellipse(d, (cx - r, cy - r * 0.62, cx + r, cy + r * 0.62),
                fill=(255, 255, 255))


def draw_sun(d):
    cx, cy, r = 138, 142, 82
    for k in range(12):
        a = math.radians(k * 30 + 8)
        x1, y1 = cx + math.cos(a) * (r + 14), cy + math.sin(a) * (r + 14)
        x2, y2 = cx + math.cos(a) * (r + 48), cy + math.sin(a) * (r + 48)
        line(d, [(x1, y1), (x2, y2)], (255, 176, 32), 17)
    blob(d, cx, cy, r, r, (255, 205, 55), width=7)
    # sunglasses: the sun is not involved in this
    rrect(d, (cx - 62, cy - 26, cx - 8, cy + 12), 14, fill=OUTLINE)
    rrect(d, (cx + 8, cy - 26, cx + 62, cy + 12), 14, fill=OUTLINE)
    line(d, [(cx - 8, cy - 14), (cx + 8, cy - 14)], OUTLINE, 9)
    line(d, [(cx - 54, cy - 18), (cx - 30, cy + 2)], (140, 210, 250), 7)
    line(d, [(cx + 16, cy - 18), (cx + 40, cy + 2)], (140, 210, 250), 7)
    arc(d, (cx - 26, cy + 18, cx + 26, cy + 58), 15, 165, OUTLINE, 8)


def draw_cloud(d):
    """One dark cloud, parked precisely over the laundry. Smug."""
    dark = (70, 84, 112)
    darker = (52, 64, 90)
    puffs = [(470, 205, 105), (575, 160, 125), (700, 145, 135),
             (825, 165, 118), (915, 210, 88)]
    for cx, cy, r in puffs:
        ellipse(d, (cx - r, cy - r * 0.78, cx + r, cy + r * 0.78),
                 fill=dark)
    rrect(d, (395, 185, 985, 272), 44, fill=dark)
    # ink outline: bottom edge + outer arcs, kept simple and bold
    line(d, [(420, 268), (960, 268)], OUTLINE, 8)
    arc(d, (575 - 125, 160 - 98, 575 + 125, 160 + 98), 180, 330, OUTLINE, 8)
    arc(d, (700 - 135, 145 - 105, 700 + 135, 145 + 105), 195, 345, OUTLINE, 8)
    arc(d, (825 - 118, 165 - 92, 825 + 118, 165 + 92), 215, 360, OUTLINE, 8)
    arc(d, (470 - 105, 205 - 82, 470 + 105, 205 + 82), 130, 265, OUTLINE, 8)
    arc(d, (915 - 88, 210 - 69, 915 + 88, 210 + 69), 250, 60, OUTLINE, 8)
    # shaded belly
    for cx, cy, r in ((540, 248, 70), (700, 255, 85), (855, 248, 68)):
        ellipse(d, (cx - r, cy - r * 0.34, cx + r, cy + r * 0.34),
                 fill=darker)
    # smug face looking down at the laundry: half-lidded, one brow up
    for ex in (655, 745):
        ellipse(d, (ex - 18, 172, ex + 18, 204), fill=(255, 255, 255))
        ellipse(d, (ex - 7, 186, ex + 7, 202), fill=OUTLINE)
        line(d, [(ex - 19, 180), (ex + 19, 180)], dark, 11)  # heavy lid
    arc(d, (668, 186, 748, 234), 25, 135, (255, 255, 255), 9)  # smirk
    arc(d, (620, 140, 684, 172), 200, 335, (255, 255, 255), 9)
    line(d, [(718, 166), (776, 160)], (255, 255, 255), 9)


def draw_ground(d):
    poly(d, [(0, 838), (W, 838), (W, H), (0, H)], fill=(96, 186, 92))
    poly(d, [(0, 838), (W, 838), (W, 884), (0, 884)], fill=(122, 205, 108))
    line(d, [(0, 838), (W, 838)], OUTLINE, 7)
    # grass tufts on the dry side
    for gx in (60, 150, 250, 330):
        for dx, tilt in ((-12, -8), (0, 0), (12, 8)):
            line(d, [(gx + dx, 960), (gx + dx + tilt, 922)],
                 (52, 140, 62), 7)
    # flowers, still enjoying the sun
    for fx, fy, col in ((105, 905, (255, 110, 150)), (215, 940, (255, 205, 55)),
                        (320, 900, (255, 255, 255))):
        for k in range(5):
            a = math.radians(k * 72)
            ellipse(d, (fx + math.cos(a) * 13 - 10, fy + math.sin(a) * 13 - 10,
                        fx + math.cos(a) * 13 + 10, fy + math.sin(a) * 13 + 10),
                    fill=col)
        ellipse(d, (fx - 8, fy - 8, fx + 8, fy + 8), fill=(255, 160, 40))
    # the one puddle, only under the laundry
    ellipse(d, (512, 918, 792, 982), fill=(120, 195, 240),
            outline=OUTLINE, width=int(sc(6)))
    ellipse(d, (580, 936, 730, 962), fill=(170, 220, 250))


# ------------------------------------------------------------- laundry
LINE_Y = lambda x: 352 + 46 * math.sin(math.pi * (x - 70) / 890)


def peg(d, x, col):
    y = LINE_Y(x)
    rrect(d, (x - 9, y - 26, x + 9, y + 22), 6, fill=col,
          outline=OUTLINE, width=int(sc(5)))


def shirt(d, x0, x1, top, length, fill, stripe=None):
    """A tee on the line: body plus two short sleeves."""
    w = x1 - x0
    body = [(x0 + w * 0.22, top), (x1 - w * 0.22, top),
            (x1 - w * 0.22, top + length), (x0 + w * 0.22, top + length)]
    shape(d, [(x0, top + 34), (x0 + w * 0.24, top - 4),
              (x0 + w * 0.30, top + 78), (x0 + 8, top + 104)], fill)
    shape(d, [(x1, top + 34), (x1 - w * 0.24, top - 4),
              (x1 - w * 0.30, top + 78), (x1 - 8, top + 104)], fill)
    shape(d, body, fill)
    # collar scoop
    arc(d, ((x0 + x1) / 2 - 34, top - 16, (x0 + x1) / 2 + 34, top + 30),
        0, 180, OUTLINE, 7)
    if stripe:
        poly(d, [(x0 + w * 0.22, top + length - 42),
                 (x1 - w * 0.22, top + length - 42),
                 (x1 - w * 0.22, top + length - 14),
                 (x0 + w * 0.22, top + length - 14)], fill=stripe)
        line(d, [(x0 + w * 0.22, top + length - 42),
                 (x1 - w * 0.22, top + length - 42)], OUTLINE, 5)


def wet_spots(d, spots):
    for cx, cy, rx, ry in spots:
        ellipse(d, (cx - rx, cy - ry, cx + rx, cy + ry),
                fill=(168, 208, 238))


def draw_laundry(d):
    # poles
    for px in (70, 955):
        line(d, [(px, 330), (px, 852)], (120, 82, 52), 17)
        line(d, [(px - 34, 352), (px + 34, 352)], (120, 82, 52), 13)
    # sagging line
    line(d, [(70 + i * 20, LINE_Y(70 + i * 20)) for i in range(46)],
         OUTLINE, 6)

    # red tee, still dry on the sunny edge
    shirt(d, 118, 300, LINE_Y(210) + 6, 215, (238, 84, 84),
          stripe=(255, 255, 255))
    # THE white shirt, centre stage, already spotted
    shirt(d, 352, 592, LINE_Y(472) + 4, 248, (255, 255, 255))
    wet_spots(d, [(430, 470, 34, 24), (505, 520, 42, 30), (455, 575, 28, 20),
                  (535, 448, 22, 16), (410, 540, 18, 13)])
    # blue trousers
    tx0, tx1, ttop = 622, 738, LINE_Y(680) + 4
    shape(d, [(tx0, ttop), (tx1, ttop), (tx1 - 6, ttop + 238),
              (tx1 - 52, ttop + 238), (680, ttop + 96),
              (tx0 + 52, ttop + 238), (tx0 + 6, ttop + 238)],
          (64, 110, 200))
    line(d, [(tx0, ttop + 34), (tx1, ttop + 34)], OUTLINE, 6)
    wet_spots(d, [(655, 500, 20, 28), (712, 555, 16, 24)])
    # yellow towel with stripes
    wx0, wx1, wtop = 754, 852, LINE_Y(803) + 4
    shape(d, [(wx0, wtop), (wx1, wtop), (wx1, wtop + 205),
              (wx0, wtop + 205)], (255, 196, 48))
    for i, col in enumerate([(238, 84, 84), (255, 255, 255), (238, 84, 84)]):
        yy = wtop + 148 + i * 18
        line(d, [(wx0 + 4, yy), (wx1 - 4, yy)], col, 11)
    wet_spots(d, [(800, 470, 20, 15), (840, 530, 16, 12)])
    # a pair of socks, doomed
    for sx, col in ((884, (255, 255, 255)), (932, (255, 140, 180))):
        sy = LINE_Y(sx) + 2
        shape(d, [(sx - 17, sy), (sx + 17, sy), (sx + 17, sy + 74),
                  (sx + 34, sy + 96), (sx + 30, sy + 122),
                  (sx - 17, sy + 122)], col)
        line(d, [(sx - 17, sy + 22), (sx + 17, sy + 22)], (238, 84, 84), 9)

    for x, col in ((150, (255, 196, 48)), (268, (64, 180, 220)),
                   (392, (238, 84, 84)), (552, (255, 196, 48)),
                   (640, (120, 205, 108)), (720, (238, 84, 84)),
                   (782, (64, 180, 220)), (848, (255, 140, 180)),
                   (892, (255, 196, 48)), (936, (120, 205, 108))):
        peg(d, x, col)
    # drips already falling off the white shirt's hem
    for dx in (420, 500, 560):
        drop(d, dx, LINE_Y(472) + 268, 15)


# --------------------------------------------------------------- owner
def draw_owner(d):
    skin = (255, 199, 154)
    top_col = (20, 168, 160)
    # legs + shoes (frozen mid-step)
    shape(d, [(238, 838), (300, 838), (292, 968), (240, 968)], (52, 64, 110))
    shape(d, [(312, 838), (372, 838), (404, 952), (350, 968)], (52, 64, 110))
    shape(d, [(228, 962), (302, 962), (310, 992), (222, 992)], (238, 84, 84))
    shape(d, [(342, 956), (414, 940), (430, 970), (350, 990)], (238, 84, 84))
    # torso
    shape(d, [(222, 700), (392, 700), (406, 856), (210, 856)], top_col)
    poly(d, [(210, 812), (406, 812), (406, 856), (210, 856)],
         fill=(16, 140, 134))
    # left arm hanging, holding a spare peg
    line(d, [(232, 724), (168, 838)], skin, 36)
    blob(d, 164, 850, 25, 25, skin, width=6)
    rrect(d, (150, 836, 170, 886), 6, fill=(255, 196, 48),
          outline=OUTLINE, width=int(sc(5)))
    # short sleeves following each arm
    line(d, [(238, 716), (206, 762)], top_col, 52)
    line(d, [(382, 714), (412, 664)], top_col, 52)
    # right arm stretched up, hand on the white shirt's peg -- frozen
    line(d, [(390, 716), (462, 570), (536, 448)], skin, 34)
    blob(d, 542, 440, 23, 23, skin, width=6)
    # head, big enough for the betrayal to read at thumbnail size
    blob(d, 306, 612, 102, 108, skin, width=8)
    # hair bun + sweep
    blob(d, 306, 492, 40, 36, (84, 52, 38), width=7)
    arc(d, (206, 506, 406, 660), 180, 360, (84, 52, 38), 34)
    # ears
    blob(d, 206, 626, 17, 23, skin, width=6)
    blob(d, 406, 626, 17, 23, skin, width=6)
    # eyes locked upward on the cloud
    for ex in (262, 348):
        ellipse(d, (ex - 30, 578, ex + 30, 640), fill=(255, 255, 255),
                outline=OUTLINE, width=int(sc(6)))
        ellipse(d, (ex + 2, 580, ex + 28, 610), fill=OUTLINE)
        ellipse(d, (ex + 16, 584, ex + 25, 594), fill=(255, 255, 255))
    # brows shot up
    arc(d, (224, 536, 302, 592), 195, 340, OUTLINE, 10)
    arc(d, (312, 536, 390, 592), 200, 345, OUTLINE, 10)
    # nose + the little 'o' of realization
    arc(d, (296, 622, 330, 656), 300, 110, (214, 140, 96), 7)
    ellipse(d, (284, 664, 330, 712), fill=(146, 58, 58),
            outline=OUTLINE, width=int(sc(6)))
    ellipse(d, (296, 690, 318, 706), fill=(226, 110, 110))
    # flushed cheeks
    for cx in (238, 376):
        ellipse(d, (cx - 24, 646, cx + 24, 676), fill=(255, 158, 138))
    # one drop splashing on the forehead, one falling past the cheek
    for dx, dy in ((-24, -18), (0, -28), (24, -18)):
        line(d, [(366, 552), (366 + dx, 552 + dy)], (64, 156, 235), 7)
    ellipse(d, (342, 544, 390, 566), fill=(120, 195, 240))
    drop(d, 438, 706, 16)


def draw_basket_and_cat(d):
    # laundry basket at the owner's feet, one shirt still inside
    shape(d, [(452, 872), (610, 872), (588, 984), (474, 984)],
          (196, 138, 78))
    for yy in (906, 938):
        line(d, [(462, yy), (600, yy)], (150, 98, 52), 9)
    for xx in (500, 532, 564):
        line(d, [(xx, 878), (xx - 6, 978)], (150, 98, 52), 8)
    # folded laundry stacked in the basket, one piece draped over the rim
    rrect(d, (470, 838, 548, 880), 10, fill=(255, 255, 255),
          outline=OUTLINE, width=int(sc(6)))
    line(d, [(474, 859), (544, 859)], (64, 180, 220), 9)
    rrect(d, (540, 846, 606, 880), 10, fill=(120, 205, 108),
          outline=OUTLINE, width=int(sc(6)))
    shape(d, [(486, 878), (534, 878), (534, 928), (486, 928)],
          (255, 140, 180), width=6)
    # house wall + eave at the right edge; the cat under it stays dry
    poly(d, [(928, 622), (1024, 622), (1024, 1024), (928, 1024)],
         fill=(255, 226, 176))
    line(d, [(928, 622), (928, 1024)], OUTLINE, 7)
    rrect(d, (952, 700, 1012, 800), 8, fill=(150, 215, 250),
          outline=OUTLINE, width=int(sc(6)))
    line(d, [(982, 700), (982, 800)], OUTLINE, 5)
    line(d, [(952, 750), (1012, 750)], OUTLINE, 5)
    shape(d, [(772, 668), (1024, 574), (1024, 648), (800, 724)],
          (196, 84, 64))
    for i in range(4):
        line(d, [(812 + i * 54, 688 - i * 20), (842 + i * 54, 716 - i * 20)],
             (150, 58, 44), 8)
    # cat sitting dry, watching
    fur = (70, 74, 92)
    blob(d, 858, 918, 62, 66, fur, width=7)
    blob(d, 858, 828, 52, 48, fur, width=7)
    shape(d, [(818, 800), (826, 752), (854, 788)], fur)
    shape(d, [(898, 800), (890, 752), (862, 788)], fur)
    shape(d, [(826, 792), (831, 768), (846, 786)], (255, 160, 180), width=4)
    shape(d, [(890, 792), (885, 768), (870, 786)], (255, 160, 180), width=4)
    for ex in (838, 878):
        arc(d, (ex - 15, 818, ex + 15, 842), 15, 165, (255, 255, 255), 7)
    poly(d, [(852, 844), (864, 844), (858, 854)], fill=(255, 140, 170))
    arc(d, (842, 848, 874, 872), 15, 165, (255, 255, 255), 6)
    # tail curled around the side, perfectly dry
    arc(d, (788, 900, 900, 992), 90, 210, fur, 24)
    for px in (830, 886):
        blob(d, px, 978, 24, 15, fur, width=6)


# ---------------------------------------------------------------- rain
def drop(d, cx, cy, r):
    """One fat teardrop: pointed top, round belly, slight lean."""
    body = []
    for k in range(25):
        t = k / 24 * 2 * math.pi
        # teardrop param: narrow at top (t=pi), wide round bottom
        x = math.sin(t) * (math.sin(t / 2) ** 3)
        y = -math.cos(t)
        body.append((cx + x * r * 1.55 - (y + 1) * r * 0.10,
                     cy + y * r * 1.45))
    poly(d, body, fill=(64, 156, 235))
    line(d, body + [body[0]], OUTLINE, max(4, r * 0.20))
    ellipse(d, (cx - r * 0.45, cy + r * 0.15, cx - r * 0.12, cy + r * 0.78),
            fill=(190, 230, 255))


def draw_rain(d):
    # first fat drops only, and only over the laundry
    drops = [(430, 330, 26), (520, 306, 21), (612, 344, 29), (700, 318, 22),
             (788, 340, 27), (872, 316, 20), (940, 352, 24),
             (468, 700, 20), (585, 742, 24), (672, 688, 19),
             (752, 728, 23),
             (640, 820, 17)]
    for cx, cy, r in drops:
        drop(d, cx, cy, r)
    # splash rings where drops just hit the puddle
    for sx, sy in ((620, 946), (715, 958)):
        arc(d, (sx - 36, sy - 13, sx + 36, sy + 15), 0, 180,
             (64, 156, 235), 6)
        arc(d, (sx - 20, sy - 8, sx + 20, sy + 9), 0, 180,
             (64, 156, 235), 5)
        for dx in (-30, 0, 30):
            ellipse(d, (sx + dx - 5, sy - 34 - (10 if dx == 0 else 0),
                        sx + dx + 5, sy - 22 - (10 if dx == 0 else 0)),
                    fill=(64, 156, 235))


def main():
    img = Image.new("RGB", (W * S, H * S), (214, 242, 255))
    d = ImageDraw.Draw(img)
    draw_sky(d)
    draw_sun(d)
    draw_ground(d)
    draw_cloud(d)
    draw_laundry(d)
    draw_basket_and_cat(d)
    draw_owner(d)
    draw_rain(d)
    img = img.resize((W, H), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
