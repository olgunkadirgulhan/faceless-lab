"""Küçük resim 1280x720 (marka renkleri, büyük 2-4 kelime + isteğe bağlı ekran görüntüsü)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BG = (11, 10, 26)
ORANGE, PINK = (255, 106, 43), (255, 61, 129)
FONT_DIRS = ['/usr/share/fonts/truetype/dejavu', '/System/Library/Fonts/Supplemental', '/Library/Fonts']


def font(size, weight=900):
    names = (['Inter-Black.ttf', 'DejaVuSans-Bold.ttf', 'Arial Black.ttf', 'Arial Bold.ttf']
             if weight >= 800 else ['Inter-Bold.ttf', 'DejaVuSans-Bold.ttf', 'Arial Bold.ttf'])
    for d in [str(ROOT / 'fonts')] + FONT_DIRS:
        for n in names:
            p = Path(d) / n
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)


def bg(w, h):
    im = Image.new('RGB', (w, h), BG)
    glow = Image.new('RGB', (w, h), BG)
    g = ImageDraw.Draw(glow)
    g.ellipse((int(w * .55), -int(h * .5), int(w * 1.3), int(h * .6)), fill=(120, 25, 70))
    g.ellipse((-int(w * .3), int(h * .55), int(w * .45), int(h * 1.5)), fill=(110, 45, 20))
    return Image.blend(im, glow.filter(ImageFilter.GaussianBlur(max(w, h) // 8)), 0.9)


def grad_text(im, center, text, size):
    f = font(size)
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    x, y = int(center[0] - w / 2), int(center[1] - size * 0.6)
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).text((x, y), text, font=f, fill=255)
    grad = Image.new('RGB', im.size)
    gd = ImageDraw.Draw(grad)
    for i in range(im.size[0]):
        t = min(1, max(0, (i - x) / max(1, w)))
        gd.line([(i, 0), (i, im.size[1])], fill=tuple(int(ORANGE[k] + (PINK[k] - ORANGE[k]) * t) for k in range(3)))
    im.paste(grad, (0, 0), mask)


def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def make(out, text, kicker='', shot=None):
    im = bg(1280, 720)
    d = ImageDraw.Draw(im)
    if shot and Path(shot).exists():
        s = Image.open(shot).convert('RGB').resize((640, 360))
        s = s.rotate(-6, expand=True, fillcolor=BG)
        im.paste(s, (650, 210))
    size = 118
    while size > 60:
        f = font(size)
        lines = wrap(d, text.upper(), f, 640 if shot else 1150)
        if len(lines) <= 3:
            break
        size -= 8
    y = 360 - len(lines) * size * 0.55
    if kicker:
        kf = font(40, 700)
        d.rounded_rectangle((60, y - 80, 60 + d.textlength(kicker.upper(), font=kf) + 40, y - 20), 16, fill=PINK)
        d.text((80, y - 74), kicker.upper(), font=kf, fill=(255, 255, 255))
    for i, ln in enumerate(lines):
        col = (255, 255, 255) if i < len(lines) - 1 else (253, 186, 116)
        d.text((64, y + i * size * 1.05), ln, font=f, fill=col, stroke_width=6, stroke_fill=BG)
    im.save(out)
    return out
