#!/usr/bin/env python3
"""Draw the Cutest Puppy — a single cute puppy image, drawn entirely with code.

Entry for make.fun bounty "Draw the Cutest Puppy"
(u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8).

The program draws ONE puppy portrait with PIL shapes only (ellipses,
polygons, arcs, gradients, soft blurs) — no photo, no copied artwork, no
network — and writes it to /output/entry.png (1024x1024, well under 1 MiB).

Technique: everything is drawn at 2x supersampling (2048x2048) on layered
transparent canvases, then downscaled with LANCZOS for smooth, soft edges.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2                      # supersampling factor
W, H = 1024, 1024          # final size
CW, CH = W * S, H * S      # canvas size

# ---------------------------------------------------------------- palette
CREAM_BG_TOP = (255, 243, 224)
CREAM_BG_BOT = (255, 224, 184)
GLOW = (255, 244, 214)
FUR = (232, 178, 110)          # warm golden tan
FUR_DARK = (198, 138, 74)
FUR_LIGHT = (247, 208, 158)
EAR = (146, 96, 52)            # floppy ears, chocolate brown
EAR_INNER = (120, 74, 40)
MUZZLE = (252, 231, 196)
NOSE = (43, 27, 18)
EYE = (46, 28, 18)
TONGUE = (244, 130, 158)
TONGUE_DARK = (226, 102, 132)
BLUSH = (244, 150, 150)
COLLAR = (214, 69, 69)
COLLAR_DARK = (178, 48, 48)
GOLD = (240, 196, 84)
INK = (90, 58, 32)             # soft brown for lines / text
HEART = (238, 110, 130)


def layer():
    return Image.new("RGBA", (CW, CH), (0, 0, 0, 0))


def paste(base, img):
    base.alpha_composite(img)


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse([v * S for v in box], fill=fill, outline=outline, width=width * S)


def polygon(d, pts, fill=None, outline=None):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline)


def arc(d, box, start, end, fill=None, width=1):
    d.arc([v * S for v in box], start, end, fill=fill, width=width * S)


def line(d, pts, fill=None, width=1):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=width * S,
           joint="curve")


def soft_ellipse(base, box, fill, blur):
    """A blurred ellipse (for shadows, blush, glow)."""
    lay = layer()
    d = ImageDraw.Draw(lay)
    ellipse(d, box, fill=fill)
    lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
    paste(base, lay)


def heart(d, cx, cy, size, fill):
    """A little heart centred at (cx, cy), `size` = half-width."""
    r = size * 0.55
    ellipse(d, (cx - size, cy - size * 0.55, cx - size + 2 * r,
                cy - size * 0.55 + 2 * r), fill=fill)
    ellipse(d, (cx + size - 2 * r, cy - size * 0.55, cx + size,
                cy - size * 0.55 + 2 * r), fill=fill)
    polygon(d, [(cx - size, cy - size * 0.1), (cx + size, cy - size * 0.1),
                (cx, cy + size * 1.05)], fill=fill)


def paw_print(d, cx, cy, size, fill):
    """A small paw print: one big pad + three toes."""
    ellipse(d, (cx - size * 0.55, cy - size * 0.1, cx + size * 0.55,
                cy + size * 0.75), fill=fill)
    for dx, dy in ((-0.62, -0.55), (0.0, -0.72), (0.62, -0.55)):
        ellipse(d, (cx + dx * size - size * 0.26, cy + dy * size - size * 0.26,
                    cx + dx * size + size * 0.26, cy + dy * size + size * 0.26),
                fill=fill)


# ---------------------------------------------------------------- background
def make_background():
    bg = Image.new("RGBA", (CW, CH))
    d = ImageDraw.Draw(bg)
    # vertical warm gradient
    for y in range(CH):
        t = y / CH
        col = tuple(int(CREAM_BG_TOP[i] + (CREAM_BG_BOT[i] - CREAM_BG_TOP[i]) * t)
                    for i in range(3)) + (255,)
        d.line([(0, y), (CW, y)], fill=col)
    # soft radial glow behind the puppy
    glow = layer()
    gd = ImageDraw.Draw(glow)
    ellipse(gd, (180, 90, 844, 900), fill=GLOW + (255,))
    glow = glow.filter(ImageFilter.GaussianBlur(90 * S))
    paste(bg, glow)
    # faint background paw prints and hearts
    faint = layer()
    fd = ImageDraw.Draw(faint)
    for (x, y, s, a) in [(120, 180, 26, 46), (900, 150, 22, 40),
                         (90, 700, 24, 38), (920, 720, 26, 44),
                         (180, 920, 20, 36), (860, 930, 20, 36)]:
        paw_print(fd, x, y, s, (214, 164, 110, a))
    for (x, y, s, a) in [(150, 330, 14, 60), (880, 340, 12, 54),
                         (120, 520, 11, 48), (905, 520, 13, 52)]:
        heart(fd, x, y, s, HEART + (a,))
    paste(bg, faint)
    return bg


# ------------------------------------------------------------------- ears
def make_ear(angle, cx, cy, w, h):
    """One floppy ear: a long rounded shape, rotated, on its own layer."""
    ear = Image.new("RGBA", (int(w * 2 * S), int(h * 2 * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(ear)
    # main ear body: tall ellipse, slightly tapered by overlaying
    d.ellipse([w * 0.18 * S, h * 0.05 * S, w * 1.82 * S, h * 1.95 * S],
              fill=EAR + (255,))
    # inner ear shading
    d.ellipse([w * 0.42 * S, h * 0.28 * S, w * 1.55 * S, h * 1.75 * S],
              fill=EAR_INNER + (255,))
    d.ellipse([w * 0.58 * S, h * 0.45 * S, w * 1.38 * S, h * 1.55 * S],
              fill=(150, 100, 58, 255))
    ear = ear.rotate(angle, resample=Image.BICUBIC, expand=True)
    # paste centred at (cx, cy) in canvas coords
    base = layer()
    base.alpha_composite(ear, (int(cx * S - ear.width // 2),
                               int(cy * S - ear.height // 2)))
    return base


# -------------------------------------------------------------------- puppy
def draw_puppy():
    img = make_background()

    # ground shadow
    soft_ellipse(img, (300, 930, 724, 990), (120, 80, 40, 90), 18)

    # ---- floppy ears (behind the head) ----
    paste(img, make_ear(-24, 236, 470, 150, 330))
    paste(img, make_ear(24, 788, 470, 150, 330))

    # ---- head ----
    head = layer()
    d = ImageDraw.Draw(head)
    # soft drop shadow under the head
    ellipse(d, (216, 196, 808, 766), fill=(150, 100, 50, 60))
    head = head.filter(ImageFilter.GaussianBlur(6 * S))
    paste(img, head)

    head = layer()
    d = ImageDraw.Draw(head)
    # main head + wide cheeks
    ellipse(d, (212, 182, 812, 762), fill=FUR + (255,))
    ellipse(d, (216, 560, 420, 740), fill=FUR + (255,))
    ellipse(d, (604, 560, 808, 740), fill=FUR + (255,))
    # lighter forehead / face centre
    ellipse(d, (330, 210, 694, 560), fill=FUR_LIGHT + (255,))
    # forehead tuft: three little rounded fur bumps
    ellipse(d, (466, 182, 508, 220), fill=FUR_DARK + (255,))
    ellipse(d, (498, 172, 544, 218), fill=FUR + (255,))
    ellipse(d, (528, 184, 566, 220), fill=FUR_DARK + (255,))
    paste(img, head)

    # ---- blush (soft, under the eyes) ----
    soft_ellipse(img, (268, 540, 372, 606), BLUSH + (150,), 10)
    soft_ellipse(img, (652, 540, 756, 606), BLUSH + (150,), 10)

    # ---- muzzle ----
    mz = layer()
    d = ImageDraw.Draw(mz)
    ellipse(d, (372, 520, 652, 700), fill=MUZZLE + (255,))
    ellipse(d, (392, 540, 632, 660), fill=(253, 238, 210, 255))
    paste(img, mz)

    # ---- eyes: huge, round, glossy ----
    for cx in (392, 632):
        eye = layer()
        d = ImageDraw.Draw(eye)
        # eye white (barely visible rim, mostly big dark eye)
        ellipse(d, (cx - 66, 372, cx + 66, 500), fill=(255, 251, 244, 255))
        # big dark eye
        ellipse(d, (cx - 58, 380, cx + 58, 496), fill=EYE + (255,))
        # iris ring (warm brown halo)
        ellipse(d, (cx - 46, 392, cx + 46, 484), fill=(96, 58, 28, 255))
        ellipse(d, (cx - 34, 404, cx + 34, 472), fill=(20, 12, 8, 255))
        # catchlights: one big, one small
        ellipse(d, (cx - 30, 396, cx + 2, 428), fill=(255, 255, 255, 255))
        ellipse(d, (cx + 12, 452, cx + 30, 470), fill=(255, 255, 255, 220))
        # tiny sparkle
        ellipse(d, (cx - 40, 440, cx - 30, 450), fill=(255, 255, 255, 200))
        # lashes: short strokes fanning from the top-outer rim
        for ang in ((200, 218, 236) if cx < 512 else (304, 322, 340)):
            a = math.radians(ang)
            x1 = cx + 64 * math.cos(a)
            y1 = 436 + 64 * math.sin(a)
            x2 = cx + 80 * math.cos(a)
            y2 = 436 + 80 * math.sin(a)
            line(d, [(x1, y1), (x2, y2)], fill=EYE + (255,), width=5)
        paste(img, eye)

    # ---- nose: big shiny rounded nose ----
    nose = layer()
    d = ImageDraw.Draw(nose)
    polygon(d, [(452, 548), (572, 548), (560, 596), (512, 616), (464, 596)],
            fill=NOSE + (255,))
    ellipse(d, (452, 540, 572, 600), fill=NOSE + (255,))
    ellipse(d, (470, 548, 516, 572), fill=(255, 255, 255, 110))
    paste(img, nose)

    # ---- mouth + tongue ----
    mo = layer()
    d = ImageDraw.Draw(mo)
    # smile curves from the nose down to each side
    arc(d, (452, 600, 512, 664), 10, 170, fill=INK + (255,), width=6)
    arc(d, (512, 600, 572, 664), 10, 170, fill=INK + (255,), width=6)
    # tongue sticking out, slightly to the puppy's left
    ellipse(d, (486, 626, 556, 730), fill=TONGUE + (255,))
    ellipse(d, (486, 626, 556, 700), fill=(250, 160, 182, 255))
    line(d, [(521, 650), (521, 712)], fill=TONGUE_DARK + (255,), width=4)
    paste(img, mo)

    # ---- whisker dots on the muzzle ----
    wk = layer()
    d = ImageDraw.Draw(wk)
    for (x, y) in [(420, 600), (436, 632), (604, 600), (588, 632)]:
        ellipse(d, (x - 4, y - 4, x + 4, y + 4), fill=(160, 110, 70, 160))
    paste(img, wk)

    # ---- collar with a golden heart tag ----
    # a curved band hugging the chin: a thick stroked arc
    col = layer()
    d = ImageDraw.Draw(col)
    arc(d, (296, 590, 728, 794), 25, 155, fill=COLLAR + (255,), width=46)
    arc(d, (296, 590, 728, 794), 25, 155, fill=COLLAR_DARK + (255,), width=46)
    # redraw the main band slightly higher so the dark edge peeks below
    arc(d, (296, 582, 728, 786), 25, 155, fill=COLLAR + (255,), width=40)
    # stitch dots along the collar curve
    for t in range(35, 146, 10):
        a = math.radians(t)
        x = 512 + 212 * math.cos(a)
        y = 684 + 98 * math.sin(a)
        ellipse(d, (x - 3, y - 3, x + 3, y + 3), fill=(255, 220, 220, 220))
    paste(img, col)
    # tag: gold ring + heart, hanging below the collar
    tag = layer()
    d = ImageDraw.Draw(tag)
    ellipse(d, (488, 778, 536, 826), fill=GOLD + (255,))
    ellipse(d, (496, 786, 528, 818), fill=(255, 255, 255, 90))
    heart(d, 512, 810, 13, (214, 69, 69, 255))
    paste(img, tag)

    # ---- front paws peeking up at the bottom ----
    for cx in (392, 632):
        paw = layer()
        d = ImageDraw.Draw(paw)
        ellipse(d, (cx - 90, 856, cx + 90, 968), fill=MUZZLE + (255,))
        ellipse(d, (cx - 90, 856, cx + 90, 912), fill=(253, 238, 210, 255))
        # toe separations: two little arches near the top of each paw
        for dx in (-30, 30):
            arc(d, (cx + dx - 17, 878, cx + dx + 17, 916), 180, 360,
                fill=FUR_DARK + (255,), width=5)
        paste(img, paw)

    # ---- floating hearts around the puppy ----
    fl = layer()
    d = ImageDraw.Draw(fl)
    heart(d, 150, 250, 22, HEART + (235,))
    heart(d, 878, 260, 18, HEART + (220,))
    heart(d, 120, 830, 16, HEART + (200,))
    heart(d, 900, 850, 20, HEART + (215,))
    heart(d, 850, 110, 13, HEART + (190,))
    heart(d, 180, 110, 12, HEART + (185,))
    paste(img, fl)

    # ---- caption (small, honest, part of the charm) ----
    cap = layer()
    d = ImageDraw.Draw(cap)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                                  26 * S)
    except OSError:
        font = ImageFont.load_default()
    text = "drawn entirely with code  \u2661"
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    d.text(((CW - tw) / 2, 992 * S), text, font=font, fill=INK + (200,))
    paste(img, cap)

    return img


def main():
    img = draw_puppy()
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", "PNG", optimize=True)
    size = os.path.getsize("/output/entry.png")
    print(f"wrote /output/entry.png  {W}x{H}  {size} bytes "
          f"({'OK' if size <= 1048576 else 'TOO BIG'})")


if __name__ == "__main__":
    main()
