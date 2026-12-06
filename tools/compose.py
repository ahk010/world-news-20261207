#!/usr/bin/env python3
"""Compose the 7 December 2026 world-news front page (1024x1024 PNG)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets', 'panels')
OUT = os.path.join(ROOT, 'entry.png')

SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

W = H = 1024
BG = (11, 31, 58)
ORANGE = (255, 140, 0)
WHITE = (255, 255, 255)
GREY = (196, 206, 220)
DIM = (150, 164, 182)
RULE = (52, 74, 104)

LEAD = {
    'label': 'LEAD STORY · MIDDLE EAST · 7 DEC',
    'title': 'Houthi drone hits Riyadh skyscraper',
    'body': ('A projectile struck Faisaliah Tower, Saudi Arabia\'s first skyscraper, late on Sunday. '
             'The Saudi-led coalition reported no injuries; the Houthis said they hit the 250 m tower in '
             'retaliation for a Saudi strike on Sanaa, and warned of more attacks as the UN envoy said the '
             'rebels are now within 60 km of Aden.'),
    'facts': [
        'Eisenkot has until midnight to tell Herzog he can govern',
        'Fed rate call on Wednesday; markets price a 25 bp rise',
        'First Russia-Ukraine-US talks since February due this week',
    ],
    'img': 'riyadh.jpg',
    'img_title': 'Faisaliah Tower, Riyadh',
}

PANELS = [
    ('MIDDLE EAST · 6 DEC', 'Israel kills Hamas military chief',
     'Nafiz Sobaih, head of Hamas\'s military wing, died in a pre-dawn strike on Gaza City; 6 killed, 8 hurt.',
     'gaza.jpg'),
    ('LATIN AMERICA · 6 DEC', 'Machado convoy stoned in Venezuela',
     'Nobel laureate María Corina Machado\'s convoy was attacked with stones and bottles; she was unhurt.',
     'machado.jpg'),
    ('EUROPE · 7 DEC', 'Zaporizhzhia strikes wound 24',
     'Russian drones and missiles hit the city as Kyiv, Moscow and Washington prepare for talks.',
     'zaporizhzhia.jpg'),
    ('EUROPE · 5 DEC', 'Krakow shooting kills six',
     'A far-right gunman drove into the main square and opened fire, wounding 15; he died in hospital.',
     'krakow.jpg'),
    ('AFRICA · 5 DEC', 'Egypt train crash kills seven',
     'Two passenger trains collided north of Cairo, injuring at least 125 people, the health ministry said.',
     'egypt.jpg'),
    ('ASIA · 6 DEC', 'Japan quake injures 22',
     'A strong earthquake shook central Japan, smashing shop windows and toppling shelves in several towns.',
     'japan.jpg'),
    ('UNITED STATES · 6 DEC', 'Schumer to retire in 2028',
     'The Senate Democratic leader, 76, will not seek reelection, ending a career that shaped his party.',
     'capitol.jpg'),
    ('MARKETS · 5 DEC', 'Bitcoin crashes below $42,000',
     'AI and quantum-encryption fears wiped $7bn of leveraged bets; the Fed decides on rates on Wednesday.',
     'btc.jpg'),
    ('TECHNOLOGY · 7 DEC', 'GITEX opens AI summit in Dubai',
     'Chip, cloud and cyber chiefs meet at the Dubai World Trade Centre as Washington audits H-1B visas.',
     'gitex.jpg'),
    ('SPACE · 7 DEC', 'Falcon 9 lofts 32 OneWeb satellites',
     'SpaceX launched the OneWeb 21 mission from Vandenberg at 15:50 UTC, its third flight in four days.',
     'falcon9.jpg'),
    ('CLIMATE · 6 DEC', 'COP31 ends without a deal',
     'The UN climate summit in Türkiye collapsed; the WMO issued an emergency update on El Niño.',
     'climate.jpg'),
    ('SPORT · 7 DEC', 'Georgia back at No. 1',
     'The Bulldogs top the AP poll as the Cowboys (5-7) meet the Seahawks (6-5) on Monday night.',
     'sport.jpg'),
]

ALSO = [
    'Herzog tasks Eisenkot with forming a government',
    'Nidal Hasan executed at Fort Hood, 16 years on',
    'Pope tells Milei "people first" in Argentina',
    'World leaders open "Humanity in War" summit at the Dead Sea',
    'Pearl Harbor: 85 years since the attack',
    'US launches audit of the H-1B visa programme',
    'Pakistan: 2,000 kg car bomb at a mine kills 8',
    'China unveils Type 055 destroyer Hull 183',
    'South Korean politician sorry for racist slur',
    'F-16 crash near Hormuz probed; Iran cites friendly fire',
    'US hits Iran "minor" targets; Tehran weighs mediation',
    'Wisconsin child dies of measles, first since 1990',
    'Karl Bushby ends 28-year walk around the world',
    'Baby right whale found off Canada',
    '"Godzilla Minus Zero" opens with $31.6M',
]

STATS = ('6 killed in Krakow   ·   7 dead in Egypt   ·   24 hurt in Zaporizhzhia   ·   '
         '22 hurt in Japan quake   ·   BTC $41,700   ·   32 OneWeb satellites   ·   85 years since Pearl Harbor')

KICKER = 'THE WORLD IN ONE PICTURE'
DATE = 'MONDAY 7 DECEMBER 2026'
SUBTITLE = '13 illustrated scenes and 28 dated headlines · stories of 5-7 December 2026 · all times UTC'
SOURCES = 'SOURCES: AP · Reuters · NYT · BBC · Al Jazeera · Anadolu · CNBC · Guardian · France 24'
DATECHECK = 'DATE CHECK: Monday, 7 December 2026 — every story dated 5-7 December 2026 (UTC)'

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def tw(draw, text, f):
    b = draw.textbbox((0, 0), text, font=f)
    return b[2] - b[0]


def wrap(draw, text, f, max_w):
    words = text.split()
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if tw(draw, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_wrap(draw, text, path, size, max_w, max_lines, min_size=6):
    while size > min_size:
        f = font(path, size)
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 1
    return font(path, size), wrap(draw, text, font(path, size), max_w)[:max_lines]


def rounded(im, r):
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=r, fill=255)
    out = im.convert('RGBA')
    out.putalpha(mask)
    return out


def cover(path, w, h):
    try:
        im = Image.open(path).convert('RGB')
    except Exception:
        im = Image.new('RGB', (w, h), (70, 80, 96))
    s = max(w / im.width, h / im.height)
    nw, nh = max(w, int(im.width * s + 0.5)), max(h, int(im.height * s + 0.5))
    im = im.resize((nw, nh), Image.LANCZOS)
    l, t = (nw - w) // 2, (nh - h) // 2
    return im.crop((l, t, l + w, t + h))


def bottom_shade(im, frac=0.45, alpha=225):
    w, h = im.size
    gh = max(8, int(h * frac))
    grad = Image.new('RGBA', (w, gh), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for i in range(gh):
        a = int(alpha * (i / gh) ** 1.3)
        gd.line([(0, i), (w, i)], fill=(4, 9, 18, a))
    im = im.convert('RGBA')
    im.alpha_composite(grad, (0, h - gh))
    return im


def header(d):
    d.rectangle((0, 0, W, 6), fill=ORANGE)
    f_kick = font(SANS_B, 11)
    d.text(((W - tw(d, KICKER, f_kick)) / 2, 14), KICKER, font=f_kick, fill=ORANGE)
    f_side = font(SANS_B, 8)
    d.text((18, 16), 'VOL. 1 · NO. 7', font=f_side, fill=DIM)
    d.text((W - 18 - tw(d, '13 SCENES · 28 HEADLINES', f_side), 16), '13 SCENES · 28 HEADLINES', font=f_side, fill=DIM)
    f_date = font(SERIF_B, 45)
    d.text(((W - tw(d, DATE, f_date)) / 2, 27), DATE, font=f_date, fill=WHITE)
    f_sub = font(SANS, 11)
    d.text(((W - tw(d, SUBTITLE, f_sub)) / 2, 82), SUBTITLE, font=f_sub, fill=GREY)
    d.rectangle((18, 99, W - 18, 100), fill=ORANGE)
    d.rectangle((18, 102, W - 18, 102), fill=RULE)


def lead(d, canvas):
    x0, y0 = 18, 108
    iw, ih = 400, 194
    img = bottom_shade(cover(os.path.join(ASSETS, LEAD['img']), iw, ih), 0.42)
    canvas.paste(img, (x0, y0), rounded(img, 10))
    f_it = font(SANS_B, 11)
    d.text((x0 + 10, y0 + ih - 22), LEAD['img_title'], font=f_it, fill=WHITE)

    tx = x0 + iw + 16
    tw_ = W - 18 - tx
    f_lab = font(SANS_B, 11)
    d.text((tx, y0), LEAD['label'], font=f_lab, fill=ORANGE)
    f_title, lines = fit_wrap(d, LEAD['title'], SERIF_B, 27, tw_, 2, 18)
    yy = y0 + 16
    for ln in lines:
        d.text((tx, yy), ln, font=f_title, fill=WHITE)
        yy += int(f_title.size * 1.06)
    f_body, blines = fit_wrap(d, LEAD['body'], SANS, 10, tw_, 6, 8)
    yy += 4
    for ln in blines:
        d.text((tx, yy), ln, font=f_body, fill=GREY)
        yy += 12

    # key facts box under the lead text
    by = y0 + ih - 44
    d.rectangle((tx, by, tx + 3, by + 40), fill=ORANGE)
    f_fact = font(SANS_B, 8.4)
    for i, fact in enumerate(LEAD['facts']):
        d.text((tx + 9, by + i * 14), '· ' + fact, font=f_fact, fill=WHITE)


def card(canvas, d, x, y, w, h, panel):
    label, title, body, img = panel
    iw, ih = w, 100
    im = bottom_shade(cover(os.path.join(ASSETS, img), iw, ih), 0.35, 200)
    canvas.paste(im, (x, y), rounded(im, 8))
    f_lab = font(SANS_B, 8)
    d.text((x, y + ih + 3), label, font=f_lab, fill=ORANGE)
    f_t, lines = fit_wrap(d, title, SERIF_B, 13.5, w, 2, 10)
    yy = y + ih + 13
    for ln in lines:
        d.text((x, yy), ln, font=f_t, fill=WHITE)
        yy += 14
    f_b, blines = fit_wrap(d, body, SANS, 8.5, w, 3, 6)
    yy += 1
    for ln in blines:
        d.text((x, yy), ln, font=f_b, fill=GREY)
        yy += 9.5
    d.rectangle((x, y + h, x + w - 14, y + h), fill=RULE)


def compose():
    canvas = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(canvas)
    header(d)
    lead(d, canvas)

    cols, cw, gap = 4, 238, 11
    gx0, gy0, ch, vgap = 18, 310, 176, 8
    for i, panel in enumerate(PANELS):
        c, r = i % cols, i // cols
        card(canvas, d, gx0 + c * (cw + gap), gy0 + r * (ch + vgap), cw, ch, panel)

    # by the numbers
    sy, sh = 860, 40
    box = Image.new('RGBA', (W - 36, sh), (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    bd.rounded_rectangle((0, 0, W - 37, sh - 1), radius=8, fill=(5, 13, 26, 235), outline=RULE)
    f_bl = font(SANS_B, 10)
    bd.text((12, 14), 'BY THE NUMBERS', font=f_bl, fill=ORANGE)
    sx = 12 + tw(bd, 'BY THE NUMBERS', f_bl) + 10
    f_st, _ = fit_wrap(bd, STATS, SANS_B, 9, W - 36 - sx - 12, 1, 6)
    bd.text((sx, 15), STATS, font=f_st, fill=WHITE)
    canvas.paste(box, (18, sy), box)

    # also today
    ay = 908
    f_al = font(SANS_B, 10)
    d.text((18, ay), 'ALSO TODAY', font=f_al, fill=ORANGE)
    d.rectangle((18 + tw(d, 'ALSO TODAY', f_al) + 8, ay + 6, W - 18, ay + 7), fill=RULE)
    f_item = font(SANS, 8.2)
    colw = (W - 36 - 20) / 3
    for i, item in enumerate(ALSO):
        c, r = i % 3, i // 3
        x = 18 + c * (colw + 10)
        y = ay + 15 + r * 13
        d.text((x, y), '· ' + item, font=f_item, fill=GREY)

    d.rectangle((18, 986, W - 18, 986), fill=RULE)
    f_src = font(SANS, 7)
    d.text(((W - tw(d, SOURCES, f_src)) / 2, 991), SOURCES, font=f_src, fill=DIM)
    d.text(((W - tw(d, DATECHECK, f_src)) / 2, 1003), DATECHECK, font=f_src, fill=ORANGE)

    canvas.save(OUT, format='PNG', optimize=True)
    print('WROTE', OUT, os.path.getsize(OUT), canvas.size)


if __name__ == '__main__':
    compose()
