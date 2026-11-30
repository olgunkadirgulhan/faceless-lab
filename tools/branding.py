"""Faceless Lab kanal görselleri: banner 2560x1440, profil 800x800, filigran 150x150 → channel/."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lab.thumb import bg, font, grad_text  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / 'channel'
OUT.mkdir(exist_ok=True)

banner = bg(2560, 1440)
d = ImageDraw.Draw(banner)
grad_text(banner, (1280, 640), 'FACELESS LAB', 190)
f = font(70, 700)
t = 'Build & grow a faceless YouTube channel'
d.text((1280 - d.textlength(t, font=f) / 2, 800), t, font=f, fill=(169, 166, 200))
banner.save(OUT / 'banner_2560x1440.png')

prof = bg(800, 800)
grad_text(prof, (400, 330), 'FACELESS', 120)
grad_text(prof, (400, 480), 'LAB', 180)
prof.save(OUT / 'profile_800.png')

wm = bg(150, 150)
grad_text(wm, (75, 75), 'FL', 80)
wm.save(OUT / 'watermark_150.png')
print('channel/ hazır')
