# Author: UKARAKAS | Date: 03.12.2026 | Draws a clean Aktaş Grup logo (rays + half gear + name) and the
# social share image public/og-image.jpg. The old share image used a blurry photo of the shop sign.
# Run: python scripts/make-og-image.py   (needs Pillow and the Windows fonts Bahnschrift / Segoe UI)
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path("C:/Windows/Fonts")
SS = 4  # supersampling factor for smooth edges

TILE_RGB = (52, 56, 63)   # charcoal, like the sign
WHITE_RGB = (247, 245, 238)
RED = (226, 62, 40)


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy - r * math.sin(a))


def draw_logo(size: int, tile: bool = True) -> Image.Image:
    """Logo, size x size pixels. tile=True: on a rounded charcoal tile; tile=False: transparent
    background, so the logo sits directly on whatever is behind it."""
    # UKARAKAS 03.12.2026 - shapes are drawn into masks (255 = white shape, 0 = gap) and coloured at
    # the end, so the gaps around the name can be either the tile colour or see-through.
    S = size * SS
    shapes = Image.new("L", (S, S), 0)
    letters = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(shapes)
    WHITE, TILE = 255, 0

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
    dl = ImageDraw.Draw(letters)
    for ch, x in zip(text, xs):
        dl.text((x, ty), ch, font=font, fill=255, stroke_width=heavy, stroke_fill=255)

    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if tile:
        ImageDraw.Draw(img).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.09), fill=TILE_RGB)
    img.paste(Image.new("RGBA", (S, S), WHITE_RGB + (255,)), (0, 0), shapes)
    img.paste(Image.new("RGBA", (S, S), RED + (255,)), (0, 0), letters)
    return img.resize((size, size), Image.LANCZOS)


def draw_og(photo: bool = False, halo: bool = False, phone: bool = False, tags: bool = False) -> Image.Image:
    """Share image 1200x630. photo: chiller photo under a blue overlay; halo: soft dark glow behind
    the logo so the red name reads better; phone: phone number next to the web address;
    tags: "Makina & Klima Sistemleri" as the title (the logo already says Aktaş Grup), service tags
    and the location instead of the description sentence."""
    # UKARAKAS 03.12.2026 - photo / halo / phone options added
    import numpy as np
    W, H = 1200, 630
    # diagonal blue gradient like the site header
    yy, xx = np.mgrid[0:H, 0:W]
    t = (xx / W) * 0.6 + (yy / H) * 0.4
    c1, c2 = np.array((13, 71, 161)), np.array((25, 118, 230))
    grad = Image.fromarray((c1 + (c2 - c1) * t[..., None]).astype("uint8"), "RGB")

    if photo:
        # cover-crop the photo, soften it and lay the blue gradient over it
        ph = Image.open(ROOT / "src" / "assets" / "hero-chiller.webp").convert("RGB")
        scale = max(W / ph.width, H / ph.height)
        ph = ph.resize((int(ph.width * scale) + 1, int(ph.height * scale) + 1), Image.LANCZOS)
        left, top = (ph.width - W) // 2, int((ph.height - H) * 0.35)
        ph = ph.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(1.5))
        bg = Image.blend(ph, grad, 0.80)
    else:
        bg = grad
    bg = bg.convert("RGBA")

    lsize, lx = 400, 70
    ly = (H - lsize) // 2
    if halo:
        # radial navy glow centred on the logo, fading out to nothing
        cx, cy, r = lx + lsize / 2, ly + lsize * 0.56, lsize * 0.62
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        alpha = (np.clip(1 - dist, 0, 1) ** 1.6 * 170).astype("uint8")
        glow = np.zeros((H, W, 4), "uint8")
        glow[..., :3] = (6, 24, 66)
        glow[..., 3] = alpha
        bg.alpha_composite(Image.fromarray(glow, "RGBA"))

    # logo without its tile, sitting directly on the background
    bg.alpha_composite(draw_logo(lsize, tile=False), (lx, ly))

    d = ImageDraw.Draw(bg)
    f_title = ImageFont.truetype(str(FONTS / "segoeuib.ttf"), 84)
    f_sub = ImageFont.truetype(str(FONTS / "segoeui.ttf"), 38)
    f_body = ImageFont.truetype(str(FONTS / "segoeui.ttf"), 32)
    f_url = ImageFont.truetype(str(FONTS / "segoeuib.ttf"), 26)
    x = 530
    if tags:
        # UKARAKAS 03.12.2026 - title without repeating the name, service tags, location
        f_big = ImageFont.truetype(str(FONTS / "segoeuib.ttf"), 70)
        d.text((x, 118), "Makina & Klima", font=f_big, fill="white")
        d.text((x, 200), "Sistemleri", font=f_big, fill="white")
        f_tag = ImageFont.truetype(str(FONTS / "seguisb.ttf"), 24)
        tx, ty0, ty1 = x, 302, 346
        tag_layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        dt = ImageDraw.Draw(tag_layer)
        for label in ("Chiller", "VRF", "Klima", "Endüstriyel Mutfak"):
            tw = d.textlength(label, font=f_tag)
            dt.rounded_rectangle([tx, ty0, tx + tw + 32, ty1], radius=22, fill=(255, 255, 255, 46),
                                 outline=(255, 255, 255, 120), width=2)
            dt.text((tx + 16, (ty0 + ty1) / 2), label, font=f_tag, fill="white", anchor="lm")
            tx += tw + 32 + 10
        bg.alpha_composite(tag_layer)
        d = ImageDraw.Draw(bg)
        f_pin = ImageFont.truetype(str(FONTS / "segmdl2.ttf"), 24)
        d.text((x + 2, 392), "", font=f_pin, fill=(220, 232, 255), anchor="lm")
        d.text((x + 34, 392), "Ümraniye / İstanbul", font=f_body, fill=(220, 232, 255), anchor="lm")
    else:
        d.text((x, 168), "Aktaş Grup", font=f_title, fill="white")
        d.text((x, 270), "Makina & Klima Sistemleri", font=f_sub, fill=(220, 232, 255))
        d.text((x, 345), "Chiller, klima ve endüstriyel makine", font=f_body, fill="white")
        d.text((x, 388), "bakım, onarım ve satış", font=f_body, fill="white")
    url = "aktasmakinagrup.com"
    ub = d.textbbox((0, 0), url, font=f_url)
    url_right = x + (ub[2] - ub[0]) + 44
    d.rounded_rectangle([x, 455, url_right, 505], radius=10, fill="white")
    d.text((x + 22, 480), url, font=f_url, fill=(13, 60, 140), anchor="lm")

    if phone:
        # green round phone badge + number, on the same row as the web address
        px0, pcy, pr = url_right + 26, 480, 25
        d.ellipse([px0, pcy - pr, px0 + 2 * pr, pcy + pr], fill=(37, 211, 102))
        f_icon = ImageFont.truetype(str(FONTS / "segmdl2.ttf"), 26)
        d.text((px0 + pr, pcy), "", font=f_icon, fill="white", anchor="mm")
        f_tel = ImageFont.truetype(str(FONTS / "segoeuib.ttf"), 32)
        d.text((px0 + 2 * pr + 14, pcy), "0544 211 82 86", font=f_tel, fill="white", anchor="lm")
    return bg.convert("RGB")


if __name__ == "__main__":
    # UKARAKAS 03.12.2026 - chosen version: photo background + halo behind the logo (option A)
    draw_og(photo=True, halo=True).save(ROOT / "public" / "og-image.jpg", quality=90, optimize=True, progressive=True)
    draw_logo(512).save(ROOT / "public" / "logo.png", optimize=True)
    print("ok")
