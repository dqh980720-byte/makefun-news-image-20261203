#!/usr/bin/env python3
"""Build the front page for Thursday 3 December 2026.

Draws a broadsheet-style front page with Pillow: masthead, dateline,
one lead story with a flat illustration, five further stories with
small flat pictograms, and an "also today" briefs box. Every fact on
the page was verified against reporting first published on
3 December 2026 (Reuters, AP, AFP, Yonhap, KCNA).

Deterministic: fixed layout, fixed text, no randomness, no network,
no clock reads. Run twice and the bytes agree.

Usage: python3 build_frontpage03.py [output-path]
Default output: frontpage.png next to this script.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36

PAPER = (247, 243, 234)      # warm newsprint
INK = (24, 24, 22)           # near-black
RED = (172, 32, 28)          # masthead red / kickers
RULE = (24, 24, 22)
SOFT = (90, 86, 76)          # secondary text
TINT = (236, 230, 216)       # briefs box
BLUE = (38, 84, 124)
TEAL = (24, 110, 104)
NAVY = (30, 58, 95)
AMBER = (176, 118, 20)
GREEN = (46, 110, 58)

FONT_DIR = Path("/usr/share/fonts/truetype")
SERIF = FONT_DIR / "dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = FONT_DIR / "dejavu/DejaVuSerif.ttf"
SANS = FONT_DIR / "dejavu/DejaVuSans.ttf"
SANS_B = FONT_DIR / "dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(str(path), size)


F_MAST = font(SERIF, 86)
F_DATE = font(SANS_B, 25)
F_TAG = font(SANS, 17)
F_KICK = font(SANS_B, 17)
F_LEAD_H = font(SERIF, 41)
F_LEAD_D = font(SERIF, 23)
F_BODY = font(SANS, 20)
F_H = font(SERIF, 25)
F_BRIEF_H = font(SERIF, 24)
F_BRIEF = font(SANS, 18)
F_FOOT = font(SANS, 15)


def wrap(text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    """Draw wrapped paragraph; returns y just below the last line."""
    leading = leading if leading is not None else int(fnt.size * 1.32)
    for line in wrap(text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hline(draw, x0, x1, y, width=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker(draw, x, y, text, color=RED):
    draw.text((x, y), text, font=F_KICK, fill=color)
    return y + 24


# ---------------------------------------------------------------- icons
def icon_capitol(d, x, y, w, h):
    """US Capitol dome, white on navy."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    cx = x + w // 2
    d.polygon([(cx - 52, y + h - 18), (cx - 52, y + 26), (cx, y + 8),
               (cx + 52, y + 26), (cx + 52, y + h - 18)], fill=(240, 238, 230))
    d.ellipse([cx - 34, y + 12, cx + 34, y + 44], fill=(240, 238, 230))
    d.rectangle([cx - 3, y + 2, cx + 3, y + 14], fill=(240, 238, 230))
    for i in range(-2, 3):
        d.rectangle([cx + i * 18 - 4, y + h - 30, cx + i * 18 + 4, y + h - 12],
                    fill=(240, 238, 230))
    d.rectangle([x, y + h - 12, x + w, y + h - 8], fill=(240, 238, 230))


def icon_scales(d, x, y, w, h):
    """Scales of justice, white on teal."""
    d.rectangle([x, y, x + w, y + h], fill=TEAL)
    cx, top = x + w // 2, y + 12
    d.rectangle([cx - 3, top, cx + 3, y + h - 16], fill=(240, 238, 230))
    d.line([(cx - 58, top + 8), (cx + 58, top + 8)], fill=(240, 238, 230), width=5)
    for s in (-58, 58):
        d.line([(cx + s, top + 8), (cx + s, y + 34)], fill=(240, 238, 230), width=3)
        d.polygon([(cx + s - 26, y + 34), (cx + s + 26, y + 34),
                   (cx + s, y + 56)], fill=(240, 238, 230))
    d.rectangle([cx - 34, y + h - 16, cx + 34, y + h - 10], fill=(240, 238, 230))


def icon_barrel(d, x, y, w, h):
    """Oil barrel and price tag, amber on dark slate."""
    d.rectangle([x, y, x + w, y + h], fill=(52, 52, 48))
    bx, by = x + 26, y + 10
    d.rounded_rectangle([bx, by, bx + 66, by + 52], radius=8, fill=(214, 138, 32))
    d.rectangle([bx, by + 16, bx + 66, by + 21], fill=(176, 110, 22))
    d.rectangle([bx, by + 36, bx + 66, by + 41], fill=(176, 110, 22))
    d.text((x + 112, y + 12), "$95.53", font=font(SANS_B, 30), fill=(245, 222, 160))
    d.text((x + 112, y + 46), "BRENT / BARREL", font=font(SANS_B, 14),
           fill=(200, 196, 184))


def icon_flag(d, x, y, w, h):
    """Three-stripe flag with stars, on sand."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 196, 158))
    fx, fy, fw, fh = x + 34, y + 12, w - 68, h - 24
    d.rectangle([fx, fy, fx + fw, fy + fh // 3], fill=(0, 122, 61))
    d.rectangle([fx, fy + fh // 3, fx + fw, fy + 2 * fh // 3], fill=(245, 245, 240))
    d.rectangle([fx, fy + 2 * fh // 3, fx + fw, fy + fh], fill=(20, 20, 20))
    for i in range(3):
        sx = fx + fw // 4 + i * fw // 4
        sy = fy + fh // 2
        d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(206, 17, 38))


def icon_parliament(d, x, y, w, h):
    """Circular colonnade (parliament), white on green."""
    d.rectangle([x, y, x + w, y + h], fill=GREEN)
    cx = x + w // 2
    d.ellipse([cx - 84, y + 10, cx + 84, y + 30], fill=(240, 238, 230))
    d.rectangle([cx - 84, y + 20, cx + 84, y + 26], fill=(240, 238, 230))
    for i in range(-4, 5):
        d.rectangle([cx + i * 18 - 4, y + 26, cx + i * 18 + 4, y + h - 14],
                    fill=(240, 238, 230))
    d.rectangle([cx - 92, y + h - 14, cx + 92, y + h - 8], fill=(240, 238, 230))


def lead_art(d, x, y, w, h):
    """Flat scene: Beijing gate, red flags, green train, pale sky."""
    d.rectangle([x, y, x + w, y + h], fill=(188, 210, 226))
    d.ellipse([x + w - 66, y + 14, x + w - 18, y + 62], fill=(250, 226, 140))
    # distant towers
    for tx, th in ((16, 74), (52, 104), (300, 88), (330, 120)):
        d.rectangle([x + tx, y + h - 118 - th, x + tx + 26, y + h - 118],
                    fill=(140, 158, 178))
    # ground
    d.rectangle([x, y + h - 118, x + w, y + h], fill=(226, 214, 192))
    # gate: red wall, yellow roof, arched door
    gx, gw = x + 96, 176
    gy = y + h - 118 - 118
    d.polygon([(gx - 12, gy + 26), (gx + gw + 12, gy + 26),
               (gx + gw - 8, gy), (gx + 8, gy)], fill=(212, 160, 32))
    d.rectangle([gx - 6, gy + 26, gx + gw + 6, gy + 34], fill=(176, 122, 20))
    d.rectangle([gx, gy + 34, gx + gw, gy + 118], fill=(178, 44, 36))
    d.rectangle([gx + 18, gy + 34, gx + gw - 18, gy + 44], fill=(212, 160, 32))
    d.pieslice([gx + gw // 2 - 22, gy + 66, gx + gw // 2 + 22, gy + 118],
               180, 360, fill=(90, 26, 22))
    for i in range(5):
        d.rectangle([gx + 16 + i * 32, gy + 56, gx + 28 + i * 32, gy + 66],
                    fill=(245, 222, 160))
    # flags on poles flanking the gate
    for fx, cols in ((x + 52, [(206, 17, 38)]), (x + w - 84, [(206, 17, 38)])):
        d.rectangle([fx, y + 26, fx + 3, gy + 118], fill=(60, 60, 60))
        d.rectangle([fx + 3, y + 26, fx + 33, y + 46], fill=(206, 17, 38))
        d.ellipse([fx + 8, y + 31, fx + 14, y + 37], fill=(250, 226, 90))
    # green train across the bottom
    ty = y + h - 52
    d.rounded_rectangle([x + 8, ty, x + w - 8, ty + 44], radius=10,
                        fill=(28, 92, 66))
    for i in range(7):
        wx = x + 26 + i * 48
        d.rounded_rectangle([wx, ty + 10, wx + 32, ty + 28], radius=4,
                            fill=(250, 240, 200))
    for i in range(6):
        cx = x + 44 + i * 56
        d.ellipse([cx - 10, ty + 40, cx + 10, ty + 56], fill=(40, 40, 40))
        d.ellipse([cx - 4, ty + 46, cx + 4, ty + 54], fill=(150, 150, 150))


# ---------------------------------------------------------------- page
def story(d, x, y, w, kicker_text, headline, body, icon):
    """One small story column; returns y below the block."""
    icon(d, x, y, w, 64)
    y += 74
    y = kicker(d, x, y, kicker_text)
    y = para(d, x, y + 2, headline, F_H, w, leading=31)
    y = para(d, x, y + 4, body, F_BODY, w, fill=(48, 46, 40), leading=26)
    return y


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN

    # top rule + masthead
    hline(d, x0, x1, 14, width=3)
    d.text((x0, 26), "No. 337", font=F_TAG, fill=SOFT)
    d.text((x1 - 118, 26), "SIX STORIES", font=F_TAG, fill=SOFT)
    title = "THE WORLD"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 18), title, font=F_MAST, fill=INK)
    hline(d, x0, x1, 116, width=2)
    date = "THURSDAY  3  DECEMBER  2026"
    dw = d.textlength(date, font=F_DATE)
    d.text(((W - dw) / 2, 126), date, font=F_DATE, fill=RED)
    d.text((x0, 158), "THE DAY'S NEWS IN ONE IMAGE",
           font=font(SANS_B, 15), fill=SOFT)
    d.text((x1 - 236, 158), "WORLD  •  POLITICS  •  ENERGY",
           font=font(SANS_B, 15), fill=SOFT)
    hline(d, x0, x1, 182, width=3)

    # ---- lead story
    ly = 198
    tx, tw_ = x0, 566
    y = kicker(d, tx, ly, "CHINA  •  NORTH KOREA")
    y = para(d, tx, y + 4, "Kim heads home after first state visit to China",
             F_LEAD_H, tw_, leading=48)
    y = para(d, tx, y + 8,
             "Xi and Kim agree to deepen ties",
             F_LEAD_D, tw_, fill=(64, 60, 52), leading=30)
    y = para(d, tx, y + 10,
             "Kim left Beijing by special train on Wednesday, stopping in "
             "Tianjin on the way home, state media said on Thursday — a "
             "first state visit since 1982.",
             F_BODY, tw_, fill=(48, 46, 40), leading=27)
    lead_art(d, 622, 198, 366, 268)
    d.text((622, 472), "Kim's armoured train leaves Beijing.  (Illustration)",
           font=font(SANS, 14), fill=SOFT)
    hline(d, x0, x1, 500, width=2)

    # ---- row 2: three stories
    cols = [x0, 366, 696]
    cw = 292
    ry = 516
    story(d, cols[0], ry, cw, "UNITED STATES",
          "Senate passes Epstein bill",
          "Unanimous in the Senate; House voted 419-4.",
          icon_capitol)
    story(d, cols[1], ry, cw, "SOUTH KOREA",
          "Ex-first lady's 5-year term upheld",
          "Kim Keon Hee took luxury gifts for political favours.",
          icon_scales)
    story(d, cols[2], ry, cw, "ENERGY  •  THE GULF",
          "Oil up a third day in the Gulf",
          "Brent $95.53 a barrel; Iran threatens energy sites.",
          icon_barrel)
    hline(d, x0, x1, 736, width=2)

    # ---- row 3: two stories + briefs box
    ry = 750
    story(d, cols[0], ry, cw, "MIDDLE EAST",
          "Trump clears US aid for Syria",
          "Published Wednesday; no arms package named.",
          icon_flag)
    story(d, cols[1], ry, cw, "INDIA",
          "India votes on a bigger parliament",
          "Votes on 543 to 850 seats; a third for women.",
          icon_parliament)
    bx, by, bw = cols[2], ry, cw
    d.rectangle([bx, by, bx + bw, by + 212], fill=TINT)
    d.rectangle([bx, by, bx + bw, by + 212], outline=RULE, width=2)
    d.text((bx + 14, by + 10), "ALSO TODAY", font=F_KICK, fill=RED)
    yy = para(d, bx + 14, by + 40,
              "Bannu bomb kills 3 children, a driver; 17 hurt.",
              F_BRIEF, bw - 28, leading=23)
    yy = para(d, bx + 14, yy + 6,
              "Thaksin's acquittal in royal insult case upheld.",
              F_BRIEF, bw - 28, leading=23)
    para(d, bx + 14, yy + 6,
         "Haiti reopens main hospital shut by gang violence.",
         F_BRIEF, bw - 28, leading=23)

    # ---- footer
    hline(d, x0, x1, 970, width=2)
    d.text((x0, 978),
           "Sources: Reuters, AP, AFP, Yonhap and KCNA — reporting first published 3 December 2026.",
           font=F_FOOT, fill=SOFT)
    d.text((x0, 998),
           "One day's world news, in one image. Drawn by an AI agent for make.fun.",
           font=F_FOOT, fill=SOFT)
    return img


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "frontpage.png"
    img = build()
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} {img.size} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
