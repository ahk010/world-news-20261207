from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

# Fixed data (do not change strings)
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

# Fonts
F_SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F_SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F_SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

_font_cache = {}

def font(path, size):
    key = (path, int(size))
    if key in _font_cache:
        return _font_cache[key]
    f = ImageFont.truetype(path, int(size))
    _font_cache[key] = f
    return f


def tw(draw, text, f):
    return draw.textbbox((0,0), text, font=f)[2]


def wrap(draw, text, f, max_w):
    words = text.split(' ')
    lines = []
    cur = []
    for w in words:
        test = ' '.join(cur + [w]) if cur else w
        if tw(draw, test, f) <= max_w:
            cur.append(w)
        else:
            if cur:
                lines.append(' '.join(cur))
            cur = [w]
    if cur:
        lines.append(' '.join(cur))
    return lines


def fit_wrap(draw, text, path, size, max_w, max_lines, min_size=6):
    s = int(size)
    while s >= min_size:
        f = font(path, s)
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        s -= 1
    # fallback: return smallest
    f = font(path, min_size)
    return f, wrap(draw, text, f, max_w)


def rounded(im, r):
    # im: RGBA
    w,h = im.size
    mask = Image.new('L', (w,h), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0,0,w,h], r, fill=255)
    out = im.copy()
    out.putalpha(mask)
    return out


def cover(path, w, h):
    try:
        im = Image.open(path).convert('RGBA')
    except Exception:
        im = Image.new('RGBA', (w,h), (70,80,96,255))
        return im
    iw, ih = im.size
    scale = max(w/iw, h/ih)
    nw = int(iw*scale)
    nh = int(ih*scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - w)//2
    top = (nh - h)//2
    im = im.crop((left, top, left+w, top+h))
    return im


def bottom_shade(im, frac=0.45, alpha=225):
    w,h = im.size
    shade = Image.new('RGBA', (w,h), (0,0,0,0))
    draw = ImageDraw.Draw(shade)
    grad_h = int(h * frac)
    for i in range(grad_h):
        a = int(alpha * (i / grad_h))
        y = h - grad_h + i
        draw.line([(0,y),(w,y)], fill=(0,0,0,a))
    return Image.alpha_composite(im.convert('RGBA'), shade)


def header(d):
    # d: ImageDraw.Draw on main canvas
    # 1. top 0..6 orange bar
    d.rectangle([0,0,W,6], fill=ORANGE)
    # kicker centered 11px bold orange at y=14
    kf = font(F_SANS_B, 11)
    w_k = d.textbbox((0,0), KICKER, font=kf)[2]
    d.text(((W - w_k)/2, 14), KICKER, font=kf, fill=ORANGE)
    # left VOL
    lvf = font(F_SANS_B, 8)
    d.text((18,16), 'VOL. 1 · NO. 7', font=lvf, fill=DIM)
    # right 13 SCENES
    rv_text = '13 SCENES · 28 HEADLINES'
    rw = d.textbbox((0,0), rv_text, font=lvf)[2]
    d.text((W - 18 - rw, 16), rv_text, font=lvf, fill=DIM)
    # DATE centered 45px serif bold y=27
    df = font(F_SERIF_B, 45)
    dw = d.textbbox((0,0), DATE, font=df)[2]
    d.text(((W - dw)/2, 27), DATE, font=df, fill=WHITE)
    # SUBTITLE 11px grey centered y=82
    sf = font(F_SANS, 11)
    sw = d.textbbox((0,0), SUBTITLE, font=sf)[2]
    d.text(((W - sw)/2, 82), SUBTITLE, font=sf, fill=GREY)
    # orange line y=99, rule line y=102 from x=18 to x=1006
    d.line([(18,99),(1006,99)], fill=ORANGE, width=1)
    d.line([(18,102),(1006,102)], fill=RULE, width=1)


def lead(d, canvas):
    # Draw lead image left
    img_w, img_h = 400, 194
    img_x, img_y = 18, 108
    img_path = os.path.join(ASSETS, LEAD['img'])
    im = cover(img_path, img_w, img_h)
    im = bottom_shade(im, frac=0.45, alpha=225)
    im = rounded(im, 10)
    canvas.paste(im, (img_x, img_y), im)
    # image title at left-bottom (28,280) with 11px bold white
    itf = font(F_SANS_B, 11)
    d.text((28, 280), LEAD['img_title'], font=itf, fill=WHITE)
    # Right text area x=434..1006
    tx = 434
    # label at y=108 11px bold orange
    labf = font(F_SANS_B, 11)
    d.text((tx,108), LEAD['label'], font=labf, fill=ORANGE)
    # title 27px serif bold white, max 2 lines, line-height 1.06
    title_f, title_lines = fit_wrap(d, LEAD['title'], F_SERIF_B, 27, max_w=1006 - tx, max_lines=2)
    ty = 124
    lh = int(27 * 1.06)
    for i, line in enumerate(title_lines):
        d.text((tx, ty + i*lh), line, font=title_f, fill=WHITE)
    # body 10px GREY max 6 lines line spacing 12 starting after title area
    body_top = ty + len(title_lines)*lh + 6
    body_f = font(F_SANS, 10)
    body_f, body_lines = fit_wrap(d, LEAD['body'], F_SANS, 10, max_w=1006 - tx, max_lines=6)
    for i, line in enumerate(body_lines[:6]):
        d.text((tx, body_top + i*12), line, font=body_f, fill=GREY)
    # orange vertical bar at x=443, y=258 height 40 width 3
    d.rectangle([443,258,443+3,258+40], fill=ORANGE)
    # facts to the right x=443+6=449? spec: right x=443 起 3 条要点 each '· ' + text, 8.4px bold white, line spacing 14
    facts_x = 443 + 6
    facts_y = 258
    fact_f = font(F_SANS_B, 8)
    for i, ftext in enumerate(LEAD['facts']):
        d.text((facts_x, facts_y + i*14), '· ' + ftext, font=fact_f, fill=WHITE)


if __name__ == '__main__':
    # Simple syntax check drawing header and lead (not saving per instructions)
    im = Image.new('RGBA', (W,H), BG)
    d = ImageDraw.Draw(im)
    header(d)
    lead(d, im)
    # save for manual inspection if desired
    # im.convert('RGB').save(OUT)
    pass


def card(canvas, d, x, y, w, h, panel):
    # panel: (label, title, body, img)
    label, title, body, img = panel
    # top image w x 100 at (x,y)
    img_path = os.path.join(ASSETS, img)
    im = cover(img_path, w, 100)
    im = bottom_shade(im, frac=0.35, alpha=200)
    im = rounded(im, 8)
    canvas.paste(im, (x, y), im)
    # label at y+103 8px bold orange
    lf = font(F_SANS_B, 8)
    d.text((x, y+103), label, font=lf, fill=ORANGE)
    # title 13.5px serif bold white max 2 lines lh 14 starting y+113
    title_f, title_lines = fit_wrap(d, title, F_SERIF_B, 13.5, max_w=w, max_lines=2)
    ty = y + 113
    for i, line in enumerate(title_lines):
        d.text((x, ty + i*14), line, font=title_f, fill=WHITE)
    # body after title, 8.5px GREY max 3 lines lh 9.5
    bf, body_lines = fit_wrap(d, body, F_SANS, 8.5, max_w=w, max_lines=3)
    by = ty + len(title_lines)*14 + 4
    for i, line in enumerate(body_lines[:3]):
        d.text((x, by + i*9.5), line, font=bf, fill=GREY)
    # bottom rule at y+h from x to x+w-14
    d.line([(x, y+h), (x + w - 14, y+h)], fill=RULE, width=1)


def compose():
    canvas = Image.new('RGBA', (W, H), BG)
    d = ImageDraw.Draw(canvas)
    header(d)
    lead(d, canvas)
    # card grid 4 cols
    cols = 4
    card_w = 238
    col_gap = 11
    left = 18
    rows = 3
    card_h = 176
    row_gap = 8
    start_y = 310
    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= len(PANELS):
                break
            px = left + c * (card_w + col_gap)
            py = start_y + r * (card_h + row_gap)
            card(canvas, d, px, py, card_w, card_h, PANELS[idx])
            idx += 1
    # numbers bar rounded rect (18,860)-(1006,900) fill (5,13,26,235) border RULE
    nx0, ny0, nx1, ny1 = 18, 860, 1006, 900
    nr = Image.new('RGBA', (W, H), (0,0,0,0))
    nd = ImageDraw.Draw(nr)
    nd.rounded_rectangle([nx0, ny0, nx1, ny1], 6, fill=(5,13,26,235), outline=RULE)
    canvas = Image.alpha_composite(canvas.convert('RGBA'), nr)
    d = ImageDraw.Draw(canvas)
    # BY THE NUMBERS
    byf = font(F_SANS_B, 10)
    d.text((nx0 + 12, 874), 'BY THE NUMBERS', font=byf, fill=ORANGE)
    # STATS to the right of it with 10px space, 9px bold white, shrink if needed
    stats_start_x = nx0 + 12 + tw(d, 'BY THE NUMBERS', byf) + 10
    s_size = 9
    sf = font(F_SANS_B, s_size)
    max_w = nx1 - stats_start_x - 12
    while tw(d, STATS, sf) > max_w and s_size > 6:
        s_size -= 1
        sf = font(F_SANS_B, s_size)
    d.text((stats_start_x, 874), STATS, font=sf, fill=WHITE)
    # ALSO TODAY y=908 10px bold orange
    d.text((18, 908), 'ALSO TODAY', font=font(F_SANS_B, 10), fill=ORANGE)
    # rule line from after label to x=1006 at y ~ 913? spec says label right side draw RULE to x=1006
    label_w = tw(d, 'ALSO TODAY', font(F_SANS_B, 10))
    d.line([(18 + label_w + 6, 913), (1006, 913)], fill=RULE, width=1)
    # 15 items in 3 cols x 5 rows starting y=923, col width (1024-36-20)/3, col gap 10, left 18
    start_items_y = 923
    cols2 = 3
    rows2 = 5
    col_gap2 = 10
    col_width = (1024 - 36 - 20) / 3
    item_f = font(F_SANS, 8.2)
    for i in range(15):
        col = i % cols2
        row = i // cols2
        ix = 18 + col * (col_width + col_gap2)
        iy = start_items_y + row * 13
        text = '· ' + ALSO[i]
        d.text((ix, iy), text, font=item_f, fill=GREY)
    # footer rule y=986 x=18..1006
    d.line([(18,986),(1006,986)], fill=RULE, width=1)
    # SOURCES centered y=991 7px DIM
    sf2 = font(F_SANS, 7)
    sw = tw(d, SOURCES, sf2)
    d.text(((W - sw)/2, 991), SOURCES, font=sf2, fill=DIM)
    # DATECHECK centered y=1003 7px ORANGE
    df2 = font(F_SANS, 7)
    dwc = tw(d, DATECHECK, df2)
    d.text(((W - dwc)/2, 1003), DATECHECK, font=df2, fill=ORANGE)
    # save
    canvas.convert('RGB').save(OUT, format='PNG', optimize=True)
    size = os.path.getsize(OUT)
    print('WROTE', OUT, size, canvas.size)


if __name__ == '__main__':
    compose()
