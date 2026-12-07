from PIL import Image, ImageDraw, ImageFont, ImageOps
import os
import math

# Fixed data (do not modify strings)
LEAD = {'label': 'LEAD STORY · MIDDLE EAST · 7 DEC',
 'title': 'Houthi drone hits Riyadh skyscraper',
 'body': "A projectile struck Faisaliah Tower, Saudi Arabia's first skyscraper, late on Sunday. The "
         'Saudi-led coalition reported no injuries; the Houthis said they hit the 250 m tower in retaliation '
         'for a Saudi strike on Sanaa, and warned of more attacks as the UN envoy said the rebels are now '
         'within 60 km of Aden.',
 'facts': ['Eisenkot has until midnight to tell Herzog he can govern',
           'Fed rate call on Wednesday; markets price a 25 bp rise',
           'First Russia-Ukraine-US talks since February due this week'],
 'img': 'riyadh.jpg',
 'img_title': 'Faisaliah Tower, Riyadh'}

PANELS = [('MIDDLE EAST · 6 DEC',
  'Israel kills Hamas military chief',
  "Nafiz Sobaih, head of Hamas's military wing, died in a pre-dawn strike on Gaza City; 6 killed, 8 hurt.",
  'gaza.jpg'),
 ('LATIN AMERICA · 6 DEC',
  'Machado convoy stoned in Venezuela',
  "Nobel laureate María Corina Machado's convoy was attacked with stones and bottles; she was unhurt.",
  'machado.jpg'),
 ('EUROPE · 7 DEC',
  'Zaporizhzhia strikes wound 24',
  'Russian drones and missiles hit the city as Kyiv, Moscow and Washington prepare for talks.',
  'zaporizhzhia.jpg'),
 ('EUROPE · 5 DEC',
  'Krakow shooting kills six',
  'A far-right gunman drove into the main square and opened fire, wounding 15; he died in hospital.',
  'krakow.jpg'),
 ('AFRICA · 5 DEC',
  'Egypt train crash kills seven',
  'Two passenger trains collided north of Cairo, injuring at least 125 people, the health ministry said.',
  'egypt.jpg'),
 ('ASIA · 6 DEC',
  'Japan quake injures 22',
  'A strong earthquake shook central Japan, smashing shop windows and toppling shelves in several towns.',
  'japan.jpg'),
 ('UNITED STATES · 6 DEC',
  'Schumer to retire in 2028',
  'The Senate Democratic leader, 76, will not seek reelection, ending a career that shaped his party.',
  'capitol.jpg'),
 ('MARKETS · 5 DEC',
  'Bitcoin crashes below $42,000',
  'AI and quantum-encryption fears wiped $7bn of leveraged bets; the Fed decides on rates on Wednesday.',
  'btc.jpg'),
 ('TECHNOLOGY · 7 DEC',
  'GITEX opens AI summit in Dubai',
  'Chip, cloud and cyber chiefs meet at the Dubai World Trade Centre as Washington audits H-1B visas.',
  'gitex.jpg'),
 ('SPACE · 7 DEC',
  'Falcon 9 lofts 32 OneWeb satellites',
  'SpaceX launched the OneWeb 21 mission from Vandenberg at 15:50 UTC, its third flight in four days.',
  'falcon9.jpg'),
 ('CLIMATE · 6 DEC',
  'COP31 ends without a deal',
  'The UN climate summit in Türkiye collapsed; the WMO issued an emergency update on El Niño.',
  'climate.jpg'),
 ('SPORT · 7 DEC',
  'Georgia back at No. 1',
  'The Bulldogs top the AP poll as the Cowboys (5-7) meet the Seahawks (6-5) on Monday night.',
  'sport.jpg')]

ALSO = ['Herzog tasks Eisenkot with forming a government',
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
 '"Godzilla Minus Zero" opens with $31.6M']

STATS = '6 killed in Krakow   ·   7 dead in Egypt   ·   24 hurt in Zaporizhzhia   ·   22 hurt in Japan quake   ·   BTC $41,700   ·   32 OneWeb satellites   ·   85 years since Pearl Harbor'

KICKER = 'THE WORLD IN ONE PICTURE'

DATE = 'MONDAY 7 DECEMBER 2026'

SUBTITLE = '13 scenes and 28 dated headlines from every region · stories of 5-7 December 2026 · all times UTC'

SOURCES = 'SOURCES: AP · Reuters · NYT · BBC · Al Jazeera · Anadolu · CNBC · Guardian · France 24'

DATECHECK = 'DATE CHECK: Monday, 7 December 2026 — every story dated 5-7 December 2026 (UTC)'

# Constants
W = H = 1024
BG = (11, 31, 58)
ORANGE = (255, 140, 0)
WHITE = (255, 255, 255)
GREY = (196, 206, 220)
DIM = (150, 164, 182)
RULE = (52, 74, 104)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets', 'panels')
OUT = os.path.join(ROOT, 'entry.png')

# Font files
FONT_SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_SANS_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_SERIF_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

# Font cache
_font_cache = {}

def font(path, size):
    key = (path, int(size))
    if key in _font_cache:
        return _font_cache[key]
    try:
        f = ImageFont.truetype(path, int(size))
    except Exception:
        f = ImageFont.load_default()
    _font_cache[key] = f
    return f


def tw(draw, text, f):
    try:
        return f.getsize(text)[0]
    except Exception:
        return draw.textbbox((0,0), text, font=f)[2]


def wrap(draw, text, f, max_w):
    words = text.split(' ')
    lines = []
    cur = ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if tw(draw, test, f) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_wrap(draw, text, path, size, max_w, max_lines, min_size=6):
    s = size
    while s >= min_size:
        f = font(path, s)
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        s -= 1
    # fallback: return smallest
    return font(path, min_size), wrap(draw, text, font(path, min_size), max_w)


def rounded(im, r):
    # im is RGBA
    w, h = im.size
    mask = Image.new('L', (w, h), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, w, h], radius=r, fill=255)
    im2 = im.copy()
    im2.putalpha(mask)
    return im2


def cover(path, w, h):
    try:
        im = Image.open(path).convert('RGB')
    except Exception:
        im = Image.new('RGB', (w, h), (70, 80, 96))
        return im
    iw, ih = im.size
    scale = max(w / iw, h / ih)
    new_size = (math.ceil(iw * scale), math.ceil(ih * scale))
    im = im.resize(new_size, Image.LANCZOS)
    left = (new_size[0] - w) // 2
    top = (new_size[1] - h) // 2
    im = im.crop((left, top, left + w, top + h))
    return im


def bottom_shade(im, frac=0.45, alpha=225):
    # im is RGB or RGBA, return RGBA
    if im.mode != 'RGBA':
        base = im.convert('RGBA')
    else:
        base = im.copy()
    w, h = base.size
    overlay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    shade_h = int(h * frac)
    for i in range(shade_h):
        a = int(alpha * (i / (shade_h - 1)))
        y = h - shade_h + i
        draw.rectangle([0, y, w, y + 1], fill=(0, 0, 0, a))
    return Image.alpha_composite(base, overlay)


def header(d):
    # d is ImageDraw for a W x H canvas
    # top orange bar 0..6
    d.rectangle([0, 0, W, 6], fill=ORANGE)
    # KICKER centered, 11px bold orange at y=14
    f_kicker = font(FONT_SANS_BOLD, 11)
    # use tw helper for width
    w_k = tw(d, KICKER, f_kicker)
    d.text(((W - w_k) / 2, 14), KICKER, font=f_kicker, fill=ORANGE)
    # left small text
    f_small = font(FONT_SANS_BOLD, 8)
    d.text((18, 16), 'VOL. 1 · NO. 7', font=f_small, fill=DIM)
    # right small text right-aligned 18px from right
    txt = '13 SCENES · 28 HEADLINES'
    w_txt = tw(d, txt, f_small)
    d.text((W - 18 - w_txt, 16), txt, font=f_small, fill=DIM)
    # DATE big center 45px serif bold y=27
    f_date = font(FONT_SERIF_BOLD, 45)
    w_date = tw(d, DATE, f_date)
    d.text(((W - w_date) / 2, 27), DATE, font=f_date, fill=WHITE)
    # SUBTITLE 11px grey center y=82
    f_sub = font(FONT_SANS, 11)
    w_sub = tw(d, SUBTITLE, f_sub)
    d.text(((W - w_sub) / 2, 82), SUBTITLE, font=f_sub, fill=GREY)
    # orange line y=99, RULE line y=102 from x=18 to x=1006
    d.rectangle([18, 99, 1006, 101], fill=ORANGE)
    d.rectangle([18, 102, 1006, 103], fill=RULE)


def lead(d, canvas):
    # draw lead area starting y=108
    # left image box 400x194 at (18,108)
    img_x, img_y = 18, 108
    img_w, img_h = 400, 194
    img_path = os.path.join(ASSETS, LEAD['img'])
    im = cover(img_path, img_w, img_h)
    im = bottom_shade(im, frac=0.45, alpha=225)
    im_rgba = im.convert('RGBA')
    im_r = rounded(im_rgba, 10)
    canvas.paste(im_r, (img_x, img_y), im_r)
    # image title bottom-left (28,280) with 11px bold white
    f_it = font(FONT_SANS_BOLD, 11)
    d.text((28, 280), LEAD['img_title'], font=f_it, fill=WHITE)
    # right text area x=434..1006
    tx_x = 434
    # label at y=108 11px bold orange
    d.text((tx_x, 108), LEAD['label'], font=font(FONT_SANS_BOLD, 11), fill=ORANGE)
    # title 27px serif bold white, max 2 lines, leading 1.06
    max_w = 1006 - tx_x
    f_title, lines = fit_wrap(d, LEAD['title'], FONT_SERIF_BOLD, 27, max_w, max_lines=2)
    y = 124
    line_h = int(27 * 1.06)
    for line in lines[:2]:
        d.text((tx_x, y), line, font=f_title, fill=WHITE)
        y += line_h
    # body 10px GREY, max 6 lines, line spacing 12
    f_body, blines = fit_wrap(d, LEAD['body'], FONT_SANS, 10, max_w, max_lines=6)
    y = 124 + 2 * line_h + 6  # approximate gap
    for i, line in enumerate(blines[:6]):
        d.text((tx_x, y + i * 12), line, font=f_body, fill=GREY)
    # orange vertical bar at x=443, y starting 258, width 3, height 40
    bar_x = 443
    bar_y = 258
    d.rectangle([bar_x, bar_y, bar_x + 3, bar_y + 40], fill=ORANGE)
    # facts to right starting x=443+6? spec: right side x=443 start bullets
    fact_x = 443 + 6
    fy = bar_y
    f_fact = font(FONT_SANS_BOLD, 8.4)
    for i, fact in enumerate(LEAD['facts']):
        txt = '· ' + fact
        d.text((fact_x, fy + i * 14), txt, font=f_fact, fill=WHITE)

# End of file: contains data, constants, helpers, header(d), lead(d, canvas)

def card(canvas, d, x, y, w, h, panel):
    # panel: (label, title, body, img)
    label, title, body, img = panel
    # top image w x 100 at (x,y), rounded 8
    img_h = 100
    img_path = os.path.join(ASSETS, img)
    im = cover(img_path, w, img_h)
    im = bottom_shade(im, frac=0.35, alpha=200)
    im_rgba = im.convert('RGBA')
    im_r = rounded(im_rgba, 8)
    canvas.paste(im_r, (x, y), im_r)
    # label at y+103 8px bold orange
    d.text((x, y + 103), label, font=font(FONT_SANS_BOLD, 8), fill=ORANGE)
    # title at y+113, 13.5px serif bold white, max 2 lines, leading 14
    max_w = w
    f_title, lines = fit_wrap(d, title, FONT_SERIF_BOLD, 13.5, max_w, max_lines=2)
    ty = y + 113
    for i, line in enumerate(lines[:2]):
        d.text((x, ty + i * 14), line, font=f_title, fill=WHITE)
    # body after title: 8.5px GREY, max 3 lines, line spacing 9.5
    # compute y after title
    body_start = ty + 2 * 14
    f_body, blines = fit_wrap(d, body, FONT_SANS, 8.5, max_w, max_lines=3)
    for i, line in enumerate(blines[:3]):
        d.text((x, body_start + i * 9.5), line, font=f_body, fill=GREY)
    # bottom rule at y+h from x to x+w-14
    d.rectangle([x, y + h - 1, x + w - 14, y + h], fill=RULE)


def compose():
    canvas = Image.new('RGBA', (W, H), BG)
    d = ImageDraw.Draw(canvas)
    header(d)
    lead(d, canvas)
    # cards grid 4 cols, width 238, gap 11, left 18; rows y=310,494,678; h=176 gap 8
    card_w = 238
    card_h = 176
    gap_x = 11
    gap_y = 8
    left = 18
    rows_y = [310, 494, 678]
    idx = 0
    for r, ry in enumerate(rows_y):
        for c in range(4):
            if idx >= len(PANELS):
                break
            cx = left + c * (card_w + gap_x)
            card(canvas, d, cx, ry, card_w, card_h, PANELS[idx])
            idx += 1
    # numbers bar rounded rect (18,860)-(1006,900) fill (5,13,26,235) border RULE
    bar_box = (18, 860, 1006, 900)
    bar_w = bar_box[2] - bar_box[0]
    bar_h = bar_box[3] - bar_box[1]
    bar_img = Image.new('RGBA', (bar_w, bar_h), (5, 13, 26, 235))
    bar_draw = ImageDraw.Draw(bar_img)
    # border
    bar_draw.rounded_rectangle([0, 0, bar_w - 1, bar_h - 1], radius=6, outline=RULE)
    canvas.paste(bar_img, (bar_box[0], bar_box[1]), bar_img)
    # BY THE NUMBERS at left margin 12 y=874 10px bold orange
    f_by = font(FONT_SANS_BOLD, 10)
    d.text((18 + 12, 874), 'BY THE NUMBERS', font=f_by, fill=ORANGE)
    # STATS to the right of it with 10px gap, 9px bold white, shrink if needed
    f_stats_size = 9
    f_stats = font(FONT_SANS_BOLD, f_stats_size)
    max_w_stats = bar_box[2] - (18 + 12) - 10 - 18
    # place starting after BY THE NUMBERS text width + 10
    by_w = tw(d, 'BY THE NUMBERS', f_by)
    stats_x = 18 + 12 + by_w + 10
    # if too wide, reduce size
    while tw(d, STATS, f_stats) > (bar_box[2] - stats_x - 12) and f_stats_size > 6:
        f_stats_size -= 1
        f_stats = font(FONT_SANS_BOLD, f_stats_size)
    d.text((stats_x, 874), STATS, font=f_stats, fill=WHITE)
    # ALSO TODAY
    d.text((18, 908), 'ALSO TODAY', font=font(FONT_SANS_BOLD, 10), fill=ORANGE)
    # rule to right of label to x=1006
    lbl_w = tw(d, 'ALSO TODAY', font(FONT_SANS_BOLD, 10))
    x_line = 18 + lbl_w + 6
    d.rectangle([x_line, 912, 1006, 913], fill=RULE)
    # ALSO items: 15 items 3 cols x 5 rows, start y=923, col width (1024-36-20)/3, col gap 10, left 18
    start_y = 923
    col_gap = 10
    total_w = W - 36 - 20
    col_w = int(total_w / 3)
    for i in range(15):
        col = i % 3
        row = i // 3
        tx = 18 + col * (col_w + col_gap)
        ty = start_y + row * 13
        txt = '· ' + ALSO[i]
        d.text((tx, ty), txt, font=font(FONT_SANS, 8.2), fill=GREY)
    # footer rule y=986 x=18..1006
    d.rectangle([18, 986, 1006, 987], fill=RULE)
    # SOURCES center y=991 7px DIM
    f_src = font(FONT_SANS, 7)
    w_src = tw(d, SOURCES, f_src)
    d.text(((W - w_src) / 2, 991), SOURCES, font=f_src, fill=DIM)
    # DATECHECK center y=1003 7px ORANGE
    f_dc = font(FONT_SANS_BOLD, 7)
    w_dc = tw(d, DATECHECK, f_dc)
    d.text(((W - w_dc) / 2, 1003), DATECHECK, font=f_dc, fill=ORANGE)
    # save
    canvas_rgb = canvas.convert('RGB')
    canvas_rgb.save(OUT, format='PNG', optimize=True)
    print('WROTE', OUT, os.path.getsize(OUT), canvas_rgb.size)


if __name__ == '__main__':
    compose()
