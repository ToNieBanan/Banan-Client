#!/usr/bin/env python3
"""Ikona Banan Client: zloty banan z korona na czarnym tle."""
import os
from PIL import Image, ImageDraw
from bananclient import draw_banana

S = 1024
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle([30, 30, S - 30, S - 30], radius=210, fill=(16, 16, 22, 255),
                    outline=(255, 210, 31, 255), width=26)
# poswiata
d.ellipse([S * 0.18, S * 0.14, S * 0.82, S * 0.78], fill=(255, 170, 0, 46))
draw_banana(d, S * 0.50, S * 0.56, S * 0.34, angle=-18)
# korona
cx, cy = S * 0.36, S * 0.24
d.polygon([(cx - 120, cy + 60), (cx - 120, cy - 60), (cx - 45, cy + 5),
           (cx, cy - 90), (cx + 50, cy + 5), (cx + 122, cy - 60),
           (cx + 122, cy + 60)], fill=(255, 210, 31), outline=(146, 96, 0), width=8)
for dx, dy in [(-120, -78), (0, -108), (122, -78)]:
    d.ellipse([cx + dx - 24, cy + dy - 24, cx + dx + 24, cy + dy + 24],
              fill=(255, 235, 130), outline=(146, 96, 0), width=6)
here = os.path.dirname(os.path.abspath(__file__))
img.save(os.path.join(here, "bananclient.png"))
img.save(os.path.join(here, "bananclient.ico"),
         sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("ikona OK")
