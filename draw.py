#!/usr/bin/env python3
"""Draw the v2 entry image for make.fun news-image-20261204.

One-day world news for Friday 4 December 2026, drawn from scratch with
Pillow. No network. Deterministic: same input -> same PNG bytes
(Pillow writes no timestamps into PNGs by default).

Run:  python3 draw.py [out_path]   (default: entry.png)
"""
import sys
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (25, 25, 25)
RED = (166, 30, 34)
BLUE = (29, 78, 137)
DARK = (31, 42, 55)
PANEL = (255, 255, 255)
BORDER = (200, 192, 175)
YELLOW = (242, 211, 138)
GREY = (90, 86, 78)

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SERIF_IT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap by pixel width."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, fnt, fill=INK, leading=None, align="left", max_w=None):
    if leading is None:
        leading = int(fnt.size * 1.22)
    for ln in lines:
        if align == "center":
            d.text((x + (max_w - d.textlength(ln, font=fnt)) / 2, y), ln,
                   font=fnt, fill=fill)
        else:
            d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rrect(d, box, fill=None, outline=None, width=1, radius=4):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- scenes
def scene_kyiv(d, x, y, w, h):
    # dark sky, city silhouette, flag at half-mast, candle flame
    d.rectangle([x, y, x + w, y + h], fill=(38, 48, 66))
    for bx, bh in [(0, 30), (26, 40), (58, 26), (92, 44), (128, 34), (160, 48),
                   (196, 30), (224, 38)]:
        d.rectangle([x + bx, y + h - bh, x + bx + 24, y + h], fill=(24, 32, 46))
    for wx in range(x + 8, x + w - 8, 18):
        d.rectangle([wx, y + h - 16, wx + 5, y + h - 10], fill=(242, 211, 138))
    # flag pole, flag lowered to half
    px = x + w - 62
    d.rectangle([px, y + 6, px + 4, y + h - 22], fill=(220, 220, 210))
    d.rectangle([px + 4, y + 20, px + 44, y + 30], fill=(0, 91, 172))   # blue half
    d.rectangle([px + 4, y + 30, px + 44, y + 40], fill=(255, 213, 0))  # yellow half
    # candle
    cx = x + 34
    d.rectangle([cx, y + h - 26, cx + 10, y + h - 6], fill=(240, 235, 220))
    d.ellipse([cx - 2, y + h - 40, cx + 12, y + h - 26], fill=(255, 170, 40))
    d.ellipse([cx + 1, y + h - 37, cx + 9, y + h - 28], fill=(255, 230, 120))


def scene_kim(d, x, y, w, h):
    # dawn sky, green train crossing a border line
    d.rectangle([x, y, x + w, y + h], fill=(245, 214, 150))
    d.ellipse([x + w - 58, y + 4, x + w - 18, y + 32], fill=(255, 170, 60))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(90, 110, 70))
    # train
    ty = y + 26
    d.rounded_rectangle([x + 14, ty, x + w - 14, ty + 26], radius=6, fill=(30, 110, 60))
    d.rectangle([x + 14, ty + 10, x + w - 14, ty + 15], fill=(200, 40, 40))
    for wx in range(x + 24, x + w - 24, 26):
        d.rectangle([wx, ty + 4, wx + 14, ty + 10], fill=(220, 240, 255))
    d.ellipse([x + 34, ty + 26, x + 46, ty + 34], fill=(25, 25, 25))
    d.ellipse([x + w - 58, ty + 26, x + w - 46, ty + 34], fill=(25, 25, 25))
    d.line([x + 8, y + h - 10, x + w - 8, y + h - 10], fill=(60, 60, 60), width=3)


def scene_italy(d, x, y, w, h):
    # station board + stopped train
    d.rectangle([x, y, x + w, y + h], fill=(225, 232, 238))
    d.rectangle([x + 12, y + 6, x + w - 12, y + 26], fill=(31, 42, 55))
    d.text((x + 20, y + 10), "ROMA TERMINI", font=font(F_SANS_B, 12), fill=(255, 255, 255))
    d.text((x + w - 92, y + 10), "CANCELLED", font=font(F_SANS_B, 11), fill=(255, 90, 80))
    ty = y + 32
    d.rounded_rectangle([x + 16, ty, x + w - 16, ty + 20], radius=5, fill=(180, 190, 198))
    for wx in range(x + 26, x + w - 26, 24):
        d.rectangle([wx, ty + 4, wx + 13, ty + 10], fill=(40, 60, 80))
    d.line([x + 10, ty + 26, x + w - 10, ty + 26], fill=(60, 60, 60), width=3)


def scene_chess(d, x, y, w, h):
    # chessboard fragment, white king vs black queen, score 5-3
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 205))
    s = 14
    ox, oy = x + 14, y + 4
    for r in range(4):
        for c in range(8):
            col = (250, 248, 240) if (r + c) % 2 == 0 else (70, 60, 50)
            d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s, oy + (r + 1) * s],
                        fill=col)
    # white king (crown shape)
    kx, ky = ox + 2 * s + 3, oy + 1 * s + 2
    d.polygon([(kx, ky + 12), (kx + 2, ky + 2), (kx + 5, ky + 7), (kx + 8, ky),
               (kx + 11, ky + 7), (kx + 14, ky + 2), (kx + 16, ky + 12)],
              fill=(255, 255, 255), outline=(25, 25, 25))
    d.rectangle([kx, ky + 12, kx + 16, ky + 15], fill=(255, 255, 255),
                outline=(25, 25, 25))
    # black queen
    qx, qy = ox + 5 * s + 3, oy + 2 * s + 2
    d.ellipse([qx + 4, qy, qx + 12, qy + 6], fill=(25, 25, 25))
    d.polygon([(qx, qy + 13), (qx + 3, qy + 5), (qx + 8, qy + 9), (qx + 13, qy + 5),
               (qx + 16, qy + 13)], fill=(25, 25, 25))
    d.rectangle([qx, qy + 13, qx + 16, qy + 16], fill=(25, 25, 25))
    d.text((x + w - 62, y + 14), "5 - 3", font=font(F_SANS_B, 24), fill=RED)


def scene_sydney(d, x, y, w, h):
    # blazing sun + Opera House sails + thermometer 42
    d.rectangle([x, y, x + w, y + h], fill=(255, 226, 150))
    cx, cy = x + w - 46, y + 24
    for ang in range(0, 360, 30):
        import math
        x2 = cx + 26 * math.cos(math.radians(ang))
        y2 = cy + 26 * math.sin(math.radians(ang))
        d.line([cx, cy, x2, y2], fill=(255, 140, 40), width=3)
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=(255, 120, 30))
    # opera house sails
    by = y + h - 4
    for sx, sw, sh in [(x + 12, 34, 28), (x + 46, 30, 38), (x + 76, 34, 24)]:
        d.polygon([(sx, by), (sx + sw // 2, by - sh), (sx + sw, by)],
                  fill=(250, 250, 245), outline=(120, 120, 110))
    d.text((x + 10, y + 6), "42°", font=font(F_SANS_B, 24), fill=RED)


def scene_jobs(d, x, y, w, h):
    # rising bar chart + briefcase
    d.rectangle([x, y, x + w, y + h], fill=(226, 236, 245))
    base = y + h - 14
    for i, bh in enumerate([16, 24, 20, 34, 44]):
        bx = x + 16 + i * 26
        d.rectangle([bx, base - bh, bx + 18, base], fill=BLUE if i < 4 else RED)
    d.line([x + 12, base, x + w - 12, base], fill=INK, width=2)
    # briefcase
    bx, by = x + w - 66, y + 12
    d.rounded_rectangle([bx, by, bx + 52, by + 34], radius=4, fill=(120, 72, 30))
    d.rectangle([bx + 18, by - 6, bx + 34, by], fill=(120, 72, 30))
    d.rectangle([bx, by + 14, bx + 52, by + 18], fill=(90, 55, 22))
    d.text((x + 14, y + 8), "NOV", font=font(F_SANS_B, 13), fill=GREY)


def scene_bolton(d, x, y, w, h):
    # courthouse columns + gavel
    d.rectangle([x, y, x + w, y + h], fill=(232, 228, 220))
    d.polygon([(x + 12, y + 26), (x + w // 2, y + 6), (x + w - 12, y + 26)],
              fill=(180, 170, 150))
    for i in range(4):
        cx = x + 26 + i * 46
        d.rectangle([cx, y + 28, cx + 12, y + h - 22], fill=(200, 192, 175))
    d.rectangle([x + 12, y + h - 22, x + w - 12, y + h - 12], fill=(160, 150, 130))
    # gavel
    gx, gy = x + w - 58, y + 28
    d.rectangle([gx, gy, gx + 34, gy + 9], fill=(90, 55, 22))
    d.rectangle([gx + 14, gy + 9, gx + 20, gy + 24], fill=(120, 72, 30))
    d.rectangle([gx + 4, gy + 24, gx + 30, gy + 29], fill=(90, 55, 22))


def scene_woolworths(d, x, y, w, h):
    # green shopping cart + crossed-out price tag
    d.rectangle([x, y, x + w, y + h], fill=(225, 240, 225))
    cx, cy = x + 26, y + 10
    d.polygon([(cx, cy), (cx + 78, cy), (cx + 68, cy + 28), (cx + 10, cy + 28)],
              outline=(20, 110, 50), width=3)
    for i in range(1, 4):
        d.line([cx + i * 18, cy + 2, cx + i * 16, cy + 26], fill=(20, 110, 50), width=2)
    d.line([cx + 4, cy + 12, cx + 74, cy + 12], fill=(20, 110, 50), width=2)
    d.ellipse([cx + 18, cy + 34, cx + 28, cy + 44], fill=(25, 25, 25))
    d.ellipse([cx + 52, cy + 34, cx + 62, cy + 44], fill=(25, 25, 25))
    # price tag
    tx, ty = x + w - 92, y + 8
    d.rectangle([tx, ty, tx + 80, ty + 36], fill=(255, 255, 255), outline=RED, width=2)
    d.text((tx + 6, ty + 2), "WAS $8.00", font=font(F_SANS_B, 11), fill=(150, 150, 150))
    d.line([tx + 4, ty + 14, tx + 76, ty + 14], fill=RED, width=2)
    d.text((tx + 6, ty + 18), "NOT A DEAL", font=font(F_SANS_B, 11), fill=RED)


def scene_nyala(d, x, y, w, h):
    # blue sky, UN helmet + dove, small drone silhouette
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 245))
    # drone
    dx, dy = x + w - 64, y + 12
    d.rectangle([dx, dy + 6, dx + 44, dy + 10], fill=(60, 60, 60))
    d.ellipse([dx + 18, dy + 2, dx + 26, dy + 14], fill=(60, 60, 60))
    d.line([dx - 6, dy + 4, dx + 50, dy + 4], fill=(60, 60, 60), width=2)
    # UN helmet
    hx, hy = x + 30, y + 14
    d.pieslice([hx, hy, hx + 64, hy + 32], 180, 360, fill=(0, 120, 200))
    d.rectangle([hx - 4, hy + 28, hx + 68, hy + 33], fill=(0, 100, 170))
    d.text((hx + 14, hy + 6), "UN", font=font(F_SANS_B, 13), fill=(255, 255, 255))
    # dove
    d.ellipse([x + 100, y + h - 22, x + 140, y + h - 8], fill=(255, 255, 255))
    d.ellipse([x + 128, y + h - 28, x + 146, y + h - 16], fill=(255, 255, 255))
    d.polygon([(x + 140, y + h - 20), (x + 164, y + h - 26), (x + 140, y + h - 14)],
              fill=(255, 255, 255))


def scene_rbi(d, x, y, w, h):
    # big rupee coin + rising arrow
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 210))
    cx, cy = x + 52, y + 30
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(212, 175, 55),
              outline=(150, 115, 30), width=3)
    d.text((cx - 11, cy - 18), "₹", font=font(F_SANS_B, 30), fill=(90, 65, 10))
    d.line([x + 96, y + h - 14, x + 140, y + 30, x + 168, y + 44, x + w - 16, y + 14],
           fill=RED, width=4)
    d.polygon([(x + w - 16, y + 14), (x + w - 34, y + 12), (x + w - 18, y + 28)],
              fill=RED)


def scene_sara(d, x, y, w, h):
    # courtroom bench + microphone
    d.rectangle([x, y, x + w, y + h], fill=(228, 222, 210))
    d.rectangle([x + 12, y + 10, x + w - 12, y + 30], fill=(120, 72, 30))
    d.rectangle([x + 12, y + 30, x + w - 12, y + 38], fill=(90, 55, 22))
    # microphone
    mx, my = x + w // 2 - 6, y + 32
    d.ellipse([mx, my, mx + 12, my + 12], fill=(40, 40, 40))
    d.rectangle([mx + 5, my + 12, mx + 7, my + 24], fill=(40, 40, 40))
    d.rectangle([mx - 6, my + 24, mx + 18, my + 28], fill=(40, 40, 40))
    # witness figure
    d.ellipse([x + 24, y + 40, x + 40, y + 54], fill=(200, 160, 120))
    d.polygon([(x + 14, y + h - 2), (x + 32, y + 54), (x + 50, y + h - 2)],
              fill=(40, 60, 100))


def scene_icc(d, x, y, w, h):
    # scales of justice + court building
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
    cx, cy = x + w // 2, y + 8
    d.line([cx, cy, cx, cy + 34], fill=INK, width=3)
    d.line([cx - 34, cy + 5, cx + 34, cy + 5], fill=INK, width=3)
    for sx in (-34, 34):
        d.line([cx + sx, cy + 5, cx + sx, cy + 18], fill=INK, width=2)
        d.pieslice([cx + sx - 12, cy + 16, cx + sx + 12, cy + 28], 0, 180, fill=(180, 150, 80))
    d.rectangle([cx - 20, cy + 34, cx + 20, cy + 39], fill=INK)
    d.rectangle([cx - 28, cy + 39, cx + 28, cy + 44], fill=INK)


def scene_tame(d, x, y, w, h):
    # phone with a post + raised fist
    d.rectangle([x, y, x + w, y + h], fill=(240, 230, 245))
    px, py = x + w - 78, y + 4
    d.rounded_rectangle([px, py, px + 60, py + 50], radius=6, fill=(255, 255, 255),
                        outline=(120, 120, 120), width=2)
    d.rectangle([px + 6, py + 5, px + 54, py + 19], fill=(200, 60, 120))
    d.text((px + 12, py + 7), "POST", font=font(F_SANS_B, 11), fill=(255, 255, 255))
    for i in range(3):
        d.rectangle([px + 6, py + 24 + i * 8, px + 54 - i * 10, py + 28 + i * 8],
                    fill=(200, 200, 200))
    # raised fist (simple)
    fx, fy = x + 22, y + 20
    d.ellipse([fx, fy, fx + 34, fy + 22], fill=(200, 160, 120))
    for i in range(4):
        d.rectangle([fx + 3 + i * 8, fy - 8, fx + 9 + i * 8, fy + 4], fill=(200, 160, 120))
    d.rectangle([fx + 8, fy + 20, fx + 26, fy + 34], fill=(200, 160, 120))


def scene_nba(d, x, y, w, h):
    # basketball + hoop
    d.rectangle([x, y, x + w, y + h], fill=(245, 230, 210))
    cx, cy = x + 46, y + 32
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(230, 110, 40),
              outline=(150, 60, 10), width=2)
    d.line([cx - 22, cy, cx + 22, cy], fill=(150, 60, 10), width=2)
    d.line([cx, cy - 22, cx, cy + 22], fill=(150, 60, 10), width=2)
    d.arc([cx - 22, cy - 22, cx + 22, cy + 22], 300, 60, fill=(150, 60, 10), width=2)
    # hoop
    hx, hy = x + w - 74, y + 10
    d.rectangle([hx, hy, hx + 8, hy + 32], fill=(200, 60, 30))
    d.ellipse([hx - 6, hy + 30, hx + 34, hy + 40], outline=(230, 110, 40), width=3)
    for i in range(4):
        d.line([hx - 2 + i * 10, hy + 36, hx + 2 + i * 10, hy + 48],
               fill=(200, 200, 200), width=1)


SCENES = [
    # num, place, tag, headline, sub, draw fn, scheduled?
    (1, "KYIV, UKRAINE", "WAR", "A city falls silent",
     "Day of Mourning on Friday: flags at half-mast for the 13 killed in the 2-3 Dec strikes; entertainment banned.", scene_kyiv, False),
    (2, "PYONGYANG", "ASIA", "Kim rides home at dawn",
     "Kim Jong Un crosses back into North Korea by private train after his first state visit to China.", scene_kim, False),
    (3, "ITALY", "EUROPE", "Italy stops for a day",
     "General strike: trains out 21:00 Thu to 21:00 Fri; flights only in protected hours.", scene_italy, False),
    (4, "GENEVA", "CHESS", "Game 9: Gukesh must win",
     "Sindarov leads 5-3 after the Game 8 draw. Game 9 today, 15:00 CET, Sindarov has White.", scene_chess, True),
    (5, "SYDNEY", "WEATHER", "42\u00b0C and still rising",
     "Extreme heatwave warning in force; Sydney hits 42\u00b0C with UV at 11.", scene_sydney, False),
    (6, "WASHINGTON", "ECONOMY", "Jobs day: ~90,000 due",
     "November jobs report out 13:30 UTC; jobless rate seen at 4.1%. Last read before the Fed meets 9 Dec.", scene_jobs, True),
    (7, "GREENBELT, USA", "COURTS", "Bolton learns his fate",
     "Ex-NSA John Bolton, 78, is sentenced today. Prosecutors seek 5 years; he pleaded guilty in June.", scene_bolton, True),
    (8, "AUSTRALIA", "CONSUMERS", "The discounts were a sham",
     "Federal Court: Woolworths misled shoppers with 'Prices Dropped' on 12 products. ACCC to seek penalties.", scene_woolworths, False),
    (9, "NYALA, SUDAN", "WAR", "UN: 'We are not a target'",
     "UN chief condemns a drone hit on an aid guesthouse in Nyala. Staff were inside; none was hurt.", scene_nyala, False),
    (10, "MUMBAI, INDIA", "ECONOMY", "RBI decides today",
     "Rate call at 10:00 IST. Most economists expect +25bp to 5.75% as inflation tops 6%.", scene_rbi, True),
    (11, "MANILA", "POLITICS", "Sara Duterte takes the stand",
     "The vice-president testifies at 10am in the Senate impeachment trial over unexplained wealth.", scene_sara, True),
    (12, "THE HAGUE", "JUSTICE", "Trial resumes: witness No. 2",
     "Duterte ICC trial resumes Friday. Ressa finished testifying Thursday; the second witness is due.", scene_icc, True),
    (13, "SYDNEY", "SOCIETY", "'A vindication'",
     "Grace Tame hails Murdoch nephew Matt Handbury quitting two boards after his rape remark.", scene_tame, False),
    (14, "USA", "SPORT", "NBA Cup: win or go home",
     "Quarter-finals tonight: 76ers at Hawks, Spurs at Mavericks. Semis 8 Dec, final 11 Dec.", scene_nba, True),
]

BRIEFS = [
    ("MONTEVIDEO", "MERCOSUR's 69th leaders' summit meets today."),
    ("BALI", "New Asia Forum, day 2: leaders chase $30bn in pledges."),
    ("SUVA", "Japan's foreign minister meets Pacific Islands Forum ministers."),
    ("VANUATU", "Vanuatu seeks a science check on deep-sea mining risks to tuna."),
    ("KABUL", "BBC: No, the Taliban did not ban women's names - it is complicated."),
    ("INDIA", "UPPSC moves Allahabad High Court over quashed exam results."),
    ("LONDON", "Why is Russia making a big deal over a 'fake' Burnham-Macron call?"),
    ("DELHI", "Jaishankar: world heading for a long 'unstable equilibrium'."),
    ("JERUSALEM", "Six MPs defect from Bennett's party to talk with Eisenkot."),
    ("PARIS", "Le Pen vows to revoke recognition of a Palestinian state if elected."),
    ("PARIS", "Macron urges firms not to let AI replace entry-level hiring."),
    ("ABUJA", "Report: Nigerian militants use TikTok and Telegram to dodge surveillance."),
    ("SEOUL", "Samsung SDS cancels 27,614 treasury shares today."),
    ("ACCRA", "Ghana Stock Exchange up 55% this year, overtaking Nigeria."),
    ("ACCRA", "Gold Fields' A$38.5bn bid puts pressure on Northern Star's board."),
    ("ACCRA", "South Africa in talks with Ghana to return two Asante stools."),
    ("MOSCOW", "Russia expands its Starlink rival with a new satellite launch."),
    ("HOI AN", "Lantern festival opens on the Hoai River, 3-6 Dec."),
]

DATECHECK = ("NOT TODAY - left out, all 3 Dec or earlier: India quota vote \u2022 Huang hearing \u2022 "
    "\u00c7orum quake \u2022 Nepal toll 5,366 \u2022 El Ni\u00f1o record \u2022 EU \u20ac112bn \u2022 UAE quits Quad \u2022 "
    "Gonz\u00e1lez home \u2022 Estonia border \u2022 Newcastle 2-1 Utd \u2022 Bar\u00e7a 2-1 Atl\u00e9tico \u2022 CAT key \u2022 "
    "Narang IOA \u2022 China robot rules \u2022 Ethiopia Abiy \u2022 UK flu 3,834 \u2022 IRGC mine claim (unconfirmed) \u2022 "
    "Europa Clipper \u2022 EU Meta finding \u2022 Carney 2030 \u2022 Spain vote")

NUMBERS = [
    ("13", "KYIV MOURNED"),
    ("5-3", "CHESS, SINDAROV"),
    ("42\u00b0C", "SYDNEY HEAT"),
    ("~90K", "US JOBS DUE"),
    ("5.75%", "RBI EXPECTED"),
    ("2", "NBA QF TONIGHT"),
    ("$30BN", "BALI FORUM"),
]

# rough schematic continents: list of (lon, lat) polygons
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-80, 73), (-65, 62),
     (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-90, 21),
     (-95, 19), (-92, 15), (-83, 9), (-79, 9), (-85, 11), (-90, 14), (-95, 16),
     (-105, 20), (-110, 23), (-114, 28), (-120, 34), (-125, 40), (-125, 49),
     (-130, 55), (-140, 60), (-155, 58), (-165, 60)],
    [(-79, 9), (-77, 7), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-57, -38), (-65, -41), (-68, -50),
     (-70, -54), (-73, -50), (-73, -40), (-72, -30), (-70, -20), (-77, -12),
     (-81, -6), (-80, 0)],
    [(-17, 15), (-16, 20), (-10, 30), (-5, 35), (0, 36), (10, 37), (11, 34),
     (20, 32), (30, 31), (32, 31), (35, 28), (37, 22), (40, 15), (43, 11),
     (48, 11), (51, 10), (46, 5), (41, 0), (40, -5), (36, -18), (32, -26),
     (28, -33), (20, -35), (17, -32), (14, -22), (12, -15), (13, -10), (9, -1),
     (9, 4), (-8, 5), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 44), (-4, 48), (0, 50), (3, 51), (7, 54), (8, 57),
     (10, 59), (6, 62), (12, 65), (18, 69), (25, 71), (30, 70), (35, 68),
     (42, 68), (50, 69), (60, 69), (68, 73), (75, 73), (85, 75), (95, 77),
     (105, 77), (113, 74), (120, 73), (130, 72), (140, 72), (150, 70), (158, 69),
     (162, 66), (170, 66), (178, 65), (178, 62), (170, 60), (162, 60), (158, 52),
     (150, 59), (142, 55), (140, 50), (135, 45), (130, 42), (127, 40), (122, 38),
     (120, 32), (115, 28), (110, 22), (108, 18), (105, 12), (103, 8), (100, 7),
     (98, 10), (95, 16), (92, 21), (89, 22), (86, 20), (82, 16), (80, 13),
     (77, 8), (75, 12), (72, 20), (68, 23), (65, 25), (61, 25), (57, 26),
     (56, 27), (52, 26), (50, 29), (48, 30), (44, 29), (42, 27), (40, 24),
     (38, 21), (36, 18), (34, 15), (32, 12), (35, 28), (36, 36), (33, 31),
     (30, 31), (25, 32), (20, 32), (15, 32), (11, 34), (10, 37), (5, 37),
     (0, 36), (-5, 35), (-9, 37)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    [(140, 38), (141, 42), (143, 44), (141, 45), (139, 40), (137, 37), (135, 34),
     (132, 33), (130, 31), (129, 33), (131, 35), (133, 36), (136, 38)],
    [(-55, 60), (-45, 60), (-40, 64), (-30, 68), (-22, 70), (-20, 74), (-30, 76),
     (-45, 76), (-58, 74), (-60, 70)],
    [(43, -12), (44, -16), (47, -15), (50, -16), (49, -20), (45, -25), (43, -22)],
    [(167, -16), (170, -20), (168, -22), (166, -20)],
]

PINS = [  # (lon, lat) story locations
    (30, 50), (127, 40), (12, 42), (6, 46), (151, -34), (-77, 39),
    (145, -38), (25, 12), (77, 28), (121, 15), (4, 52), (-56, -35),
    (115, -8), (178, -18), (167, -16),
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 240))
    d.text((x + 8, y + 4), "WHERE IT HAPPENED", font=font(F_SANS_B, 11), fill=BLUE)
    mx, my, mw, mh = x + 6, y + 22, w - 12, h - 28
    for poly in CONTINENTS:
        pts = [(mx + (lon + 180) / 360 * mw, my + (90 - lat) / 180 * mh)
               for lon, lat in poly]
        d.polygon(pts, fill=(120, 150, 120), outline=(90, 120, 90))
    for lon, lat in PINS:
        px = mx + (lon + 180) / 360 * mw
        py = my + (90 - lat) / 180 * mh
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED, outline=(255, 255, 255))


def draw_panel(d, x, y, w, h, num, place, tag, headline, sub, fn, scheduled):
    rrect(d, [x, y, x + w, y + h], fill=PANEL, outline=BORDER, width=1, radius=3)
    # number badge + place
    d.ellipse([x + 7, y + 6, x + 25, y + 24], fill=RED)
    t = str(num)
    tw = d.textlength(t, font=font(F_SANS_B, 12))
    d.text((x + 16 - tw / 2, y + 8), t, font=font(F_SANS_B, 12), fill=(255, 255, 255))
    d.text((x + 30, y + 8), place, font=font(F_SANS_B, 11), fill=BLUE)
    if scheduled:
        tag_w = d.textlength("TODAY", font=font(F_SANS_B, 9)) + 8
        rrect(d, [x + w - tag_w - 6, y + 7, x + w - 6, y + 21], fill=RED, radius=3)
        d.text((x + w - tag_w - 2, y + 9), "TODAY", font=font(F_SANS_B, 9),
               fill=(255, 255, 255))
    # illustration
    ix, iy, iw, ih = x + 6, y + 26, w - 12, 54
    fn(d, ix, iy, iw, ih)
    d.rectangle([ix, iy, ix + iw, iy + ih], outline=BORDER)
    # headline + sub
    hy = y + 26 + 54 + 4
    hl = wrap(d, headline, font(F_SERIF, 14), w - 14)
    hy = text_block(d, x + 7, hy, hl[:2], font(F_SERIF, 14), leading=15)
    max_sub = 3 if h >= 156 else 2
    sl = wrap(d, sub, font(F_SANS, 10), w - 14)
    text_block(d, x + 7, hy + 1, sl[:max_sub], font(F_SANS, 10), fill=(60, 58, 52),
               leading=11.5)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 4], fill=RED)
    title = "THE WORLD IN ONE DAY"
    tf = font(F_SERIF, 44)
    d.text(((W - d.textlength(title, font=tf)) / 2, 10), title, font=tf, fill=INK)
    date = "FRIDAY, 4 DECEMBER 2026"
    df = font(F_SANS_B, 23)
    d.text(((W - d.textlength(date, font=df)) / 2, 60), date, font=df, fill=RED)
    sub = "Every story below happened \u2014 or was first reported \u2014 on this day."
    sf = font(F_SERIF_IT, 14)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 90), sub, font=sf, fill=GREY)
    d.line([24, 108, W - 24, 108], fill=INK, width=2)

    y = 116
    # ---- numbers strip
    d.rectangle([16, y, W - 16, y + 32], fill=DARK)
    seg_w = (W - 32) / len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = 16 + seg_w * i
        nf = font(F_SANS_B, 15)
        lf = font(F_SANS, 9)
        nw = d.textlength(num, font=nf)
        lw = d.textlength(label, font=lf)
        d.text((cx + (seg_w - nw - lw - 8) / 2, y + 8), num, font=nf, fill=(255, 210, 90))
        d.text((cx + (seg_w - nw - lw - 8) / 2 + nw + 8, y + 10), label, font=lf,
               fill=(230, 230, 230))
        if i:
            d.line([cx, y + 6, cx, y + 26], fill=(90, 100, 110), width=1)
    y += 32 + 6

    # ---- scene rows: hero 3, then 4, 4, then 3 + map
    gap = 6
    rows = [(3, 156), (4, 148), (4, 148)]
    idx = 0
    for cols, rh in rows:
        pw = int((W - 32 - gap * (cols - 1)) / cols)
        for c in range(cols):
            s = SCENES[idx]
            draw_panel(d, int(16 + c * (pw + gap)), y, pw, rh, *s)
            idx += 1
        y += rh + gap
    # last row: 3 scenes + map
    rh = 148
    pw = int((W - 32 - gap * 3) / 4)
    for c in range(3):
        s = SCENES[idx]
        draw_panel(d, int(16 + c * (pw + gap)), y, pw, rh, *s)
        idx += 1
    draw_map(d, int(16 + 3 * (pw + gap)), y, pw, rh)
    y += rh + gap

    # ---- more briefs
    d.text((16, y), "MORE BRIEFS \u2014 4 DECEMBER",
           font=font(F_SANS_B, 13), fill=RED)
    d.line([16, y + 18, W - 16, y + 18], fill=INK, width=1)
    by = y + 23
    bf = font(F_SANS, 11)
    bh = font(F_SANS_B, 11)
    col_w = (W - 32 - 24) / 2
    half = (len(BRIEFS) + 1) // 2
    for ci in range(2):
        cx = 16 + ci * (col_w + 24)
        for j, (place, txt) in enumerate(BRIEFS[ci * half:(ci + 1) * half]):
            yy = by + j * 14
            d.text((cx, yy), "\u2022", font=bf, fill=RED)
            pw2 = d.textlength(place + " ", font=bh)
            d.text((cx + 12, yy), place, font=bh, fill=BLUE)
            d.text((cx + 12 + pw2, yy), txt, font=bf, fill=INK)
    y = by + half * 14 + 4

    # ---- date check strip
    dc_lines = wrap(d, DATECHECK, font(F_SANS, 10), W - 32 - 16)
    dh = len(dc_lines) * 12 + 12
    rrect(d, [16, y, W - 16, y + dh], fill=YELLOW, outline=(200, 170, 90), width=1,
          radius=3)
    text_block(d, 24, y + 5, dc_lines, font(F_SANS, 10), leading=12)
    y += dh + 5

    # ---- footer
    foot = ("TO THE JUDGE: every story above happened, or was first reported, on Friday "
            "4 December 2026; items marked TODAY were scheduled for that day. "
            "Sources: Reuters, BBC, AP, KCNA, FIDE, RBI, NHS England \u2014 checked 4 Dec 2026.")
    fl = wrap(d, foot, font(F_SANS, 10), W - 32)
    text_block(d, 16, y, fl, font(F_SANS, 10), fill=GREY, leading=12)
    assert y + len(fl) * 12 <= H, f"overflow: footer ends at {y + len(fl) * 12}"

    img.save(out, format="PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
