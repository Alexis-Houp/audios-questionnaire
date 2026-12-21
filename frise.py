"""Frise de petits sapins avec un titre au milieu.
Usage : python3 frise.py "Texte" sortie.png
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = '/home/claude/audios-questionnaire/banniere_sapins.jpg'
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
BLEU = (0x71, 0x89, 0xAF)
PRUNE = (0xB5, 0x15, 0x7A)


def frise(texte, sortie):
    a = np.asarray(Image.open(SRC).convert('RGB')).astype(int)[40:440]
    lum = a.mean(axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    m = Image.fromarray(((lum > 228) & (sat < 25)).astype(np.uint8) * 255)
    m = m.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MedianFilter(5))
    H = 128
    tile = m.resize((int(m.size[0] * H / m.size[1]), H), Image.LANCZOS)
    W = 1320
    strip = Image.new('L', (W, H), 0)
    x = 0
    while x < W:
        strip.paste(tile, (x, 0))
        x += tile.size[0]
    arr = np.asarray(strip).astype(int).copy()
    col = (arr[:H - 14] > 128).sum(axis=0)
    font = ImageFont.truetype(FONT, 48)
    bb = font.getbbox(texte)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    gx0 = (W - tw) // 2 - 40
    gx1 = (W + tw) // 2 + 40
    L = max(i for i in range(0, max(gx0, 1)) if col[i] <= 2) if gx0 > 0 else 0
    R = min(i for i in range(min(gx1, W - 1), W) if col[i] <= 2) if gx1 < W else W
    arr[:, L:R] = 0
    out = Image.new('RGBA', (W, H), BLEU + (0,))
    out.putalpha(Image.fromarray(arr.astype(np.uint8)))
    d = ImageDraw.Draw(out)
    cx = (L + R) // 2
    d.text((cx - tw // 2 - bb[0], H - th - bb[1] - 26), texte, font=font, fill=PRUNE + (255,))
    out.save(sortie)
    bg = Image.new('RGBA', out.size, (0xED, 0xF2, 0xF9, 255))
    bg.alpha_composite(out)
    bg.convert('RGB').save('/tmp/apercu/apercu_' + sortie.split('/')[-1])
    return L, R


if __name__ == '__main__':
    print(frise(sys.argv[1], sys.argv[2]))
