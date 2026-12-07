from functools import lru_cache
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path('work/mapv3')
FONT = '/System/Library/Fonts/STHeiti Medium.ttc'
SONG = '/System/Library/Fonts/Supplemental/Songti.ttc'
LATIN = '/System/Library/Fonts/Supplemental/Georgia.ttf'

# Reference project (three-major-campaigns-video) palette
RED = '#cc2420'
RED_DARK = '#450e0c'
RED_LIGHT = '#ff8a6e'
RED_BADGE = (152, 22, 22, 238)
RED_BADGE_EDGE = (250, 208, 120, 232)

BLUE = '#2a66b4'
BLUE_DARK = '#112a4a'
BLUE_LIGHT = '#8ec8ff'
BLUE_BADGE = (26, 62, 108, 234)
BLUE_BADGE_EDGE = (140, 198, 255, 220)

INK_DARK = (32, 24, 18, 245)
PILL_BG = (246, 238, 220, 222)
WATER_TXT = '#f4ebd4'
WATER_STROKE = '#26495c'

# 2x supersampling directly onto 2560x1800 base maps
S = 2
OUT_W, OUT_H = 1920, 1006


@lru_cache(None)
def font(size, face=FONT):
    return ImageFont.truetype(face, int(round(size)))


def text(draw, xy, label, size, color=INK_DARK, face=FONT, anchor='lt', stroke=0, stroke_fill='#ece1c9'):
    draw.text(
        (xy[0] * S, xy[1] * S),
        label,
        font=font(size * S, face),
        fill=color,
        anchor=anchor,
        stroke_width=stroke * S,
        stroke_fill=stroke_fill,
    )


def catmull(points, closed=False):
    out = []
    if closed:
        n = len(points)
        for j in range(n):
            a = points[(j - 1) % n]
            b = points[j]
            c = points[(j + 1) % n]
            d = points[(j + 2) % n]
            for k in range(12):
                t = k / 12
                out.append(tuple(
                    0.5 * (
                        2 * v + (-u + w) * t
                        + (2 * u - 5 * v + 4 * w - z) * t * t
                        + (-u + 3 * v - 3 * w + z) * t * t * t
                    )
                    for u, v, w, z in zip(a, b, c, d)
                ))
        return out
    ext = [points[0], *points, points[-1]]
    for j in range(1, len(ext) - 2):
        a, b, c, d = ext[j - 1:j + 3]
        for k in range(14):
            t = k / 14
            out.append(tuple(
                0.5 * (
                    2 * v + (-u + w) * t
                    + (2 * u - 5 * v + 4 * w - z) * t * t
                    + (-u + 3 * v - 3 * w + z) * t * t * t
                )
                for u, v, w, z in zip(a, b, c, d)
            ))
    return [*out, points[-1]]


def clip(points, p):
    spans = [math.dist(a, b) for a, b in zip(points, points[1:])]
    target = sum(spans) * p
    out = [points[0]]
    for a, b, length in zip(points, points[1:], spans):
        if target < length:
            if target > 0:
                out.append(tuple(a0 + (b0 - a0) * target / length for a0, b0 in zip(a, b)))
            return out
        target -= length
        out.append(b)
    return out


def _sp(pts):
    return [(x * S, y * S) for x, y in pts]


def zone(draw, pts, fill_rgba, stroke_rgba, width=2.5, closed=True):
    smooth = catmull(pts, closed=closed)
    spts = _sp(smooth)
    if fill_rgba:
        draw.polygon(spts, fill=fill_rgba)
    if stroke_rgba and width > 0:
        if closed:
            spts = spts + [spts[0]]
        draw.line(spts, fill=stroke_rgba, width=int(round(width * S)), joint='curve')


def railway(draw, pts):
    """Classic cartographic alternating black/ivory track matching three-major-campaigns-video."""
    smooth = catmull(pts)
    spts = _sp(smooth)
    draw.line(spts, fill=(42, 34, 26, 232), width=int(4.4 * S), joint='curve')
    dash(draw, smooth, (246, 238, 218, 240), width=2.5, on=11, off=11)


def dash(draw, points, color, width=3, on=12, off=8):
    cursor = 0.0
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        if not length:
            continue
        dx = (b[0] - a[0]) / length
        dy = (b[1] - a[1]) / length
        t = 0.0
        while t < length:
            pos = cursor % (on + off)
            stop = min(length, t + (on - pos if pos < on else on + off - pos))
            if pos < on:
                draw.line(
                    ((a[0] + dx * t) * S, (a[1] + dy * t) * S, (a[0] + dx * stop) * S, (a[1] + dy * stop) * S),
                    fill=color,
                    width=int(round(width * S)),
                )
            cursor += stop - t
            if stop <= t:
                break
            t = stop


def route(draw, points, progress, color, width=10, dashed=False):
    pts = clip(catmull(points), progress)
    if len(pts) < 2:
        return
    is_red = color == RED
    light = RED_LIGHT if is_red else BLUE_LIGHT
    dark = RED_DARK if is_red else BLUE_DARK

    shadow_pts = [((x + 2.5) * S, (y + 3.5) * S) for x, y in pts]
    if dashed:
        dash(draw, [(x + 2, y + 3) for x, y in pts], (14, 16, 22, 65), width=width + 2, on=14, off=10)
        dash(draw, pts, dark, width=width + 4, on=14, off=10)
        dash(draw, pts, color, width=width, on=14, off=10)
        dash(draw, pts, light, width=2, on=14, off=10)
    else:
        draw.line(shadow_pts, fill=(14, 16, 22, 72), width=(width + 6) * S, joint='curve')
        spts = _sp(pts)
        draw.line(spts, fill=dark, width=(width + 4) * S, joint='curve')
        draw.line(spts, fill=color, width=width * S, joint='curve')
        draw.line(spts, fill=light, width=max(2, int(width * 0.24)) * S, joint='curve')

    x, y = pts[-1]
    a, b = pts[max(0, len(pts) - 5)]
    angle = math.atan2(y - b, x - a)

    def wing(mult, side, ox=0.0, oy=0.0):
        return (
            (x + ox - mult * math.cos(angle + side)) * S,
            (y + oy - mult * math.sin(angle + side)) * S,
        )

    tip = ((x + 10 * math.cos(angle)) * S, (y + 10 * math.sin(angle)) * S)
    tip_sh = ((x + 2.5 + 10 * math.cos(angle)) * S, (y + 3.5 + 10 * math.sin(angle)) * S)
    head_sh = [tip_sh, wing(25, .50, 2.5, 3.5), wing(12, 0, 2.5, 3.5), wing(25, -.50, 2.5, 3.5)]
    draw.polygon(head_sh, fill=(14, 16, 22, 82))

    head = [tip, wing(25, .50), wing(12, 0), wing(25, -.50)]
    draw.polygon(head, fill=color, outline=dark, width=2 * S)


def badge(draw, xy, title, subtitle, is_red=True):
    """Rich burgundy/cobalt callout badge with gold/sky border matching three-major-campaigns-video."""
    x, y = xy
    f1 = font(18 * S)
    f2 = font(13 * S)
    w1 = draw.textlength(title, font=f1) / S
    w2 = (draw.textlength(subtitle, font=f2) / S) if subtitle else 0
    w = int(max(w1, w2)) + 26
    h = 48 if subtitle else 32
    bg = RED_BADGE if is_red else BLUE_BADGE
    edge = RED_BADGE_EDGE if is_red else BLUE_BADGE_EDGE

    draw.rounded_rectangle(
        ((x + 2) * S, (y + 3) * S, (x + w + 2) * S, (y + h + 3) * S),
        radius=7 * S,
        fill=(10, 12, 18, 95),
    )
    draw.rounded_rectangle(
        (x * S, y * S, (x + w) * S, (y + h) * S),
        radius=7 * S,
        fill=bg,
        outline=edge,
        width=int(1.6 * S),
    )
    if subtitle:
        draw.text(((x + w / 2) * S, (y + 15) * S), title, font=f1, fill='#fff8e4', anchor='mm')
        draw.text(((x + w / 2) * S, (y + 35) * S), subtitle, font=f2, fill='#f6e0ae' if is_red else '#cde6ff', anchor='mm')
    else:
        draw.text(((x + w / 2) * S, (y + h / 2) * S), title, font=f1, fill='#fff8e4', anchor='mm')


def city_marker(draw, point, name, dx=12, dy=-12, faction='neutral', major=False, pulse=False, progress=1, anchor=None):
    """Draw city marker with dark shadow halo, faction ring, concentric battle pulse, and frosted parchment label pill."""
    x, y = point
    if pulse:
        # Expanding concentric battle rings like drawBattlePulse
        for k in range(2):
            phase = (progress * 0.85 + k * 0.5) % 1.0
            pr = 12 + phase * 22
            pa = int((1 - phase) * 165)
            pcol = (226, 48, 42, pa) if faction != 'blue' else (62, 130, 214, pa)
            draw.ellipse(
                ((x - pr) * S, (y - pr) * S, (x + pr) * S, (y + pr) * S),
                outline=pcol,
                width=int(max(1.5, 2.8 * (1 - phase * 0.4)) * S),
            )
        # Soft inner red/blue glow disc
        gcol = (212, 34, 34, 42) if faction != 'blue' else (42, 102, 180, 42)
        draw.ellipse(((x - 16) * S, (y - 16) * S, (x + 16) * S, (y + 16) * S), fill=gcol)

    r = 8.0 if major else (6.2 if faction != 'neutral' else 4.8)
    # Outer dark shadow halo
    draw.ellipse(((x - r - 2.2) * S, (y - r - 2.2) * S, (x + r + 2.2) * S, (y + r + 2.2) * S), fill=(15, 18, 22, 140))

    if faction == 'red':
        fill_c, ring_c = (212, 34, 34, 250), (255, 222, 132, 245)
    elif faction == 'blue':
        fill_c, ring_c = (42, 102, 180, 250), (226, 240, 255, 245)
    else:
        fill_c, ring_c = (242, 234, 214, 245), (45, 38, 30, 232)

    draw.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=fill_c, outline=ring_c, width=int((2.4 if major else 1.8) * S))
    if major or pulse:
        draw.ellipse(((x - 2.4) * S, (y - 2.4) * S, (x + 2.4) * S, (y + 2.4) * S), fill=(255, 248, 225, 245))

    # Frosted parchment pill behind label (signature look of three-major-campaigns-video)
    if anchor is None:
        anchor = 'lt' if dx >= 0 else 'rt'
    fsize = 24 if major else 19
    face = SONG if major else FONT
    f = font(fsize * S, face)
    tw = draw.textlength(name, font=f) / S
    th = fsize * 1.15
    tx, ty = x + dx, y + dy
    pad_x, pad_y = 7, 3

    if anchor == 'rt':
        rx0, rx1 = tx - tw - pad_x, tx + pad_x
        ry0, ry1 = ty - pad_y, ty + th + pad_y
    elif anchor == 'mt':
        rx0, rx1 = tx - tw / 2 - pad_x, tx + tw / 2 + pad_x
        ry0, ry1 = ty - pad_y, ty + th + pad_y
    else:
        rx0, rx1 = tx - pad_x, tx + tw + pad_x
        ry0, ry1 = ty - pad_y, ty + th + pad_y

    draw.rounded_rectangle(
        (rx0 * S, ry0 * S, rx1 * S, ry1 * S),
        radius=4.5 * S,
        fill=PILL_BG,
        outline=(180, 165, 138, 120),
        width=S,
    )
    draw.text(
        ((rx0 + rx1) / 2 * S, (ry0 + ry1) / 2 * S),
        name,
        font=f,
        fill=INK_DARK,
        anchor='mm',
    )


def compass_rose(draw, cx, cy):
    r = 21
    draw.ellipse(
        ((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S),
        fill=(242, 234, 214, 185),
        outline='#5c4f3a',
        width=int(1.5 * S),
    )
    for deg in (0, 90, 180, 270):
        rad = math.radians(deg)
        draw.line(
            ((cx + (r - 5) * math.cos(rad)) * S, (cy + (r - 5) * math.sin(rad)) * S,
             (cx + (r + 2) * math.cos(rad)) * S, (cy + (r + 2) * math.sin(rad)) * S),
            fill='#5c4f3a',
            width=int(1.4 * S),
        )
    top = (cx * S, (cy - 16) * S)
    bot = (cx * S, (cy + 13) * S)
    left = ((cx - 5.5) * S, (cy + 2) * S)
    right = ((cx + 5.5) * S, (cy + 2) * S)
    draw.polygon([top, left, (cx * S, (cy + 2) * S)], fill='#3d3426')
    draw.polygon([top, right, (cx * S, (cy + 2) * S)], fill='#8c7958')
    draw.polygon([bot, left, right], fill='#b8a580', outline='#4c402e', width=S)
    text(draw, (cx, cy - 32), '北', 15, '#3d3426', SONG, anchor='mm', stroke=2, stroke_fill='#f0e6ce')


def from_campaign(x, y):
    return (round((x - 175) * 1.62), round((y - 30) * 1.43))


@lru_cache(None)
def backing_4k(name):
    return Image.open(ROOT / name / 'base_map_4k.png').convert('RGB')


@lru_cache(None)
def vignette_overlay():
    """Subtle documentary edge vignette matching three-major-campaigns-video's atmospheric framing."""
    ov = Image.new('RGBA', (OUT_W, OUT_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for x in range(1340, OUT_W):
        t = (x - 1340) / (OUT_W - 1340)
        d.line((x, 0, x, OUT_H), fill=(12, 16, 24, int(92 * (t ** 1.35))))
    for y in range(810, OUT_H):
        t = (y - 810) / (OUT_H - 810)
        d.line((0, y, OUT_W, y), fill=(10, 14, 22, int(95 * (t ** 1.4))))
    for y in range(0, 60):
        t = 1 - y / 60
        d.line((0, y, OUT_W, y), fill=(10, 14, 22, int(45 * (t ** 1.6))))
    return ov


region = {
    '南京': (210, 348), '镇江': (447, 269), '丹阳': (511, 331), '常州': (632, 376), '无锡': (757, 434),
    '苏州': (900, 476), '昆山': (1028, 481), '上海': (1176, 466), '句容': (362, 367), '溧水': (286, 456),
    '溧阳': (493, 518), '宜兴': (634, 549), '吴兴': (768, 667), '广德': (490, 674),
}

outer = {s: from_campaign(x, y) for s, x, y in [
    ('南京', 425, 274), ('浦口', 310, 152), ('下关', 385, 188), ('汤山', 765, 253), ('句容', 866, 408),
    ('淳化', 617, 386), ('秣陵关', 483, 555), ('雨花台', 433, 338), ('紫金山', 520, 232), ('龙潭', 754, 110), ('乌龙山', 550, 118),
]}

city = {
    '浦口': (196, 277), '下关': (312, 360), '挹江门': (374, 388), '中华门': (575, 738),
    '雨花台': (593, 799), '光华门': (731, 653), '中山门': (781, 543), '太平门': (747, 462),
    '紫金山': (914, 380), '幕府山': (555, 186),
}

wall = [
    (374, 388), (370, 354), (394, 323), (422, 307), (461, 321), (496, 354), (557, 323), (609, 331),
    (614, 392), (604, 437), (630, 467), (682, 479), (727, 449), (747, 462), (735, 494), (772, 511),
    (781, 543), (782, 589), (757, 620), (731, 653), (692, 662), (682, 702), (659, 754), (621, 759),
    (589, 743), (575, 738), (524, 747), (483, 735), (471, 707), (485, 662), (460, 627), (415, 600),
    (390, 557), (373, 516), (365, 473), (354, 442), (374, 388),
]
forts = {'中华门', '光华门', '中山门', '太平门', '挹江门'}


def _compose_fullbleed(map_4k, y_shift):
    scale = 1.095
    mw = round(1280 * scale)  # 1402
    mh = round(900 * scale)   # 986
    resized = map_4k.resize((mw, mh), Image.Resampling.LANCZOS)

    canvas = Image.new('RGB', (OUT_W, OUT_H), '#d7c8ab')
    canvas.paste(resized, (0, y_shift))

    bottom_y = y_shift + mh
    if bottom_y < OUT_H:
        strip = resized.crop((0, mh - 24, mw, mh)).resize((mw, OUT_H - bottom_y), Image.Resampling.BILINEAR)
        canvas.paste(strip, (0, bottom_y))

    right_strip = canvas.crop((mw - 24, 0, mw, OUT_H)).resize((OUT_W - mw, OUT_H), Image.Resampling.BILINEAR)
    canvas.paste(right_strip, (mw, 0))

    canvas_rgba = canvas.convert('RGBA')
    canvas_rgba.alpha_composite(vignette_overlay())
    return canvas_rgba.convert('RGB')


def make(scene, progress):
    kind = 'region' if scene == 1 else 'outer' if scene == 4 else 'city'
    im = backing_4k(kind).copy()
    draw = ImageDraw.Draw(im, 'RGBA')

    dashed_paths = []
    if kind == 'region':
        # Subtle translucent control zones (Japanese eastern front vs Nanjing defense sector)
        zone(draw, [(1060, 385), (1235, 395), (1250, 575), (1055, 605), (975, 515)],
             (204, 36, 32, 34), (204, 36, 32, 115), width=2.2)
        zone(draw, [(145, 315), (275, 295), (345, 370), (290, 475), (165, 430)],
             (42, 102, 180, 34), (42, 102, 180, 125), width=2.2)

        # Classic cartographic black/white railway
        railway(draw, [region[k] for k in ['南京', '镇江', '丹阳', '常州', '无锡', '苏州', '昆山', '上海']])

        text(draw, (766, 548), '太 湖', 28, WATER_TXT, SONG, anchor='mm', stroke=2, stroke_fill=WATER_STROKE)
        text(draw, (686, 314), '沪宁铁路', 17, '#3f3526', FONT, anchor='mm', stroke=2, stroke_fill='#f0e6ce')

        paths = [
            [(1176, 468), (1048, 462), (910, 456), (774, 412), (638, 358), (520, 310), (445, 290), (370, 322), (228, 343)],
            [(1131, 548), (992, 613), (877, 631), (768, 686), (618, 704), (492, 655), (405, 553), (298, 471), (227, 358)],
        ]
        labels = region
        factions = {'上海': 'red', '南京': 'blue'}
        pulses = {'上海', '南京'}
        route_labels = [
            ((838, 354), '经沪宁方向推进', '沿沪宁铁路西进', True),
            ((668, 720), '经太湖南侧推进', '迂回包抄南京侧翼', True),
        ]
        y_shift = -22
        compass_pos = (1198, 86)

    elif kind == 'outer':
        labels = outer
        inner = [(389, 204), (444, 167), (499, 179), (549, 217), (556, 270), (542, 313), (511, 361), (476, 385), (429, 385), (387, 350), (373, 291)]
        outer_line = [(386, 368), (342, 409), (380, 479), (469, 496), (532, 478), (603, 436), (674, 378), (731, 318), (775, 239), (793, 172), (758, 109)]

        # Translucent blue Chinese defense zone inside inner perimeter
        zone(draw, [from_campaign(x, y) for x, y in inner],
             (42, 102, 180, 36), (42, 102, 180, 145), width=2.4)
        # Outer defense arc (bold dashed blue)
        outer_pts = catmull([from_campaign(x, y) for x, y in outer_line])
        dash(draw, outer_pts, (42, 102, 180, 215), width=4.2, on=14, off=9)

        paths = [[from_campaign(x, y) for x, y in q] for q in [
            [(936, 392), (894, 356), (860, 289), (799, 245), (724, 232), (660, 237), (600, 255), (491, 268)],
            [(897, 540), (826, 490), (735, 463), (650, 446), (599, 426), (548, 389), (469, 332)],
            [(572, 586), (528, 548), (469, 506), (424, 441), (414, 387), (429, 342)],
        ]]
        factions = {'南京': 'blue', '汤山': 'red', '句容': 'red', '淳化': 'red'}
        pulses = {'南京', '汤山', '句容', '淳化'}
        route_labels = [
            ((942, 412), '东面推进', '句容 · 汤山方向', True),
            ((634, 678), '南面推进', '逼近雨花台外围', True),
            ((432, 146), '中国守军阵地', '外围与近郊防线', False),
        ]
        y_shift = -36
        compass_pos = (1198, 100)

    else:
        # City wall with soft cobalt defense tint inside (or warm tint on retreat)
        wall_fill = (42, 102, 180, 30) if scene in (3, 5, 7) else (252, 239, 200, 72)
        draw.polygon(_sp(wall), fill=wall_fill)
        draw.line([((x + 2) * S, (y + 3) * S) for x, y in wall], fill=(22, 20, 16, 68), width=8 * S, joint='curve')
        draw.line(_sp(wall), fill='#4f4232', width=7 * S, joint='curve')
        draw.line(_sp(wall), fill='#d6c294', width=int(2.2 * S), joint='curve')

        text(draw, (528, 526), '南京城', 44, '#4e4130', SONG, anchor='mt', stroke=2, stroke_fill='#f2e7cf')
        text(draw, (528, 580), 'NANKING', 18, '#6e5e47', LATIN, anchor='mt', stroke=1, stroke_fill='#f2e7cf')
        text(draw, (682, 392), '玄武湖', 21, WATER_TXT, FONT, anchor='mm', stroke=2, stroke_fill=WATER_STROKE)

        labels = city
        if scene in (8, 9):
            factions = {'挹江门': 'blue', '下关': 'blue', '浦口': 'blue'}
            pulses = {'挹江门', '下关', '浦口'}
            paths = [[(512, 466), (446, 426), (374, 388), (322, 364)]]
            if scene == 9:
                dashed_paths = [[(300, 350), (264, 322), (232, 302), (206, 283)]]
            route_labels = [((66, 458), '撤往下关及浦口', '夜间渡江严重受阻' if scene == 9 else '守军涌向挹江门', False)]
        else:
            if scene == 5:
                factions = {'中华门': 'red', '雨花台': 'red', '光华门': 'red', '紫金山': 'red'}
                pulses = {'中华门', '雨花台', '光华门', '紫金山'}
            elif scene == 7:
                factions = {'光华门': 'red', '紫金山': 'red'}
                pulses = {'光华门', '紫金山'}
            else:
                factions = {'中华门': 'blue', '光华门': 'blue', '紫金山': 'blue', '挹江门': 'blue'}
                pulses = set()

            def_curves = [
                [(476, 779), (547, 786), (615, 771), (681, 738)],
                [(742, 671), (785, 638), (815, 599)],
                [(795, 456), (868, 459), (925, 474), (984, 456)],
            ]
            if scene == 3:
                def_curves.append([(452, 238), (528, 222), (618, 220)])
            for curve in def_curves:
                dash(draw, catmull(curve), (42, 102, 180, 220), width=4.2, on=13, off=8)

            paths = [] if scene == 3 else [
                [(1180, 567), (1046, 556), (942, 591), (826, 619), (740, 649)],
                [(1186, 397), (1090, 424), (989, 422), (950, 409), (922, 390)],
            ]
            if scene == 5:
                paths.append([(688, 828), (640, 812), (602, 799), (591, 786), (578, 750)])
            if paths:
                sub = '东、南多点同时发动总攻' if scene == 5 else '猛攻光华门与紫金山'
                route_labels = [((938, 494), '日军攻城方向', sub, True)]
            else:
                route_labels = [((856, 646), '中国守军防御阵地', '依托山地与城垣设防', False)]
        y_shift = -76
        compass_pos = (1198, 138)

    route_color = BLUE if scene in (8, 9) else RED
    if progress > 0:
        eased = progress * progress * (3 - 2 * progress)
        for k, path in enumerate(paths):
            ratio = min(1, max(0, (eased - k * 0.09) / (1 - k * 0.09)))
            route(draw, path, ratio, route_color)
        for k, dpath in enumerate(dashed_paths):
            ratio = min(1, max(0, (eased - 0.35) / 0.65))
            if ratio > 0:
                route(draw, dpath, ratio, route_color, width=8, dashed=True)

    if kind == 'region':
        offsets = {
            '上海': (-12, -46, 'rt'),
            '昆山': (0, 16, 'mt'),
            '苏州': (0, 16, 'mt'),
            '无锡': (-14, 14, 'rt'),
            '常州': (-14, 14, 'rt'),
            '丹阳': (-14, 14, 'rt'),
            '镇江': (0, -34, 'mt'),
            '句容': (14, 6, 'lt'),
            '南京': (-18, 16, 'rt'),
            '溧水': (14, -26, 'lt'),
            '溧阳': (14, -12, 'lt'),
            '宜兴': (-14, 8, 'rt'),
            '吴兴': (-14, -28, 'rt'),
            '广德': (-14, 12, 'rt'),
        }
    elif kind == 'outer':
        offsets = {
            '南京': (-18, 10, 'rt'),
            '浦口': (-14, -14, 'rt'),
            '下关': (-16, 12, 'rt'),
            '乌龙山': (-14, -28, 'rt'),
            '龙潭': (14, -12, 'lt'),
            '紫金山': (14, -28, 'lt'),
            '汤山': (16, -34, 'lt'),
            '句容': (-18, 14, 'rt'),
            '淳化': (18, -26, 'lt'),
            '雨花台': (-20, -10, 'rt'),
            '秣陵关': (-16, -6, 'rt'),
        }
    else:
        offsets = {
            '浦口': (-16, -26, 'rt'),
            '下关': (-18, 14, 'rt'),
            '挹江门': (18, -32, 'lt'),
            '太平门': (16, -24, 'lt'),
            '中山门': (16, -12, 'lt'),
            '光华门': (-18, -28, 'rt'),
            '中华门': (-18, -28, 'rt'),
            '雨花台': (-22, 0, 'rt'),
            '紫金山': (16, -38, 'lt'),
            '幕府山': (14, -14, 'lt'),
        }

    for label, pt in labels.items():
        if kind == 'city' and label in forts:
            x, y = pt
            draw.rectangle(
                ((x - 7) * S, (y - 7) * S, (x + 7) * S, (y + 7) * S),
                fill='#d6be8c',
                outline='#4a3e30',
                width=2 * S,
            )
        dx, dy, anch = offsets.get(label, (12, -20, 'lt'))
        city_marker(
            draw,
            pt,
            label,
            dx,
            dy,
            faction=factions.get(label, 'neutral'),
            major=label in ('南京', '上海'),
            pulse=label in pulses,
            progress=progress,
            anchor=anch,
        )

    for pt, s_title, s_sub, is_red in route_labels:
        if not paths or progress > 0.52:
            badge(draw, pt, s_title, s_sub, is_red=is_red)

    compass_rose(draw, *compass_pos)
    return _compose_fullbleed(im, y_shift)
