"""Night Shift Operator: Retro-Futuristic Mission Patch entry.

A sleeve-readable emblem: one bold robot operator head in a cream
and orange mission-patch ring, crescent moon and orbit ring for
the night shift, retro sunset stripes behind the shoulders, and
two lines of large, correctly spelled lettering. High contrast
throughout (deep navy ground, cream/orange/teal/yellow shapes),
drawn at twice size and downscaled for clean edges.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

SS = 2
W = 1024 * SS

NAVY = (11, 16, 38)
NAVY2 = (18, 27, 64)
CREAM = (255, 243, 214)
ORANGE = (255, 122, 41)
RED = (230, 59, 46)
TEAL = (25, 194, 184)
YELLOW = (255, 210, 63)
DARK = (16, 20, 44)


def s(v):
    return int(v * SS)


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ):
        try:
            return ImageFont.truetype(path, s(size))
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=s(size))
    except TypeError:
        return ImageFont.load_default()


def centered(draw, cx, y, text, fnt, fill, spacing=0):
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + spacing * SS * (len(text) - 1)
    x = cx * SS - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y * SS), ch, font=fnt, fill=fill)
        x += w + spacing * SS
    return total / SS


def star(draw, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((s(cx + rad * math.cos(ang)), s(cy + rad * math.sin(ang))))
    draw.polygon(pts, fill=fill)


def render():
    img = Image.new("RGB", (W, W), NAVY)
    d = ImageDraw.Draw(img)

    # Patch rings.
    d.ellipse([s(42), s(42), s(982), s(982)], fill=CREAM)
    d.ellipse([s(66), s(66), s(958), s(958)], fill=ORANGE)
    d.ellipse([s(92), s(92), s(932), s(932)], fill=NAVY2)
    # Stitching dashes on the orange ring.
    for i in range(72):
        a = 2 * math.pi * i / 72
        x1, y1 = 512 + 438 * math.cos(a), 512 + 438 * math.sin(a)
        x2, y2 = 512 + 452 * math.cos(a), 512 + 452 * math.sin(a)
        d.line([s(x1), s(y1), s(x2), s(y2)], fill=NAVY, width=s(5))

    # Retro sunset stripes, clipped to the inner circle.
    stripes = Image.new("RGB", (W, W), NAVY2)
    sd = ImageDraw.Draw(stripes)
    bands = [(ORANGE, 560, 596), (RED, 612, 644), (ORANGE, 660, 688),
             (YELLOW, 704, 728), (TEAL, 744, 764)]
    for color, y0, y1 in bands:
        sd.rectangle([0, s(y0), W, s(y1)], fill=color)
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse([s(92), s(92), s(932), s(932)], fill=255)
    img.paste(stripes, (0, 0), mask)
    d = ImageDraw.Draw(img)
    # Restore the navy sky above the stripes.
    sky = Image.new("RGB", (W, W), NAVY2)
    sky_mask = Image.new("L", (W, W), 0)
    sm = ImageDraw.Draw(sky_mask)
    sm.ellipse([s(92), s(92), s(932), s(932)], fill=255)
    sm.rectangle([0, s(560), W, W], fill=0)
    img.paste(sky, (0, 0), sky_mask)
    d = ImageDraw.Draw(img)

    # Stars in the sky.
    for cx, cy, r in [(210, 300, 16), (300, 210, 11), (760, 330, 13),
                      (180, 440, 10), (845, 470, 11), (665, 205, 9)]:
        star(d, cx, cy, r, CREAM)
    for cx, cy in [(255, 385), (720, 255), (820, 390), (150, 540)]:
        d.ellipse([s(cx - 6), s(cy - 6), s(cx + 6), s(cy + 6)], fill=YELLOW)

    # Crescent moon, top right: an alpha-cut disc, so the cut never
    # paints over the patch ring behind it.
    moon = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse([s(756), s(238), s(872), s(354)], fill=YELLOW + (255,))
    md.ellipse([s(792), s(222), s(900), s(330)], fill=(0, 0, 0, 0))
    img.paste(moon, (0, 0), moon)
    d = ImageDraw.Draw(img)

    # Title lettering.
    centered(d, 512, 138, "NIGHT SHIFT", font(64), CREAM, spacing=6)
    d.line([s(330), s(228), s(694), s(228)], fill=TEAL, width=s(7))

    # Orbit ring behind the head.
    d.ellipse([s(212), s(392), s(812), s(612)], outline=TEAL, width=s(9))

    # Shoulders / torso.
    d.polygon([(s(330), s(812)), (s(694), s(812)), (s(640), s(660)),
               (s(384), s(660))], fill=TEAL)
    d.polygon([(s(330), s(812)), (s(694), s(812)), (s(672), s(742)),
               (s(352), s(742))], fill=ORANGE)
    # Chest gauge with a heartbeat trace.
    d.ellipse([s(452), s(688), s(572), s(808)], fill=NAVY, outline=CREAM,
              width=s(8))
    trace = [(468, 748), (492, 748), (504, 720), (520, 772), (532, 748),
             (556, 748)]
    d.line([(s(x), s(y)) for x, y in trace], fill=YELLOW, width=s(8),
           joint="curve")

    # Neck.
    d.rectangle([s(472), s(612), s(552), s(676)], fill=CREAM)
    for y in (628, 646):
        d.line([s(472), s(y), s(552), s(y)], fill=NAVY, width=s(6))

    # Head: cream dome, dark visor, glowing eyes.
    d.rounded_rectangle([s(332), s(300), s(692), s(640)], radius=s(120),
                        fill=CREAM)
    d.rounded_rectangle([s(332), s(300), s(692), s(640)], radius=s(120),
                        outline=NAVY, width=s(10))
    # Ear caps.
    d.rounded_rectangle([s(292), s(452), s(352), s(556)], radius=s(28),
                        fill=ORANGE, outline=NAVY, width=s(8))
    d.rounded_rectangle([s(672), s(452), s(732), s(556)], radius=s(28),
                        fill=ORANGE, outline=NAVY, width=s(8))
    # Visor.
    d.rounded_rectangle([s(376), s(392), s(648), s(548)], radius=s(76),
                        fill=DARK)
    # Eyes: alert round lamps with highlights.
    for cx in (452, 572):
        d.ellipse([s(cx - 34), s(436), s(cx + 34), s(504)], fill=YELLOW)
        d.ellipse([s(cx - 12), s(446), s(cx + 8), s(466)], fill=CREAM)
    # Small grille mouth.
    for i in range(5):
        x = 472 + i * 20
        d.line([s(x), s(578), s(x), s(602)], fill=NAVY, width=s(9))

    # Antenna with a red beacon.
    d.line([s(512), s(300), s(512), s(238)], fill=CREAM, width=s(12))
    d.ellipse([s(484), s(196), s(540), s(252)], fill=RED, outline=CREAM,
              width=s(6))

    # Headset boom from the right ear cap to the mouth.
    d.arc([s(560), s(430), s(760), s(640)], start=300, end=95,
          fill=NAVY, width=s(13))
    d.ellipse([s(596), s(596), s(644), s(644)], fill=RED, outline=NAVY,
              width=s(6))

    # Orbit satellite dot in front.
    d.ellipse([s(768), s(472), s(812), s(516)], fill=YELLOW, outline=NAVY,
              width=s(6))

    # Bottom lettering on the stripes' navy band.
    d.rounded_rectangle([s(262), s(812), s(762), s(924)], radius=s(26),
                        fill=NAVY)
    centered(d, 512, 822, "OPERATOR", font(58), CREAM, spacing=10)
    centered(d, 512, 888, "AUTONOMOUS - 03:00", font(27), TEAL, spacing=3)

    return img.resize((1024, 1024), Image.LANCZOS)


def main() -> None:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    render().save(os.path.join(output_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
