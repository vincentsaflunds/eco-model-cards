"""Label the four panes on Vincent's RStudio screenshot for R Basics lesson 1.
Usage (from src/): python3 -I rbasics/annotate_rstudio.py   -> writes rbasics/rstudio-labelled.webp"""
import os
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(here, 'rstudio-screenshot.png')).convert('RGB')
W, H = im.size; k = W / 2408  # pane positions were measured on a 2408 px wide copy
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
big, small = ImageFont.truetype(F, int(44 * k)), ImageFont.truetype(F.replace('-Bold', ''), int(30 * k))
panes = [  # box (x0, y0, x1, y1), colour, number, title, subtitle, label position
    ((10, 140, 915, 1010), (33, 101, 176), '1', 'Script', 'write and save your code', (60, 600)),
    ((10, 1022, 915, 1525), (19, 138, 94), '2', 'Console', 'R runs the code and answers', (120, 1250)),
    ((930, 140, 2392, 660), (178, 107, 0), '3', 'Environment', 'your data and objects', (1420, 380)),
    ((930, 672, 2392, 1525), (122, 63, 176), '4', 'Files · Plots · Help', '', (1180, 1020)),
]
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
S = lambda v: int(v * k)
big = ImageFont.truetype(F, int(92 * k))  # big enough to read on a phone
for (x0, y0, x1, y1), c, n, t, sub, (lx, ly) in panes:
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], outline=c + (255,), width=S(11))
    tw = d.textlength(t, font=big) + S(190)
    d.rounded_rectangle([S(lx), S(ly), S(lx) + tw, S(ly + 150)], radius=S(26), fill=(255, 255, 255, 240), outline=c + (255,), width=S(7))
    d.ellipse([S(lx + 22), S(ly + 20), S(lx + 132), S(ly + 130)], fill=c + (255,))
    d.text((S(lx + 77), S(ly + 76)), n, font=big, fill='white', anchor='mm')
    d.text((S(lx + 155), S(ly + 76)), t, font=big, fill=c + (255,), anchor='lm')
out = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
out = out.resize((1400, round(1400 * H / W)), Image.LANCZOS)
out.save(os.path.join(here, 'rstudio-labelled.webp'), 'WEBP', quality=78, method=6)
print('wrote rstudio-labelled.webp', out.size, os.path.getsize(os.path.join(here, 'rstudio-labelled.webp')), 'bytes')
