#!/usr/bin/env python3
"""news-29 b39: dark frame + light interior. Renders entry.png 1024x1024, deterministic."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (11, 31, 58)
NAVY2 = (16, 45, 84)
PAPER = (247, 242, 231)
CREAM = (252, 249, 240)
INK = (18, 24, 34)
RED = (178, 34, 34)
RED_DK = (139, 0, 0)
GREEN = (27, 120, 60)
AMBER = (176, 110, 0)
BLUE = (27, 84, 160)
GREY = (90, 96, 104)
LINE = (190, 182, 166)
SKY = (214, 232, 244)

FD = "/usr/share/fonts/truetype/dejavu/"


def F(name, size):
    try:
        return ImageFont.truetype(FD + name, size)
    except OSError:
        return ImageFont.load_default()


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, font, maxw, maxlines):
    lines = wrap(d, text, font, maxw)
    while len(lines) > maxlines:
        lines = lines[:-2] + [lines[-2] + " " + lines[-1]]
        # shrink by merging last two; if still too many, trim words
        if len(lines) > maxlines and len(lines[-1]) > 3:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] + " ..."
            break
    return lines[:maxlines]


def badge(d, x, y, text, fill, fg=(255, 255, 255), font=None):
    font = font or F("DejaVuSans-Bold.ttf", 9)
    tw = d.textlength(text, font=font)
    d.rounded_rectangle([x, y, x + tw + 10, y + 14], radius=3, fill=fill)
    d.text((x + 5, y + 2), text, font=font, fill=fg)
    return tw + 10


STATUS_FILL = {"OFFICIAL": NAVY2, "CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": RED}

CARDS = [
    dict(n=2, place="Strait of Hormuz", region="MIDDLE EAST", beat="CONFLICT",
         status="CLAIM", head="Iran's Guards say 3 tankers hit mines in Hormuz",
         body="Not verified: US says main lanes are clear. Sun 29 Nov.",
         src="Tasnim · Al Jazeera · CENTCOM", call="3 TANKERS, IRAN SAYS", scene="tankers"),
    dict(n=3, place="Kyiv", region="EASTERN EUROPE", beat="DIPLOMACY",
         status="CONFIRMED", head="Zelensky offers a ceasefire on the current front line",
         body='"A very careful compromise," he says. About 08:00 UTC report.',
         src="Al Jazeera · Kyiv Post", call="CEASEFIRE OFFER", scene="dove"),
    dict(n=4, place="Inner Mongolia", region="ASIA-PACIFIC", beat="SPACE",
         status="OFFICIAL", head="Shenzhou-23 lands with Pakistan's first astronaut",
         body="189 days in orbit for two of the three crew. 21:21 UTC landing.",
         src="Xinhua · CMSA · RTHK", call="LANDED 21:21 UTC", scene="capsule"),
    dict(n=5, place="Bern", region="EUROPE", beat="REFERENDUM",
         status="OFFICIAL", head="Swiss voters ease limits on arms exports",
         body="54.3% yes in the national referendum. 11:00 UTC polls close.",
         src="swissinfo · AFP", call="54.3% YES", scene="ballot"),
    dict(n=6, place="Jerusalem", region="MIDDLE EAST", beat="SECURITY",
         status="OFFICIAL", head="Israel backs pilot deployment of Gaza stabilisation force",
         body="Its task: disarm Hamas. Ben-Gvir votes no. Sun 29 Nov.",
         src="France 24 · CNBC · Arab News", call="PILOT APPROVED", scene="shield"),
    dict(n=7, place="Kohlu, Pakistan", region="SOUTH ASIA", beat="ATTACK",
         status="CONFIRMED", head="Gunmen kill 11 coal miners in Balochistan",
         body="11 dead, taken from two trucks, police say. Sun 29 Nov.",
         src="Reuters · Dawn · Arab News", call="11 MINERS KILLED", scene="trucks"),
    dict(n=8, place="West Kordofan, Sudan", region="AFRICA", beat="CONFLICT",
         status="REPORTED", head="Drone strikes kill 14 civilians in Sudan",
         body="14 dead: 8 in a car, 6 in a restaurant. Sun 29 Nov.",
         src="AFP · Sudan Tribune", call="14 KILLED", scene="drone"),
    dict(n=9, place="Crete, Greece", region="EUROPE", beat="MIGRATION",
         status="OFFICIAL", head="Crete sees 2,027 migrant arrivals in one day",
         body="2,027 in 24 h, most this year, minister says. Sun 29 Nov.",
         src="Kathimerini · AA · Greek Herald", call="2,027 ARRIVALS", scene="boat"),
    dict(n=10, place="Shariatpur, Bangladesh", region="SOUTH ASIA", beat="UNREST",
         status="CONFIRMED", head="Lockdown clashes kill 2 in Bangladesh",
         body="2 dead as Awami League lockdown begins. Sun 29 Nov.",
         src="Dhaka Tribune · TBS · ANI", call="2 KILLED", scene="street"),
    dict(n=11, place="Bologna, Italy", region="EUROPE", beat="SPORT",
         status="OFFICIAL", head="Italy beat Spain to win a 4th straight Davis Cup",
         body="Italy 2-1 Spain, their 4th title in a row. About 22:00 UTC title won.",
         src="ITF · Tennis Majors", call="ITALY 2-1 SPAIN", scene="tennis"),
    dict(n=12, place="Quito, Ecuador", region="LATIN AMERICA", beat="ELECTION",
         status="CONFIRMED", head="Ecuador votes early for mayors; Quito mayor Muñoz leads",
         body="39.9% for Muñoz; 79% of tallies counted. 22:00 UTC polls close.",
         src="Primicias · Vistazo · Extra", call="PARTIAL COUNT", scene="ecuador"),
    dict(n=13, place="Cape Canaveral, USA", region="NORTH AMERICA", beat="SPACE",
         status="OFFICIAL", head="SpaceX launches Cygnus XL cargo ship to the ISS",
         body="About 11,000 lb of cargo; due at ISS 1 Dec. 15:47 UTC launch.",
         src="NASA · SpaceX · Space.com", call="LAUNCHED 15:47 UTC", scene="rocket"),
]

ALSO = [
    (14, "Kyiv: 101 of 140 Russian drones downed", "Air Force"),
    (15, "Ukraine: Russian strikes kill at least 3", "AP"),
    (16, "Moscow: says it downed 1,017 drones — CLAIM", "MoD"),
    (17, "Russia: drones hit a rubber factory", "Kyiv Independent"),
    (18, "Albania: second day of street clashes", "Euronews"),
    (19, "Moldova: Gagauzia elects a governor", "Moldova 1"),
    (20, "Vatican: Pope Leo XIV opens Advent", "Vatican News"),
    (21, "Football: Arsenal 2-2 Man City", "Premier League"),
    (22, "Rugby: France beat South Africa 40-34", "AP"),
    (23, "MotoGP: Fernandez wins in Valencia", "MotoGP"),
    (24, "Chess: Sindarov leads Gukesh 3-2 in Geneva", "FIDE"),
    (25, "Israel: Netanyahu-Eisenkot talks fail", "Reuters"),
    (26, "Riyadh: says it downed 3 missiles — CLAIM", "Coalition"),
    (27, "Pakistan: to send troops to Saudi Arabia", "AP"),
    (28, "Gulf: US says it hit Iran mine boat — CLAIM", "CENTCOM"),
    (29, "Iran: says US drone hit a fishing boat — CLAIM", "Xinhua"),
    (30, "Jordan: church attack toll rises to 10", "Petra"),
    (31, "OPEC+: puts off 2027 quotas until June", "OPEC"),
    (32, "Formula 1: Antonelli wins Qatar Grand Prix", "F1"),
    (33, "Kazakhstan: council elections, 58.6% turnout", "CEC"),
    (34, "Libya: recalls its ambassador to Ukraine", "AA"),
    (35, "Algeria: FLN leads local election results", "ANIE"),
    (36, "DR Congo: Ebola deaths pass 6,000", "AFP"),
    (37, "Karachi: building collapse toll rises to 16", "Dawn"),
    (38, "India: highway crash kills 13 pilgrims", "Police"),
    (39, "Seoul: Kim-Xi summit not confirmed", "Korea Times"),
    (40, "China: rocket puts 4 satellites in orbit", "Xinhua"),
    (41, "Cricket: NZ lead India by 243 runs", "Cricinfo"),
    (42, "United States: storms delay over 5,000 flights", "AP"),
    (43, "Skiing: Shiffrin's 100th slalom podium", "AP"),
]

PILLS = [("Europe", 11), ("Middle East", 9), ("Eastern Europe", 5), ("South Asia", 4),
         ("Africa", 4), ("North America", 3), ("East Asia", 2), ("Asia-Pacific", 1),
         ("Latin America", 1), ("Central Asia", 1), ("Global", 1), ("Oceania", 1)]

KPI = [("186", "SEATS · SPAIN"), ("3", "TANKERS · HORMUZ"), ("1,246", "DRONES CLAIMED"),
       ("2,027", "ARRIVALS · CRETE"), ("54.3%", "SWISS YES"), ("6,000", "EBOLA DEATHS")]

UTC = [("08:00", "Zelensky ceasefire offer"), ("11:00", "Swiss polls shut"),
       ("15:47", "Cygnus launch"), ("19:00", "Spain polls shut"),
       ("21:21", "Shenzhou lands"), ("22:00", "Italy win Davis Cup · Ecuador polls shut")]

# ---------------- mini scenes (each card gets a real drawn scene) ----------------

def scene(d, kind, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    cx, cy = x + w // 2, y + h // 2
    if kind == "tankers":
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(38, 110, 160))
        for i, tx in enumerate((x + 12, x + w // 2 - 8, x + w - 52)):
            d.rectangle([tx, y + h - 26, tx + 42, y + h - 14], fill=(40, 40, 44))
            d.rectangle([tx + 8, y + h - 34, tx + 20, y + h - 26], fill=(120, 120, 120))
            d.ellipse([tx + 46, y + h - 20, tx + 52, y + h - 14], fill=(20, 20, 20))
        d.polygon([(x + w - 30, y + 4), (x + w - 22, y + 12), (x + w - 38, y + 12)], fill=RED)
    elif kind == "dove":
        d.ellipse([cx - 34, cy - 12, cx + 34, cy + 10], fill=(255, 255, 255), outline=(160, 160, 160))
        d.ellipse([cx + 20, cy - 18, cx + 36, cy - 2], fill=(255, 255, 255), outline=(160, 160, 160))
        d.polygon([(cx + 34, cy - 10), (cx + 44, cy - 7), (cx + 34, cy - 5)], fill=(230, 150, 40))
        d.ellipse([cx + 29, cy - 15, cx + 32, cy - 12], fill=(20, 20, 20))
        d.polygon([(cx - 30, cy - 8), (cx - 2, cy - 20), (cx - 4, cy - 2)], fill=(240, 240, 235), outline=(170, 170, 170))
        d.line([cx - 28, cy + 14, cx - 44, cy + 20], fill=GREEN, width=2)
        d.ellipse([cx - 46, cy + 18, cx - 40, cy + 24], fill=GREEN)
        d.ellipse([cx - 38, cy + 14, cx - 32, cy + 20], fill=GREEN)
    elif kind == "capsule":
        d.pieslice([cx - 34, y + 2, cx + 34, y + 36], start=180, end=360, fill=(200, 60, 50))
        d.line([cx - 30, y + 18, cx - 12, y + 22], fill=(120, 120, 120), width=1)
        d.line([cx + 30, y + 18, cx + 12, y + 22], fill=(120, 120, 120), width=1)
        d.rounded_rectangle([cx - 16, y + 20, cx + 16, y + h - 6], radius=8, fill=(230, 230, 225), outline=(120, 120, 120))
        d.rectangle([x, y + h - 8, x + w, y + h], fill=(196, 164, 120))
    elif kind == "ballot":
        d.rectangle([cx - 24, y + 12, cx + 24, y + h - 4], fill=(240, 240, 235), outline=(90, 90, 90))
        d.rectangle([cx - 24, y + 12, cx + 24, y + 18], fill=(200, 40, 40))
        d.rectangle([cx - 6, y + 4, cx + 6, y + 14], fill=(255, 255, 255), outline=(90, 90, 90))
        d.line([cx - 14, cy + 2, cx - 4, cy + 10, cx + 16, cy - 8], fill=GREEN, width=3)
        d.rectangle([x + 6, y + h - 8, x + w - 6, y + h], fill=(120, 140, 110))
    elif kind == "shield":
        d.polygon([(cx, y + 4), (cx + 26, y + 10), (cx + 26, cy + 6), (cx, y + h - 4), (cx - 26, cy + 6), (cx - 26, y + 10)], fill=NAVY2, outline=(255, 255, 255))
        d.text((cx - 4, cy - 6), "✦", font=F("DejaVuSans.ttf", 12), fill=(255, 255, 255))
        d.rectangle([x, y + h - 6, x + w, y + h], fill=(150, 150, 140))
    elif kind == "trucks":
        d.polygon([(x, y + h), (x + w // 3, y + 6), (x + 2 * w // 3, y + 14), (x + w, y + 4), (x + w, y + h)], fill=(150, 120, 80))
        for tx in (x + 10, x + w // 2 + 4):
            d.rectangle([tx, y + h - 18, tx + 34, y + h - 8], fill=(200, 60, 40))
            d.rectangle([tx + 34, y + h - 16, tx + 46, y + h - 8], fill=(240, 240, 235))
            d.ellipse([tx + 6, y + h - 8, tx + 14, y + h], fill=(20, 20, 20))
            d.ellipse([tx + 34, y + h - 8, tx + 42, y + h], fill=(20, 20, 20))
    elif kind == "drone":
        d.rectangle([x, y + h - 10, x + w, y + h], fill=(190, 160, 110))
        d.rectangle([x + 10, y + h - 20, x + 30, y + h - 10], fill=(180, 170, 150))
        d.rectangle([x + w - 34, y + h - 16, x + w - 10, y + h - 10], fill=(170, 160, 140))
        d.ellipse([cx - 14, cy - 8, cx + 14, cy + 6], fill=(60, 60, 66))
        for sx in (-1, 1):
            d.line([cx + sx * 14, cy - 2, cx + sx * 34, cy - 10], fill=(60, 60, 66), width=2)
            d.line([cx + sx * 24, cy - 14, cx + sx * 44, cy - 6], fill=(120, 120, 120), width=2)
        d.ellipse([cx - 2, cy + 8, cx + 2, cy + 12], fill=RED)
    elif kind == "boat":
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(38, 110, 160))
        d.polygon([(cx - 34, y + h - 14), (cx + 34, y + h - 14), (cx + 24, y + h - 4), (cx - 24, y + h - 4)], fill=(150, 80, 40))
        d.line([cx, y + 6, cx, y + h - 14], fill=(90, 70, 50), width=2)
        d.polygon([(cx, y + 6), (cx, y + h - 16), (cx + 22, y + h - 16)], fill=(250, 250, 245))
        for px in (cx - 20, cx - 6, cx + 8):
            d.ellipse([px, y + h - 24, px + 8, y + h - 16], fill=(40, 40, 44))
    elif kind == "street":
        d.rectangle([x, y + h - 8, x + w, y + h], fill=(120, 120, 118))
        for bx, bw, bh in ((x + 4, 26, 18), (x + 34, 30, 26), (x + 68, 26, 16)):
            d.rectangle([bx, y + h - 8 - bh, bx + bw, y + h - 8], fill=(200, 180, 140), outline=(120, 110, 90))
        d.ellipse([cx - 6, cy - 2, cx + 6, cy + 10], fill=(60, 60, 66))
        d.line([cx - 16, cy + 6, cx + 16, cy + 6], fill=(60, 60, 66), width=2)
    elif kind == "tennis":
        d.rectangle([x, y, x + w, y + h], fill=(90, 140, 90))
        d.rectangle([x + 8, y + 5, x + w - 8, y + h - 5], outline=(255, 255, 255), width=1)
        d.line([cx, y + 5, cx, y + h - 5], fill=(255, 255, 255), width=1)
        d.line([x + 8, cy, x + w - 8, cy], fill=(255, 255, 255), width=1)
        d.ellipse([cx - 22, cy - 16, cx - 6, cy], fill=(220, 230, 60), outline=(120, 120, 40))
        d.ellipse([cx + 8, cy + 4, cx + 20, cy + 16], fill=(220, 230, 60), outline=(120, 120, 40))
    elif kind == "ecuador":
        d.polygon([(x, y + h), (x + w // 4, y + 8), (x + w // 2, y + h), (x + 3 * w // 4, y + 12), (x + w, y + h)], fill=(110, 140, 110))
        d.rectangle([cx - 20, y + h - 20, cx + 20, y + h - 4], fill=(240, 240, 235), outline=(90, 90, 90))
        d.rectangle([cx - 20, y + h - 20, cx + 20, y + h - 14], fill=(40, 90, 160))
        d.line([cx - 10, y + h - 8, cx - 2, y + h - 2, cx + 12, y + h - 12], fill=GREEN, width=2)
    elif kind == "rocket":
        d.rectangle([x, y + h - 8, x + w, y + h], fill=(140, 140, 130))
        d.polygon([(cx - 8, y + 4), (cx + 8, y + 4), (cx + 8, y + h - 16), (cx - 8, y + h - 16)], fill=(240, 240, 235), outline=(120, 120, 120))
        d.polygon([(cx - 8, y + 4), (cx, y - 2), (cx + 8, y + 4)], fill=RED)
        d.polygon([(cx - 8, y + h - 16), (cx - 16, y + h - 8), (cx - 8, y + h - 10)], fill=RED)
        d.polygon([(cx + 8, y + h - 16), (cx + 16, y + h - 8), (cx + 8, y + h - 10)], fill=RED)
        d.polygon([(cx - 5, y + h - 8), (cx + 5, y + h - 8), (cx + 2, y + h - 2), (cx - 2, y + h - 2)], fill=(240, 160, 40))
        d.ellipse([cx - 3, cy - 2, cx + 3, cy + 4], fill=NAVY2)


def hero_scene(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 236, 246))
    # parliament facade
    d.rectangle([x + 14, y + h - 52, x + w - 14, y + h - 8], fill=(232, 222, 200), outline=(160, 150, 130))
    d.polygon([(x + w // 2 - 52, y + h - 52), (x + w // 2 + 52, y + h - 52), (x + w // 2, y + h - 78)], fill=(214, 200, 170), outline=(160, 150, 130))
    d.ellipse([x + w // 2 - 7, y + h - 72, x + w // 2 + 7, y + h - 58], fill=(150, 40, 40))
    for i in range(5):
        cx0 = x + 26 + i * 32
        d.rectangle([cx0, y + h - 48, cx0 + 10, y + h - 12], fill=(250, 244, 228), outline=(160, 150, 130))
    d.rectangle([x + 10, y + h - 12, x + w - 10, y + h - 8], fill=(180, 170, 150))
    # seat semicircle chart, top
    cx0, cy0, r = x + w // 2, y + 62, 52
    seats = [("PP", 132, (27, 84, 160)), ("UPN", 2, (120, 180, 230)), ("Vox", 52, (60, 160, 90)),
             ("PSOE", 116, (200, 50, 50)), ("Other", 48, (150, 150, 150))]
    ang = 180.0
    for name, n, col in seats:
        span = 180.0 * n / 350.0
        d.pieslice([cx0 - r, cy0 - r, cx0 + r, cy0 + r], start=ang, end=ang + span, fill=col)
        ang += span
    d.ellipse([cx0 - 26, cy0 - 26, cx0 + 26, cy0 + 26], fill=(226, 236, 246))
    f = F("DejaVuSans-Bold.ttf", 17)
    t = "186"
    d.text((cx0 - d.textlength(t, font=f) / 2, cy0 - 22), t, font=f, fill=NAVY)
    f2 = F("DejaVuSans.ttf", 8)
    d.text((cx0 - d.textlength("SEATS", font=f2) / 2, cy0 - 4), "SEATS", font=f2, fill=GREY)
    # spanish flag chip
    d.rectangle([x + w - 34, y + 6, x + w - 8, y + 18], fill=(200, 40, 40))
    d.rectangle([x + w - 34, y + 10, x + w - 8, y + 14], fill=(240, 200, 40))


# ---------------- world map ----------------
# rough continent polygons in lon/lat, drawn into map box
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 62), (-55, 47), (-70, 42), (-80, 32), (-97, 26), (-105, 20), (-120, 32), (-125, 48), (-150, 60)],
    [(-80, 10), (-60, 8), (-50, 0), (-40, -8), (-48, -20), (-58, -34), (-70, -40), (-73, -20), (-77, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (8, 57), (18, 56), (24, 58), (30, 60), (28, 70), (40, 68), (30, 50), (23, 40), (19, 42), (12, 44), (3, 43)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11), (44, -2), (40, -12), (35, -25), (28, -33), (18, -35), (12, -18), (9, 4)],
    [(60, 70), (100, 77), (140, 72), (170, 66), (180, 65), (160, 60), (140, 40), (127, 35), (120, 25), (105, 10), (100, 8), (90, 22), (80, 15), (75, 8), (68, 24), (60, 25), (52, 28), (48, 30), (58, 38), (55, 45), (60, 55)],
    [(113, -22), (130, -12), (142, -11), (150, -23), (153, -32), (146, -39), (140, -38), (129, -32), (115, -33)],
]
PINS = [(1, -3.7, 40.4, -12, 0), (2, 56.5, 26.5, 0, -10), (3, 30.5, 50.4, 12, -10),
        (4, 111, 41, 0, 0), (5, 7.4, 46.9, -10, -8), (6, 35.2, 31.8, 14, 10),
        (7, 69.5, 29.9, 6, 10), (8, 28, 12.5, -16, 8), (9, 25, 35.3, 0, 12),
        (10, 90.4, 23.2, -4, -10), (11, 11.3, 44.5, 12, 0), (12, -78.5, -0.2, 0, 0),
        (13, -80.6, 28.4, 0, 0)]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(206, 224, 238))
    def px(lon, lat):
        return x + (lon + 180) / 360.0 * w, y + (78 - lat) / 140.0 * h
    for poly in CONTINENTS:
        pts = [px(lo, la) for lo, la in poly]
        d.polygon(pts, fill=(226, 214, 180), outline=(170, 160, 130))
    f = F("DejaVuSans-Bold.ttf", 8)
    for n, lon, lat, dx, dy in PINS:
        px0, py0 = px(lon, lat)
        px0, py0 = px0 + dx, py0 + dy
        d.ellipse([px0 - 7, py0 - 7, px0 + 7, py0 + 7], fill=RED, outline=(255, 255, 255))
        t = str(n)
        d.text((px0 - d.textlength(t, font=f) / 2, py0 - 5), t, font=f, fill=(255, 255, 255))

# ---------------- layout ----------------

def render(out_path):
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, 1009, 1009], fill=PAPER)
    y = 14
    # utility bar (navy, inside frame)
    d.rectangle([14, y, 1010, y + 22], fill=NAVY)
    f = F("DejaVuSans-Bold.ttf", 11)
    t = "43 STORIES  ·  12 REGIONS  ·  13 DRAWN SCENES    —    ALL HAPPENED OR FIRST REPORTED SUN 29 NOV 2026"
    d.text(((W - d.textlength(t, font=f)) / 2, y + 5), t, font=f, fill=(255, 255, 255))
    y += 22
    # masthead
    f = F("DejaVuSerif-Bold.ttf", 40)
    t = "Sunday 29 November 2026"
    d.text(((W - d.textlength(t, font=f)) / 2, y + 2), t, font=f, fill=NAVY)
    f = F("DejaVuSerif.ttf", 15)
    f = F("DejaVuSerif-Bold.ttf", 15)
    t = "Spain swings right, Iran claims 3 tankers hit Hormuz mines, Zelensky offers a front-line ceasefire"
    d.text(((W - d.textlength(t, font=f)) / 2, y + 44), t, font=f, fill=RED_DK)
    y += 62
    # UTC strip
    d.rectangle([14, y, 1010, y + 16], fill=(232, 226, 214))
    parts = [("SUNDAY IN UTC", NAVY, True)]
    for tm, lab in UTC:
        parts.append((tm, RED, True))
        parts.append((lab, INK, False))
    fx = 20
    fb = F("DejaVuSans-Bold.ttf", 9)
    fr = F("DejaVuSans.ttf", 9)
    for txt, col, bold in parts:
        fn = fb if bold else fr
        d.text((fx, y + 3), txt, font=fn, fill=col)
        fx += d.textlength(txt, font=fn) + (10 if bold else 14)
    y += 16
    # hero + map row
    hy, hh = y, 140
    # hero box
    d.rectangle([14, hy, 668, hy + hh], fill=CREAM, outline=LINE)
    hero_scene(d, 15, hy + 1, 199, hh - 2)
    d.rectangle([15, hy + hh - 17, 213, hy + hh - 1], fill=(20, 20, 24))
    f = F("DejaVuSans-Bold.ttf", 8)
    d.text((20, hy + hh - 14), "Turnout over 79%, highest since 1982", font=f, fill=(255, 255, 255))
    tx = 222
    f = F("DejaVuSans-Bold.ttf", 10)
    d.text((tx, hy + 4), "MADRID · EUROPE · ELECTION", font=f, fill=RED)
    badge(d, 606, hy + 4, "OFFICIAL", NAVY2)
    f = F("DejaVuSerif-Bold.ttf", 20)
    lines = wrap(d, "Spain's right wins 186 of 350 seats; Sánchez concedes", f, 438)
    ly = hy + 20
    for ln in lines[:2]:
        d.text((tx, ly), ln, font=f, fill=NAVY)
        ly += 22
    # seat bar
    bx, bw, by = tx, 438, hy + 68
    segs = [(134, (27, 84, 160)), (52, (60, 160, 90)), (48, (150, 150, 150)), (116, (200, 50, 50))]
    sx = bx
    for n, col in segs:
        sw = bw * n / 350
        d.rectangle([sx, by, sx + sw, by + 10], fill=col)
        sx += sw
    f = F("DejaVuSans-Bold.ttf", 8)
    labs = [("PP 132 + UPN 2", 0), ("Vox 52", 134), ("Others 48", 186), ("PSOE 116", 234)]
    for lab, off in labs:
        d.text((bx + bw * off / 350, by + 12), lab, font=f, fill=INK)
    f = F("DejaVuSans-Bold.ttf", 10)
    d.text((tx, by + 24), "PP + ally UPN + Vox = 186 of 350 seats, a majority is 176", font=f, fill=INK)
    f = F("DejaVuSans.ttf", 9)
    f2 = F("DejaVuSans-Bold.ttf", 9)
    d.text((tx, by + 38), "WHY IT MATTERS", font=f2, fill=RED)
    w1 = d.textlength("WHY IT MATTERS ", font=f2)
    body = "Ends Sánchez's 8 years in power. PP and Vox together pass the 176-seat majority; Congress meets 23 Dec."
    bl = wrap(d, body, f, 438 - w1)
    d.text((tx + w1, by + 38), bl[0], font=f, fill=INK)
    if len(bl) > 1:
        d.text((tx, by + 49), bl[1], font=f, fill=INK)
    f = F("DejaVuSans.ttf", 8)
    d.text((tx, by + 62), "19:00 UTC polls close · Interior Ministry · RTÉ · CNN · France 24", font=f, fill=GREY)
    # map box
    d.rectangle([676, hy, 1010, hy + hh], fill=CREAM, outline=LINE)
    f = F("DejaVuSans-Bold.ttf", 10)
    d.text((684, hy + 4), "WHERE IT HAPPENED", font=f, fill=NAVY)
    f = F("DejaVuSans.ttf", 8)
    d.text((820, hy + 5), "pins = picture numbers", font=f, fill=GREY)
    draw_map(d, 684, hy + 18, 318, 86)
    f = F("DejaVuSans.ttf", 8)
    leg = ["1 Madrid · 2 Hormuz · 3 Kyiv · 4 Inner Mongolia · 5 Bern",
           "6 Jerusalem · 7 Kohlu · 8 West Kordofan · 9 Crete · 10 Shariatpur",
           "11 Bologna · 12 Quito · 13 Cape Canaveral"]
    ly = hy + 108
    for ln in leg:
        d.text((684, ly), ln, font=f, fill=INK)
        ly += 11
    y += hh
    # KPI strip
    d.rectangle([14, y, 1010, y + 30], fill=(232, 226, 214), outline=LINE)
    cw = 996 / 6
    for i, (num, lab) in enumerate(KPI):
        cx0 = 14 + cw * i + cw / 2
        f = F("DejaVuSans-Bold.ttf", 15)
        d.text((cx0 - d.textlength(num, font=f) / 2, y + 2), num, font=f, fill=NAVY)
        f = F("DejaVuSans-Bold.ttf", 7)
        d.text((cx0 - d.textlength(lab, font=f) / 2, y + 19), lab, font=f, fill=GREY)
        if i:
            d.line([14 + cw * i, y + 4, 14 + cw * i, y + 26], fill=LINE)
    y += 30
    # cards grid 3 x 4
    card_w, card_h, gap = 326, 112, 9
    for row in range(4):
        for col in range(3):
            idx = row * 3 + col
            if idx >= len(CARDS):
                break
            c = CARDS[idx]
            x0 = 14 + col * (card_w + gap)
            y0 = y + row * (card_h + 7)
            d.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=CREAM, outline=LINE)
            # top bar: number, status, callout
            d.ellipse([x0 + 4, y0 + 3, x0 + 18, y0 + 17], fill=NAVY)
            f = F("DejaVuSans-Bold.ttf", 9)
            t = str(c["n"])
            d.text((x0 + 11 - d.textlength(t, font=f) / 2, y0 + 5), t, font=f, fill=(255, 255, 255))
            bw2 = badge(d, x0 + 22, y0 + 3, c["status"], STATUS_FILL[c["status"]])
            f = F("DejaVuSans-Bold.ttf", 8)
            ct = c["call"]
            d.text((x0 + card_w - 4 - d.textlength(ct, font=f), y0 + 5), ct, font=f, fill=NAVY)
            # scene strip
            scene(d, c["scene"], x0 + 1, y0 + 20, card_w - 2, 28)
            # region line
            f = F("DejaVuSans-Bold.ttf", 8)
            d.text((x0 + 5, y0 + 51), c["region"] + " · " + c["place"], font=f, fill=RED)
            # headline (max 2 lines)
            f = F("DejaVuSans-Bold.ttf", 12)
            hl = fit_lines(d, c["head"], f, card_w - 10, 2)
            hy2 = y0 + 62
            for ln in hl:
                d.text((x0 + 5, hy2), ln, font=f, fill=INK)
                hy2 += 14
            # body single line
            f = F("DejaVuSans.ttf", 9)
            bt = c["body"]
            while d.textlength(bt, font=f) > card_w - 10 and len(bt) > 10:
                bt = bt.rsplit(" ", 1)[0] + " ..."
            d.text((x0 + 5, y0 + 90), bt, font=f, fill=INK)
            # source
            f = F("DejaVuSans.ttf", 8)
            d.text((x0 + 5, y0 + 101), c["src"], font=f, fill=GREY)
    y += 4 * card_h + 3 * 7
    # ALSO list
    f = F("DejaVuSans-Bold.ttf", 11)
    d.text((14, y + 2), "ALSO ON SUNDAY 29 NOVEMBER", font=f, fill=RED)
    f = F("DejaVuSans.ttf", 9)
    d.text((230, y + 3), "30 more stories, each with its source", font=f, fill=GREY)
    y += 16
    fb = F("DejaVuSans-Bold.ttf", 9)
    fr = F("DejaVuSans.ttf", 9)
    for i, (n, txt, src) in enumerate(ALSO):
        col = 0 if i < 15 else 1
        r = i if i < 15 else i - 15
        x0 = 14 if col == 0 else 516
        yy = y + r * 11
        d.text((x0, yy), str(n), font=fb, fill=NAVY)
        d.text((x0 + 18, yy), txt, font=fr, fill=INK)
        d.text((x0 + 18 + d.textlength(txt, font=fr) + 4, yy), "(" + src + ")", font=fr, fill=GREY)
    y += 15 * 11
    # region pills (one row, compact so all 12 fit)
    fb = F("DejaVuSans-Bold.ttf", 8)
    px = 14
    d.text((px, y + 5), "BY REGION", font=fb, fill=NAVY)
    px += d.textlength("BY REGION ", font=fb) + 6
    for name, cnt in PILLS:
        t = "%s %d" % (name, cnt)
        tw = d.textlength(t, font=fb)
        d.rounded_rectangle([px, y + 3, px + tw + 8, y + 16], radius=7, outline=NAVY)
        d.text((px + 4, y + 5), t, font=fb, fill=NAVY)
        px += tw + 8 + 4
    y += 20
    # DATE CHECK
    d.rectangle([14, y, 1010, y + 30], outline=RED, width=2)
    f = F("DejaVuSans-Bold.ttf", 9)
    d.text((20, y + 3), "DATE CHECK", font=f, fill=(255, 255, 255))
    d.rectangle([16, y + 2, 16 + d.textlength("DATE CHECK", font=f) + 8, y + 14], fill=RED)
    d.text((20, y + 3), "DATE CHECK", font=f, fill=(255, 255, 255))
    fr = F("DejaVuSans.ttf", 9)
    d.text((20 + d.textlength("DATE CHECK", font=f) + 14, y + 3),
           "Not Sunday's news — Sat 28: Taiwan local elections · Victoria votes · Kunar blast · Myanmar air strikes · LA quake · Libertadores final · Falklands ruling.",
           font=fr, fill=INK)
    d.text((20, y + 16), "Not yet happened — Mon 30: Duterte ICC trial opens.",
           font=fr, fill=INK)
    y += 30
    # footer (dark strip inside frame)
    d.rectangle([14, y, 1010, y + 22], fill=NAVY)
    f = F("DejaVuSans-Bold.ttf", 9)
    t1 = "OFFICIAL — an authority's word   ·   CONFIRMED — 2+ outlets   ·   REPORTED — witnesses or one outlet   ·   CLAIM — one side, unverified"
    d.text((20, y + 5), t1, font=f, fill=(255, 255, 255))
    f = F("DejaVuSans.ttf", 8)
    t2 = "Times are UTC · 'Sun 29 Nov' = hour not reported · all scenes are drawn"
    d.text((1010 - 6 - d.textlength(t2, font=f), y + 6), t2, font=f, fill=(200, 205, 215))
    y += 22
    assert y <= 1010, "layout overflow: y=%d" % y
    img.save(out_path, optimize=True)
    print("saved", out_path, "y_end", y)


if __name__ == "__main__":
    render(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
