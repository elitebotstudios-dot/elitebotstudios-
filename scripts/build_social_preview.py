#!/usr/bin/env python3
"""Regenerate assets/social-preview.png (1200x630) for the agency identity.

The master brand mark is composited rather than redrawn, so the social card can
never drift away from the real logo. Run after changing the logo or the tagline:

    python3 scripts/build_social_preview.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
W, H = 1200, 630
VIOLET = (124, 92, 255)
BLUE = (59, 158, 255)
WHITE = (245, 247, 250)
MUTED = (164, 175, 191)
BG = (7, 8, 11)


def font(name, size):
    root = '/usr/share/fonts/truetype/dejavu'
    return ImageFont.truetype(f'{root}/{name}', size)


def main():
    card = Image.new('RGB', (W, H), BG)

    # Two soft accent glows, matching the site's hero treatment.
    glow = Image.new('RGB', (W, H), BG)
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-260, -340, 620, 420), fill=(34, 24, 74))
    gd.ellipse((720, -420, 1500, 300), fill=(16, 40, 76))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    card = Image.blend(card, glow, 0.85)

    d = ImageDraw.Draw(card)

    # Hairline frame
    d.rectangle((0, 0, W - 1, H - 1), outline=(30, 36, 48), width=1)

    # Brand mark, right-hand side, clear of the text column
    mark = Image.open(ASSETS / 'logo-mark.webp').convert('RGBA')
    mark.thumbnail((330, 330), Image.LANCZOS)
    card.paste(mark, (W - 400, 150), mark)

    # Brand lock-up, top left
    d.text((72, 66), 'ELITE BOT STUDIOS', font=font('DejaVuSans-Bold.ttf', 27), fill=WHITE)
    d.text((72, 104), 'AI AUTOMATION AGENCY', font=font('DejaVuSans.ttf', 21), fill=VIOLET)

    # Headline, three lines, tight leading
    lines = ['Automate smarter.', 'Operate faster.', 'Scale without limits.']
    y = 208
    for i, line in enumerate(lines):
        d.text((72, y), line, font=font('DejaVuSans-Bold.ttf', 54),
               fill=BLUE if i == 2 else WHITE)
        y += 68

    d.text((72, 456), 'AI agents  •  workflow automation  •  lead management',
           font=font('DejaVuSans.ttf', 23), fill=MUTED)
    d.text((72, 490), 'CRM integrations  •  support automation',
           font=font('DejaVuSans.ttf', 23), fill=MUTED)
    d.text((72, 536), 'elitebotstudios.me', font=font('DejaVuSans-Bold.ttf', 26), fill=WHITE)

    # Accent rule
    d.rectangle((72, 582, 372, 584), fill=VIOLET)

    card.save(ASSETS / 'social-preview.png', 'PNG', optimize=True)
    print('wrote assets/social-preview.png (%dx%d)' % (W, H))


if __name__ == '__main__':
    main()
