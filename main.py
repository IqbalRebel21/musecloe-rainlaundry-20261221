#!/usr/bin/env python3
"""The Sky Waited for the Last Peg.

One frame, one joke, no text: the sun still shines on the owner while
a single smug cloud parks exactly over the fresh laundry and drops
the first fat raindrop straight onto the whitest shirt -- her hand is
still on the peg. Flat illustration drawn with Pillow, supersampled,
quantized to a small palette PNG (1024x1024).
"""
import math
import os
import sys

from PIL import Image, ImageDraw

S = 2                       # supersampling factor
W = H = 1024
INK = (34, 44, 72)          # bold navy outline everywhere


def sc(v):
    return v * S


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


def ellipse(d, box, **kw):
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], **kw)


def rrect(d, box, radius, **kw):
    d.rounded_rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
                        radius=sc(radius), **kw)


def poly(d, coords, **kw):
    d.polygon(pts(coords), **kw)


def line(d, coords, fill, width):
    d.line(pts(coords), fill=fill, width=max(1, int(sc(width))),
           joint="curve")
    for x, y in (coords[0], coords[-1]):
        r = width / 2
        ellipse(d, (x - r, y - r, x + r, y + r), fill=fill)


def arc(d, box, start, end, fill, width):
    d.arc([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
          start, end, fill=fill, width=max(1, int(sc(width))))


def shape(d, coords, fill, width=7):
    poly(d, coords, fill=fill)
    line(d, list(coords) + [coords[0]], INK, width)


def blob(d, cx, cy, rx, ry, fill, width=7):
    ellipse(d, (cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
            outline=INK, width=max(1, int(sc(width))))


def drop(d, cx, cy, r):
    """Fat teardrop: pointed top, round belly, bright highlight."""
    body = []
    for k in range(29):
        t = k / 28 * 2 * math.pi
        x = math.sin(t) * (math.sin(t / 2) ** 3)
        y = -math.cos(t)
        body.append((cx + x * r * 1.5, cy + y * r * 1.45))
    poly(d, body, fill=(52, 148, 235))
    line(d, body + [body[0]], INK, max(4, r * 0.16))
    ellipse(d, (cx - r * 0.46, cy + r * 0.10, cx - r * 0.14,
                cy + r * 0.72), fill=(195, 232, 255))


# ------------------------------------------------------------------ sky
def draw_sky(d):
    top, bottom = (82, 176, 242), (222, 244, 255)
    for y in range(0, H, 4):
        t = y / H
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                    for i in range(3))
        d.rectangle([0, sc(y), sc(W), sc(y + 4)], fill=col)
    for cx, cy, r in ((300, 108, 40), (342, 94, 48), (388, 110, 34),
                      (92, 322, 28), (128, 310, 34), (164, 324, 25)):
        ellipse(d, (cx - r, cy - r * 0.6, cx + r, cy + r * 0.6),
                fill=(255, 255, 255))


def draw_sun(d):
    cx, cy, r = 126, 130, 76
    for k in range(12):
        a = math.radians(k * 30 + 8)
        line(d, [(cx + math.cos(a) * (r + 13), cy + math.sin(a) * (r + 13)),
                 (cx + math.cos(a) * (r + 44), cy + math.sin(a) * (r + 44))],
             (255, 176, 32), 16)
    blob(d, cx, cy, r, r, (255, 205, 55))
    # sunglasses: the sun saw nothing, the sun is not involved
    rrect(d, (cx - 58, cy - 24, cx - 7, cy + 12), 13, fill=INK)
    rrect(d, (cx + 7, cy - 24, cx + 58, cy + 12), 13, fill=INK)
    line(d, [(cx - 7, cy - 13), (cx + 7, cy - 13)], INK, 9)
    line(d, [(cx - 50, cy - 17), (cx - 28, cy + 2)], (140, 210, 250), 7)
    line(d, [(cx + 15, cy - 17), (cx + 37, cy + 2)], (140, 210, 250), 7)
    arc(d, (cx - 24, cy + 16, cx + 24, cy + 54), 15, 165, INK, 8)


def draw_cloud(d):
    """One dark cloud, parked precisely over the laundry. Smug."""
    dark, darker = (66, 80, 108), (48, 60, 86)
    for cx, cy, r in ((545, 190, 92), (665, 142, 118), (805, 136, 124),
                      (922, 182, 92)):
        ellipse(d, (cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=dark)
    rrect(d, (462, 178, 1002, 268), 42, fill=dark)
    line(d, [(488, 264), (976, 264)], INK, 8)
    arc(d, (547, 48, 783, 236), 185, 332, INK, 8)
    arc(d, (681, 37, 929, 235), 198, 348, INK, 8)
    arc(d, (830, 108, 1014, 256), 248, 58, INK, 8)
    arc(d, (453, 116, 637, 264), 128, 262, INK, 8)
    for cx, cy, r in ((575, 246, 66), (730, 252, 82), (880, 246, 62)):
        ellipse(d, (cx - r, cy - r * 0.32, cx + r, cy + r * 0.32),
                 fill=darker)
    # half-lidded eyes looking down at its target, one brow raised
    for ex in (692, 782):
        ellipse(d, (ex - 19, 168, ex + 19, 202), fill=(255, 255, 255))
        ellipse(d, (ex - 8, 184, ex + 8, 201), fill=INK)
        line(d, [(ex - 20, 178), (ex + 20, 178)], dark, 12)
    arc(d, (700, 184, 786, 236), 25, 130, (255, 255, 255), 9)   # smirk
    arc(d, (652, 138, 722, 172), 200, 335, (255, 255, 255), 9)
    line(d, [(756, 162), (816, 156)], (255, 255, 255), 9)


def draw_ground(d):
    poly(d, [(0, 832), (W, 832), (W, H), (0, H)], fill=(98, 188, 92))
    poly(d, [(0, 832), (W, 832), (W, 878), (0, 878)],
         fill=(124, 206, 108))
    # wet grass only inside the rain shaft
    poly(d, [(520, 832), (W, 832), (W, H), (585, H)], fill=(70, 158, 80))
    line(d, [(0, 832), (W, 832)], INK, 7)
    for gx in (52, 140, 235, 330, 420):
        for dx, tilt in ((-11, -8), (0, 0), (11, 8)):
            line(d, [(gx + dx, 968), (gx + dx + tilt, 930)],
                 (52, 140, 62), 7)
    for fx, fy, col in ((88, 902, (255, 110, 150)),
                        (205, 944, (255, 205, 55)),
                        (318, 896, (255, 255, 255))):
        for k in range(5):
            a = math.radians(k * 72)
            ellipse(d, (fx + math.cos(a) * 12 - 10,
                        fy + math.sin(a) * 12 - 10,
                        fx + math.cos(a) * 12 + 10,
                        fy + math.sin(a) * 12 + 10), fill=col)
        ellipse(d, (fx - 8, fy - 8, fx + 8, fy + 8), fill=(255, 160, 40))
    # the one puddle, only under the laundry
    ellipse(d, (566, 914, 946, 984), fill=(120, 195, 240),
            outline=INK, width=int(sc(6)))
    ellipse(d, (640, 934, 852, 962), fill=(172, 222, 250))


def draw_rain_shaft(img):
    """Translucent curtain with a hard edge: rain exists only here."""
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    poly(od, [(462, 262), (1002, 262), (1002, 836), (528, 836)],
         fill=(110, 185, 240, 88))
    img.alpha_composite(overlay)


# -------------------------------------------------------------- laundry
LINE_Y = lambda x: 338 + 40 * math.sin(math.pi * (x - 318) / 650)


def peg(d, x, col):
    y = LINE_Y(x)
    rrect(d, (x - 9, y - 27, x + 9, y + 22), 6, fill=col,
          outline=INK, width=int(sc(5)))


def shirt(d, x0, x1, top, length, fill, stripe=None):
    w = x1 - x0
    shape(d, [(x0, top + 36), (x0 + w * 0.24, top - 4),
              (x0 + w * 0.31, top + 82), (x0 + 8, top + 110)], fill)
    shape(d, [(x1, top + 36), (x1 - w * 0.24, top - 4),
              (x1 - w * 0.31, top + 82), (x1 - 8, top + 110)], fill)
    shape(d, [(x0 + w * 0.22, top), (x1 - w * 0.22, top),
              (x1 - w * 0.22, top + length),
              (x0 + w * 0.22, top + length)], fill)
    arc(d, ((x0 + x1) / 2 - 36, top - 18, (x0 + x1) / 2 + 36, top + 32),
        0, 180, INK, 7)
    if stripe:
        poly(d, [(x0 + w * 0.22, top + length - 44),
                 (x1 - w * 0.22, top + length - 44),
                 (x1 - w * 0.22, top + length - 15),
                 (x0 + w * 0.22, top + length - 15)], fill=stripe)
        line(d, [(x0 + w * 0.22, top + length - 44),
                 (x1 - w * 0.22, top + length - 44)], INK, 5)


def wet_spots(d, spots):
    for cx, cy, rx, ry in spots:
        ellipse(d, (cx - rx, cy - ry, cx + rx, cy + ry),
                fill=(165, 206, 238))


def draw_laundry(d):
    for px in (318, 968):
        line(d, [(px, 316), (px, 848)], (120, 82, 52), 17)
        line(d, [(px - 33, 338), (px + 33, 338)], (120, 82, 52), 13)
    line(d, [(318 + i * 20, LINE_Y(318 + i * 20)) for i in range(34)],
         INK, 6)

    # red tee at the sunny edge -- still dry, still innocent
    shirt(d, 332, 498, LINE_Y(415) + 6, 198, (238, 84, 84),
          stripe=(255, 255, 255))
    # THE white shirt, centre stage
    shirt(d, 512, 752, LINE_Y(632) + 4, 262, (255, 255, 255))
    wet_spots(d, [(588, 606, 24, 16), (692, 616, 20, 14)])
    # blue trousers
    tx0, tx1, ttop = 762, 852, LINE_Y(807) + 4
    shape(d, [(tx0, ttop), (tx1, ttop), (tx1 - 5, ttop + 232),
              (tx1 - 38, ttop + 232), (807, ttop + 92),
              (tx0 + 38, ttop + 232), (tx0 + 5, ttop + 232)],
          (64, 110, 200))
    line(d, [(tx0, ttop + 32), (tx1, ttop + 32)], INK, 6)
    wet_spots(d, [(788, 500, 16, 24), (830, 556, 13, 20)])
    # one doomed sock
    sx, sy = 884, LINE_Y(884) + 2
    shape(d, [(sx - 18, sy), (sx + 18, sy), (sx + 18, sy + 78),
              (sx + 37, sy + 102), (sx + 32, sy + 130),
              (sx - 18, sy + 130)], (255, 140, 180))
    line(d, [(sx - 18, sy + 23), (sx + 18, sy + 23)], (238, 84, 84), 9)
    # yellow towel at the far end
    wx0, wx1, wtop = 916, 962, LINE_Y(939) + 4
    shape(d, [(wx0, wtop), (wx1, wtop), (wx1, wtop + 196),
              (wx0, wtop + 196)], (255, 196, 48))
    for i, col in enumerate([(238, 84, 84), (255, 255, 255),
                             (238, 84, 84)]):
        yy = wtop + 140 + i * 17
        line(d, [(wx0 + 4, yy), (wx1 - 4, yy)], col, 10)

    for x, col in ((360, (255, 196, 48)), (472, (64, 180, 220)),
                   (548, (238, 84, 84)), (716, (255, 196, 48)),
                   (776, (120, 205, 108)), (840, (238, 84, 84)),
                   (884, (255, 196, 48)), (939, (64, 180, 220))):
        peg(d, x, col)


def draw_first_drop(d):
    """The punchline: one enormous first drop splatting the white shirt."""
    cx, cy = 634, 522
    # spreading wet splat kept inside the shirt, short splash ticks
    ellipse(d, (cx - 68, cy - 26, cx + 68, cy + 66),
            fill=(165, 206, 238))
    for dx, dy in ((-74, -44), (-38, -70), (6, -80), (48, -64),
                   (78, -36)):
        line(d, [(cx + dx * 0.62, cy + dy * 0.62), (cx + dx, cy + dy)],
             (52, 148, 235), 10)
        blob(d, cx + dx, cy + dy, 9, 9, (52, 148, 235), width=4)
    drop(d, cx, cy, 48)
    # drips already escaping the hem
    for dx in (566, 634, 702):
        drop(d, dx, LINE_Y(632) + 292, 14)


# ---------------------------------------------------------------- owner
def draw_owner(d):
    skin, top_col = (255, 199, 154), (18, 166, 158)
    # neck first so the head sits on the body, then torso cropped by
    # the frame: she is big, foreground, frozen
    shape(d, [(198, 656), (266, 656), (266, 748), (198, 748)], skin)
    shape(d, [(118, 716), (346, 716), (388, 790), (402, 1024),
              (58, 1024), (72, 790)], top_col)
    poly(d, [(66, 948), (394, 948), (402, 1024), (58, 1024)],
         fill=(14, 138, 132))
    arc(d, (182, 700, 282, 772), 0, 180, INK, 8)   # collar scoop
    # spare pegs clipped to her collar -- she was mid-job
    for px, col in ((140, (255, 196, 48)), (182, (238, 84, 84))):
        rrect(d, (px - 10, 752, px + 10, 806), 6, fill=col,
              outline=INK, width=int(sc(5)))
    # left arm hanging, one more peg in hand, suddenly useless
    line(d, [(108, 756), (66, 900)], skin, 38)
    line(d, [(112, 748), (88, 806)], top_col, 56)
    blob(d, 64, 916, 26, 26, skin, width=6)
    rrect(d, (50, 902, 72, 956), 6, fill=(64, 180, 220),
          outline=INK, width=int(sc(5)))
    # right arm stretched up, hand still ON the white shirt's peg
    line(d, [(356, 756), (462, 578), (540, 404)], skin, 36)
    line(d, [(352, 750), (398, 668)], top_col, 58)
    blob(d, 546, 396, 24, 24, skin, width=6)
    # head: big enough for the betrayal to read at thumbnail size
    blob(d, 232, 574, 120, 126, skin, width=8)
    blob(d, 138, 474, 42, 38, (84, 52, 38), width=7)          # bun
    arc(d, (114, 452, 350, 622), 182, 358, (84, 52, 38), 40)  # hair sweep
    blob(d, 114, 594, 17, 24, skin, width=6)
    blob(d, 350, 594, 17, 24, skin, width=6)
    # eyes locked sideways-up on the giant drop
    for ex in (188, 282):
        ellipse(d, (ex - 33, 540, ex + 33, 608), fill=(255, 255, 255),
                outline=INK, width=int(sc(6)))
        ellipse(d, (ex + 6, 542, ex + 32, 576), fill=INK)
        ellipse(d, (ex + 19, 547, ex + 28, 557), fill=(255, 255, 255))
    # brows shot up, uneven -- she knows exactly what the sky did
    arc(d, (146, 492, 232, 552), 195, 342, INK, 11)
    arc(d, (246, 482, 330, 544), 198, 345, INK, 11)
    arc(d, (222, 592, 258, 628), 300, 105, (214, 140, 96), 7)  # nose
    # the little 'o' of realization
    ellipse(d, (206, 636, 260, 694), fill=(146, 58, 58),
            outline=INK, width=int(sc(6)))
    ellipse(d, (220, 668, 246, 688), fill=(226, 110, 110))
    for cx in (156, 312):
        ellipse(d, (cx - 25, 618, cx + 25, 650), fill=(255, 158, 138))


def draw_basket_and_cat(d):
    # basket beside her: half the wash never even made it to the line
    shape(d, [(424, 862), (592, 862), (570, 992), (446, 992)],
          (196, 138, 78))
    for yy in (898, 932, 962):
        line(d, [(434, yy), (582, yy)], (150, 98, 52), 9)
    for xx in (472, 508, 544):
        line(d, [(xx, 868), (xx - 5, 986)], (150, 98, 52), 8)
    rrect(d, (438, 826, 520, 870), 10, fill=(255, 255, 255),
          outline=INK, width=int(sc(6)))
    line(d, [(442, 848), (516, 848)], (64, 180, 220), 9)
    shape(d, [(452, 868), (500, 868), (500, 920), (452, 920)],
          (255, 140, 180), width=6)
    # cat in the basket, dry, eyes shut, deeply unbothered
    fur = (70, 74, 92)
    blob(d, 548, 822, 46, 42, fur, width=7)
    shape(d, [(514, 798), (520, 756), (544, 788)], fur)
    shape(d, [(582, 798), (576, 756), (552, 788)], fur)
    shape(d, [(521, 790), (525, 770), (538, 786)], (255, 160, 180),
          width=4)
    shape(d, [(575, 790), (571, 770), (558, 786)], (255, 160, 180),
          width=4)
    for ex in (530, 566):
        arc(d, (ex - 13, 814, ex + 13, 836), 15, 165, (255, 255, 255), 6)
    poly(d, [(543, 836), (553, 836), (548, 845)], fill=(255, 140, 170))
    arc(d, (534, 840, 562, 862), 15, 165, (255, 255, 255), 5)
    blob(d, 516, 866, 20, 13, fur, width=5)   # paws on the rim
    blob(d, 580, 866, 20, 13, fur, width=5)


def draw_rain(d):
    # only the first drops, and only over the laundry
    for cx, cy, r in ((512, 322, 17), (596, 300, 20), (706, 310, 18),
                      (800, 326, 21), (884, 304, 16), (946, 332, 19),
                      (660, 724, 18), (770, 700, 16), (862, 736, 18),
                      (724, 812, 14)):
        drop(d, cx, cy, r)
    for sx, sy in ((668, 950), (800, 962)):
        arc(d, (sx - 34, sy - 12, sx + 34, sy + 14), 0, 180,
             (52, 148, 235), 6)
        for dx in (-28, 0, 28):
            ellipse(d, (sx + dx - 5, sy - 32 - (9 if dx == 0 else 0),
                        sx + dx + 5, sy - 21 - (9 if dx == 0 else 0)),
                    fill=(52, 148, 235))


# ----------------------------------------------------------------- main
def render():
    img = Image.new("RGBA", (W * S, H * S), (222, 244, 255, 255))
    d = ImageDraw.Draw(img)
    draw_sky(d)
    draw_sun(d)
    draw_ground(d)
    draw_rain_shaft(img)
    d = ImageDraw.Draw(img)
    draw_cloud(d)
    draw_laundry(d)
    draw_basket_and_cat(d)
    draw_owner(d)
    draw_first_drop(d)
    draw_rain(d)
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    # flat colours quantize cleanly: much smaller PNG (tie-break)
    return img.quantize(colors=256, method=Image.MEDIANCUT)


def save(img):
    """Write entry.png wherever the grader can find it; never crash on
    one bad path. Honours $MAKEFUN_OUTPUT_DIR (dir or .png file) and an
    optional argv[1], then falls back to /output, ./output, ./entry.png.
    Extra copies are best-effort so at least one always lands."""
    candidates = []
    for raw in (os.environ.get("MAKEFUN_OUTPUT_DIR"),
                sys.argv[1] if len(sys.argv) > 1 else None):
        if raw and raw.strip():
            raw = raw.strip()
            candidates.append(raw if raw.lower().endswith(".png")
                              else os.path.join(raw, "entry.png"))
    candidates += ["/output/entry.png",
                   os.path.join("output", "entry.png"),
                   "entry.png"]
    saved, seen = [], set()
    for path in candidates:
        if path in seen:
            continue
        seen.add(path)
        try:
            parent = os.path.dirname(os.path.abspath(path))
            os.makedirs(parent, exist_ok=True)
            img.save(path, optimize=True)
            saved.append(path)
        except Exception:
            continue
    if not saved:
        raise SystemExit("could not write entry.png anywhere")
    print("wrote " + ", ".join(saved))


def main():
    save(render())


if __name__ == "__main__":
    main()
