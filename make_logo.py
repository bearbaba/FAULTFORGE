#!/usr/bin/env python3
"""Generate original FAULTFORGE logo PNG (1024x1024) with Pillow only.

Original geometric mark: forge anvil split by a fault crack, shield ring.
No external assets. Run: python3 make_logo.py
Output: logo.png in this directory.
"""
from PIL import Image, ImageDraw, ImageFont
import os

S = 1024
img = Image.new("RGB", (S, S), (11, 18, 32))
d = ImageDraw.Draw(img, "RGBA")

# subtle radial forge glow (concentric ellipses)
for r in range(460, 0, -20):
    alpha = int(28 * (1 - r / 460))
    d.ellipse([512 - r, 430 - r, 512 + r, 430 + r], fill=(249, 115, 22, alpha))

# shield ring
d.ellipse([172, 92, 852, 772], outline=(56, 189, 248), width=14)
d.ellipse([196, 116, 828, 748], outline=(30, 58, 95), width=4)

# anvil body (geometric)
# top plate
d.polygon([(300, 360), (724, 360), (724, 420), (300, 420)], fill=(226, 232, 240))
# horn (left triangle)
d.polygon([(300, 360), (196, 398), (300, 420)], fill=(203, 213, 225))
# waist
d.polygon([(420, 420), (604, 420), (560, 540), (464, 540)], fill=(148, 163, 184))
# base
d.polygon([(360, 540), (664, 540), (700, 610), (324, 610)], fill=(100, 116, 139))
d.rectangle([300, 610, 724, 640], fill=(71, 85, 105))

# fault crack bolt across anvil (orange)
bolt = [(540, 250), (470, 430), (525, 430), (430, 640), (610, 400), (545, 400), (620, 250)]
d.polygon(bolt, fill=(249, 115, 22), outline=(255, 237, 213))
# crack lines
d.line([(430, 640), (380, 690), (420, 720)], fill=(249, 115, 22), width=8)
d.line([(610, 400), (680, 440), (660, 490)], fill=(249, 115, 22), width=8)

# sparks
for (x, y, r) in [(280, 300, 10), (740, 290, 8), (250, 520, 7), (770, 540, 9), (512, 200, 7)]:
    d.ellipse([x - r, y - r, x + r, y + r], fill=(251, 191, 36))

# check badge (guard holds)
d.ellipse([640, 560, 790, 710], fill=(22, 163, 74), outline=(220, 252, 231), width=6)
d.line([(678, 635), (708, 665), (752, 605)], fill=(255, 255, 255), width=16)

# text
def font(size, bold=True):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

title = "FAULTFORGE"
f1 = font(92)
bbox = d.textbbox((0, 0), title, font=f1)
w = bbox[2] - bbox[0]
d.text(((S - w) / 2, 800), title, font=f1, fill=(248, 250, 252))
sub = "ADVERSARIAL REGRESSION LAB"
f2 = font(34, bold=False)
bbox2 = d.textbbox((0, 0), sub, font=f2)
w2 = bbox2[2] - bbox2[0]
d.text(((S - w2) / 2, 910), sub, font=f2, fill=(125, 211, 252))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
img.save(out)
print(f"wrote {out} {img.size}")
