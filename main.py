#!/usr/bin/env python3
"""THE SKY WAITED — one frame: rain starts the second the laundry goes out.

Drawn entirely with Pillow shapes at 2x, downscaled to 1024x1024.
No external assets, fully deterministic. Writes /output/entry.png
(falls back to ./entry.png when /output is not writable, for local runs).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
W = H = 1024
INK = (24, 32, 54)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, sc(size))
    return ImageFont.load_default()


def drop(d, cx, cy, r, fill=(64, 156, 255)):
    """One fat teardrop: pointed top, round bottom, white glint."""
    d.polygon(pts([(cx, cy - r * 1.9), (cx - r * 0.82, cy + r * 0.35),
                   (cx + r * 0.82, cy + r * 0.35)]), fill=fill, outline=INK, width=sc(4))
    d.ellipse(box(cx - r, cy - r * 0.55, cx + r, cy + r * 1.25),
              fill=fill, outline=INK, width=sc(4))
    d.ellipse(box(cx - r * 0.45, cy - r * 0.1, cx - r * 0.05, cy + r * 0.55),
              fill=(214, 240, 255))


def splash(d, cx, cy, r, fill=(120, 200, 255)):
    """Crown splash where a drop just landed."""
    spikes = []
    for i in range(7):
        a = math.pi * (i / 6.0)
        spikes.append((cx + math.cos(a) * r, cy - math.sin(a) * r * 0.75))
        a2 = math.pi * ((i + 0.5) / 6.0)
        if i < 6:
            spikes.append((cx + math.cos(a2) * r * 0.45, cy - math.sin(a2) * r * 0.3))
    d.polygon(pts(spikes), fill=fill, outline=INK, width=sc(3))
    d.ellipse(box(cx - r * 0.75, cy - r * 0.16, cx + r * 0.75, cy + r * 0.2),
              fill=fill, outline=INK, width=sc(3))


def wet_spot(d, cx, cy, rx, ry, dark=False):
    outer, inner = ((30, 70, 150), (44, 92, 180)) if dark else \
        ((150, 182, 212), (172, 200, 226))
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=outer)
    d.ellipse(box(cx - rx * 0.55, cy - ry * 0.5, cx + rx * 0.3, cy + ry * 0.45),
              fill=inner)


def pin(d, x, y, color=(255, 190, 40)):
    d.rounded_rectangle(box(x - 7, y - 6, x + 7, y + 30), radius=sc(6),
                        fill=color, outline=INK, width=sc(3))


def main():
    img = Image.new("RGB", (sc(W), sc(H)), (126, 214, 255))
    d = ImageDraw.Draw(img)

    # ---- split sky: sunshine left, storm right, hard diagonal edge ----
    d.polygon(pts([(470, 0), (W, 0), (W, 860), (760, 860)]), fill=(84, 104, 140))
    d.polygon(pts([(470, 0), (760, 860), (700, 860), (410, 0)]), fill=(110, 138, 175))

    # sun, still shining on its half
    sx, sy, sr = 150, 138, 78
    for i in range(12):
        a = i * math.pi / 6
        d.line([sc(sx + math.cos(a) * (sr + 14)), sc(sy + math.sin(a) * (sr + 14)),
                sc(sx + math.cos(a) * (sr + 48)), sc(sy + math.sin(a) * (sr + 48))],
               fill=(255, 196, 0), width=sc(13))
    d.ellipse(box(sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 214, 64),
              outline=INK, width=sc(6))
    # sun's cheerful face — oblivious
    for ex in (sx - 30, sx + 30):
        d.ellipse(box(ex - 9, sy - 22, ex + 9, sy + 6), fill=INK)
    d.arc(box(sx - 34, sy - 6, sx + 34, sy + 46), 15, 165, fill=INK, width=sc(7))

    # ---- the smug cloud that waited for this exact second ----
    cloud = (58, 68, 92)
    for (cx, cy, rx, ry) in [(640, 96, 190, 105), (810, 70, 210, 120),
                              (950, 110, 170, 105), (740, 150, 230, 95),
                              (920, 165, 190, 85), (560, 150, 120, 80)]:
        d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=cloud)
    d.rectangle(box(470, 0, W, 120), fill=cloud)
    # lighter belly bumps so the silhouette reads
    for (cx, cy, rx, ry) in [(600, 205, 95, 42), (780, 228, 115, 46), (945, 212, 100, 42)]:
        d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=(78, 90, 116))
    # smug face: half-lidded eyes glancing down at the laundry, sly smirk
    for ex in (735, 845):
        d.ellipse(box(ex - 34, 96, ex + 34, 152), fill=(255, 255, 255),
                  outline=INK, width=sc(5))
        d.ellipse(box(ex - 16, 116, ex + 14, 148), fill=INK)  # pupils down-left
        d.rectangle(box(ex - 38, 88, ex + 38, 118), fill=cloud)  # heavy lids
        d.line([sc(ex - 38), sc(118), sc(ex + 38), sc(118)], fill=INK, width=sc(6))
    d.arc(box(745, 128, 845, 205), 20, 130, fill=(255, 255, 255), width=sc(9))

    # ---- ground: dry sunny grass left, first dark wet patch right ----
    d.rectangle(box(0, 842, W, H), fill=(86, 190, 92))
    d.polygon(pts([(700, 842), (W, 842), (W, H), (820, H)]), fill=(62, 150, 82))
    for (fx, fy, c) in [(80, 920, (255, 90, 120)), (180, 970, (255, 210, 60)),
                        (300, 915, (255, 120, 200)), (120, 985, (255, 255, 255))]:
        for k in range(5):
            a = k * 2 * math.pi / 5
            d.ellipse(box(fx + math.cos(a) * 13 - 11, fy + math.sin(a) * 13 - 11,
                          fx + math.cos(a) * 13 + 11, fy + math.sin(a) * 13 + 11), fill=c)
        d.ellipse(box(fx - 8, fy - 8, fx + 8, fy + 8), fill=(255, 170, 0))

    # ---- clothesline posts + sagging line ----
    for px in (66, 958):
        d.rectangle(box(px - 13, 330, px + 13, 860), fill=(140, 92, 52),
                    outline=INK, width=sc(5))
        d.ellipse(box(px - 20, 308, px + 20, 348), fill=(170, 115, 66),
                  outline=INK, width=sc(5))
    line_pts = []
    for i in range(41):
        t = i / 40
        x = 66 + t * (958 - 66)
        y = 352 + math.sin(t * math.pi) * 34
        line_pts.append((sc(x), sc(y)))
    d.line(line_pts, fill=INK, width=sc(7))

    def line_y(x):
        t = (x - 66) / (958 - 66)
        return 352 + math.sin(t * math.pi) * 34

    # ---- fresh laundry (left to right) ----
    # white shirt — the victim, already spotted
    x0, x1, top = 140, 330, line_y(235)
    d.polygon(pts([(x0 + 45, top), (x0, top + 55), (x0 + 38, top + 105),
                   (x0 + 38, top + 235), (x1 - 38, top + 235), (x1 - 38, top + 105),
                   (x1, top + 55), (x1 - 45, top)]),
              fill=(255, 255, 255), outline=INK, width=sc(6))
    d.arc(box(205, top - 28, 265, top + 30), 0, 180, fill=INK, width=sc(6))
    wet_spot(d, 215, top + 95, 42, 34)
    wet_spot(d, 272, top + 160, 34, 28)
    wet_spot(d, 190, top + 185, 26, 22)
    pin(d, 185, top - 4); pin(d, 288, top - 4, (255, 90, 120))

    # blue trousers
    x0, x1, top = 368, 482, line_y(425)
    d.polygon(pts([(x0, top), (x1, top), (x1 - 8, top + 250), (x1 - 52, top + 250),
                   (425, top + 105), (x0 + 52, top + 250), (x0 + 8, top + 250)]),
              fill=(52, 110, 220), outline=INK, width=sc(6))
    d.rectangle(box(x0, top, x1, top + 34), fill=(38, 84, 175), outline=INK, width=sc(5))
    wet_spot(d, 405, top + 130, 30, 40, dark=True)
    pin(d, 392, top - 4, (90, 220, 160)); pin(d, 458, top - 4)

    # red dress
    x0, x1, top = 522, 668, line_y(595)
    d.polygon(pts([(x0 + 38, top), (x1 - 38, top), (x1 - 52, top + 95),
                   (x1, top + 255), (x0, top + 255), (x0 + 52, top + 95)]),
              fill=(240, 62, 84), outline=INK, width=sc(6))
    d.rectangle(box(x0 + 46, top + 88, x1 - 46, top + 116), fill=(255, 214, 64),
                outline=INK, width=sc(4))
    for (dx, dy) in [(565, 160), (625, 195), (585, 225)]:
        d.ellipse(box(dx - 11, dy + top - 11, dx + 11, dy + top + 11),
                  fill=(255, 255, 255))
    wet_spot(d, 612, top + 60, 30, 26, dark=True)
    pin(d, 562, top - 4); pin(d, 630, top - 4, (90, 200, 255))

    # striped towel
    x0, x1, top = 700, 836, line_y(768)
    d.rectangle(box(x0, top, x1, top + 215), fill=(255, 170, 40),
                outline=INK, width=sc(6))
    for i, c in enumerate([(255, 255, 255), (240, 62, 84), (255, 255, 255)]):
        yy = top + 42 + i * 52
        d.rectangle(box(x0 + 4, yy, x1 - 4, yy + 26), fill=c)
    wet_spot(d, 760, top + 30, 38, 24)
    pin(d, 728, top - 4, (255, 90, 120)); pin(d, 808, top - 4, (90, 220, 160))

    # two socks, already dripping
    for i, sx0 in enumerate((862, 918)):
        top = line_y(sx0 + 20)
        d.polygon(pts([(sx0, top), (sx0 + 42, top), (sx0 + 42, top + 95),
                       (sx0 + 66, top + 125), (sx0 + 58, top + 158),
                       (sx0 + 6, top + 140), (sx0, top + 110)]),
                  fill=(150, 220, 255) if i == 0 else (255, 160, 210),
                  outline=INK, width=sc(5))
        pin(d, sx0 + 21, top - 4)
        drop(d, sx0 + 34, top + 195, 13)

    # ---- first fat drops: sparse, huge, unmistakable ----
    for (cx, cy, r) in [(250, 300, 26), (430, 272, 22), (600, 305, 28),
                        (765, 282, 23), (905, 300, 20), (340, 640, 20),
                        (690, 655, 22), (880, 620, 18), (150, 660, 17)]:
        drop(d, cx, cy, r)
    # splashes on the line's victims + ground
    splash(d, 235, line_y(235) + 8, 44)
    splash(d, 595, line_y(595) + 6, 40)
    splash(d, 768, line_y(768) + 6, 36)
    splash(d, 330, 905, 52)
    splash(d, 700, 940, 58)
    splash(d, 905, 895, 44)
    # thin rain streaks only under the cloud
    for (x, y) in [(520, 300), (655, 335), (820, 320), (955, 345),
                   (575, 470), (725, 500), (870, 465), (480, 560), (800, 600)]:
        d.line([sc(x), sc(y), sc(x - 16), sc(y + 62)], fill=(170, 220, 255), width=sc(7))

    # ---- owner: just hung the last piece, realization lands ----
    cx = 470
    # arms thrown up (behind body), last clothespin still in right hand
    d.line([sc(cx - 95), sc(880), sc(cx - 215), sc(700)], fill=(255, 196, 150), width=sc(52))
    d.line([sc(cx + 95), sc(880), sc(cx + 225), sc(688)], fill=(255, 196, 150), width=sc(52))
    for hx, hy in [(cx - 228, 688), (cx + 238, 676)]:
        d.ellipse(box(hx - 34, hy - 34, hx + 34, hy + 34), fill=(255, 196, 150),
                  outline=INK, width=sc(5))
    pin(d, cx + 252, 640, (255, 90, 120))
    # body
    d.polygon(pts([(cx - 125, H), (cx - 105, 845), (cx + 105, 845), (cx + 125, H)]),
              fill=(0, 168, 150), outline=INK, width=sc(6))
    d.polygon(pts([(cx - 105, 845), (cx - 160, 905), (cx - 95, 945), (cx - 70, 880)]),
              fill=(0, 140, 128), outline=INK, width=sc(5))
    d.polygon(pts([(cx + 105, 845), (cx + 160, 905), (cx + 95, 945), (cx + 70, 880)]),
              fill=(0, 140, 128), outline=INK, width=sc(5))
    # head
    hy = 735
    d.ellipse(box(cx - 105, hy - 105, cx + 105, hy + 105), fill=(255, 196, 150),
              outline=INK, width=sc(6))
    # hair + bun
    d.pieslice(box(cx - 108, hy - 112, cx + 108, hy + 60), 180, 360,
               fill=(74, 44, 28), outline=INK, width=sc(5))
    d.ellipse(box(cx + 48, hy - 150, cx + 122, hy - 76), fill=(74, 44, 28),
              outline=INK, width=sc(5))
    # horrified face: wide eyes staring up at the cloud, O mouth
    for ex in (cx - 42, cx + 42):
        d.ellipse(box(ex - 27, hy - 38, ex + 27, hy + 26), fill=(255, 255, 255),
                  outline=INK, width=sc(5))
        d.ellipse(box(ex - 11, hy - 36, ex + 13, hy - 8), fill=INK)  # pupils up
        d.line([sc(ex - 30), sc(hy - 58), sc(ex + 28), sc(hy - 72)],
               fill=INK, width=sc(8))  # raised brows
    d.ellipse(box(cx - 24, hy + 42, cx + 24, hy + 92), fill=(120, 40, 48),
              outline=INK, width=sc(5))
    d.ellipse(box(cx - 13, hy + 66, cx + 13, hy + 88), fill=(240, 110, 130))
    for bx in (cx - 72, cx + 72):  # shocked blush
        d.ellipse(box(bx - 20, hy + 30, bx + 20, hy + 56), fill=(255, 150, 140))
    # the drop that lands right on her forehead
    splash(d, cx - 8, hy - 98, 46)
    drop(d, cx - 150, hy - 140, 17)

    # tipped empty basket at her feet — she JUST finished
    bx, by = 168, 928
    d.polygon(pts([(bx - 95, by - 55), (bx + 95, by - 55), (bx + 70, by + 62),
                   (bx - 70, by + 62)]), fill=(196, 140, 80), outline=INK, width=sc(6))
    for i in range(3):
        yy = by - 22 + i * 34
        d.line([sc(bx - 88 + i * 6), sc(yy), sc(bx + 88 - i * 6), sc(yy)],
               fill=(150, 102, 54), width=sc(8))
    d.rectangle(box(bx - 102, by - 72, bx + 102, by - 48), fill=(170, 115, 66),
                outline=INK, width=sc(5))
    pin(d, 300, 965, (90, 200, 255))
    pin(d, 640, 975, (255, 190, 40))

    # ---- speech bubble: the betrayal, in one word ----
    d.polygon(pts([(300, 600), (385, 685), (245, 638)]), fill=(255, 255, 255),
              outline=INK, width=sc(5))
    d.rounded_rectangle(box(30, 548, 338, 642), radius=sc(42), fill=(255, 255, 255),
                        outline=INK, width=sc(6))
    d.polygon(pts([(250, 628), (385, 685), (215, 640)]), fill=(255, 255, 255))
    f = font(40)
    d.text((sc(184), sc(596)), "SERIOUSLY?!", font=f, fill=INK, anchor="mm")

    out = img.resize((W, H), Image.LANCZOS)
    dest = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        out.save(dest, optimize=True)
    except OSError:
        dest = os.path.join(os.getcwd(), "entry.png")
        out.save(dest, optimize=True)
    print(f"wrote {dest}: {out.width}x{out.height}, {os.path.getsize(dest)} bytes")


if __name__ == "__main__":
    main()
