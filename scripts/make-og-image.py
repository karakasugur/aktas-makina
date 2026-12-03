# Author: UKARAKAS | Date: 03.12.2026 | Draws a clean Aktaş Grup logo (rays + half gear + name) and the
# social share image public/og-image.jpg. The old share image used a blurry photo of the shop sign.
# Run: python scripts/make-og-image.py   (needs Pillow and the Windows fonts Bahnschrift / Segoe UI)
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path("C:/Windows/Fonts")
SS = 4  # supersampling factor for smooth edges

TILE = (52, 56, 63)       # charcoal, like the sign
WHITE = (247, 245, 238)
RED = (226, 62, 40)


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy - r * math.sin(a))


def draw_logo(size: int) -> Image.Image:
    """Logo on a rounded charcoal tile, size x size pixels."""
    S = size * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.09), fill=TILE)

    cx, cy = S / 2, S * 0.56

    # Sun rays: tapered wedges over the upper half, sharp end towards the centre
    rays = 9
    a_from, a_to = 158, 22
    for i in range(rays):
        mid = a_from + (a_to - a_from) * i / (rays - 1)
        r_in, r_out = S * 0.17, S * (0.43 if i % 2 == 0 else 0.385)
        half_out, half_in = 6.6, 2.0
        d.polygon([
            polar(cx, cy, r_in, mid - half_in), polar(cx, cy, r_out, mid - half_out),
            polar(cx, cy, r_out, mid + half_out), polar(cx, cy, r_in, mid + half_in),
        ], fill=WHITE)

    # Half gear below: ring segment with square teeth
    r_ring_in, r_ring_out, r_tooth = S * 0.205, S * 0.305, S * 0.375
    gy = cy + S * 0.035
    ring = [polar(cx, gy, r_ring_out, a) for a in range(-180, 1, 2)]
    ring += [polar(cx, gy, r_ring_in, a) for a in range(0, -181, -2)]
    d.polygon(ring, fill=WHITE)
    teeth = 7
    for i in range(teeth):
        mid = -180 + 180 * (i + 0.5) / teeth
        w = 8.5
        d.polygon([
            polar(cx, gy, r_ring_out - S * 0.01, mid - w), polar(cx, gy, r_tooth, mid - w * 0.82),
            polar(cx, gy, r_tooth, mid + w * 0.82), polar(cx, gy, r_ring_out - S * 0.01, mid + w),
        ], fill=WHITE)
    # flat ends of the gear at the left and right
    d.rectangle([cx - r_tooth, gy - S * 0.004, cx - r_ring_in, gy + S * 0.05], fill=TILE)
    d.rectangle([cx + r_ring_in, gy - S * 0.004, cx + r_tooth, gy + S * 0.05], fill=TILE)

    # Name across the middle, red with a charcoal outline so it stands off the white shapes
    # UKARAKAS 03.12.2026 - bold weight set through the axes (weight 700, full width); the name-based
    # call failed silently and left the text regular. Size shrinks until the name fits the tile.
    text = "AKTAŞ GRUP"
    # UKARAKAS 03.12.2026 - letters are placed one by one with extra spacing, so the heavy red stroke
    # of one letter no longer runs into the next. All charcoal outlines go first, then all red letters.
    heavy = 0                             # UKARAKAS 03.12.2026 - Segoe UI Black is heavy itself; a faux stroke filled the letter holes
    outline = int(S * 0.018) + heavy      # charcoal edge around each letter
    tracking = int(S * 0.008)             # gap added between letters

    def layout(font):
        widths = [font.getlength(ch) for ch in text]
        return widths, sum(widths) + tracking * (len(text) - 1) + 2 * outline

    size_px = int(S * 0.14)
    while True:
        font = ImageFont.truetype(str(FONTS / "seguibl.ttf"), size_px)
        widths, total = layout(font)
        if total <= S * 0.86:
            break
        size_px -= 4
    box = d.textbbox((0, 0), text, font=font)
    ty = cy - (box[3] - box[1]) / 2 - box[1] + S * 0.005
    xs, x = [], cx - total / 2 + outline
    for w in widths:
        xs.append(x)
        x += w + tracking
    for ch, x in zip(text, xs):
        d.text((x, ty), ch, font=font, fill=TILE, stroke_width=outline, stroke_fill=TILE)
    for ch, x in zip(text, xs):
        d.text((x, ty), ch, font=font, fill=RED, stroke_width=heavy, stroke_fill=RED)

    return img.resize((size, size), Image.LANCZOS)


def draw_og() -> Image.Image:
    W, H = 1200, 630
    # diagonal blue gradient like the site header
    bg = Image.new("RGB", (W, H))
    c1, c2 = (13, 71, 161), (25, 118, 230)
    px = bg.load()
    for y in range(H):
        for x in range(W):
            t = (x / W) * 0.6 + (y / H) * 0.4
            px[x, y] = tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))

    logo = draw_logo(380)
    lx, ly = 80, (H - 380) // 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([lx + 6, ly + 14, lx + 386, ly + 394], radius=34, fill=(0, 0, 0, 110))
    bg = Image.alpha_composite(bg.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(18)))
    bg.alpha_composite(logo, (lx, ly))

    d = ImageDraw.Draw(bg)
    f_title = ImageFont.truetype(str(FONTS / "segoeuib.ttf"), 84)
    f_sub = ImageFont.truetype(str(FONTS / "segoeui.ttf"), 38)
    f_body = ImageFont.truetype(str(FONTS / "segoeui.ttf"), 32)
    f_url = ImageFont.truetype(str(FONTS / "segoeuib.ttf"), 26)
    x = 530
    d.text((x, 168), "Aktaş Grup", font=f_title, fill="white")
    d.text((x, 270), "Makina & Klima Sistemleri", font=f_sub, fill=(220, 232, 255))
    d.text((x, 345), "Chiller, klima ve endüstriyel makine", font=f_body, fill="white")
    d.text((x, 388), "bakım, onarım ve satış", font=f_body, fill="white")
    url = "aktasmakinagrup.com"
    ub = d.textbbox((0, 0), url, font=f_url)
    d.rounded_rectangle([x, 455, x + (ub[2] - ub[0]) + 44, 505], radius=10, fill="white")
    d.text((x + 22, 480), url, font=f_url, fill=(13, 60, 140), anchor="lm")
    return bg.convert("RGB")


if __name__ == "__main__":
    draw_og().save(ROOT / "public" / "og-image.jpg", quality=90, optimize=True, progressive=True)
    draw_logo(512).save(ROOT / "public" / "logo.png", optimize=True)
    print("ok")
