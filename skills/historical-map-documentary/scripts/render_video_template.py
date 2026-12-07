from pathlib import Path
from functools import lru_cache
import sys, json, math
root = Path('work')
sys.path.insert(0, str(root / 'vendor'))
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, str(root / 'mapv3'))
import tactical

W, H = 1920, 1080
INK = '#f5eedc'
MUTED = '#9ea6b2'
GOLD = '#f0d79e'
GOLD_BRIGHT = '#f5cb6e'
RED = '#d42e24'
BLUE = '#3a82d4'
BG = '#0f131c'
HEADER_BG = '#121620'
EDGE = '#323a48'
SANS = '/System/Library/Fonts/STHeiti Medium.ttc'
SONG = '/System/Library/Fonts/Supplemental/Songti.ttc'
LATIN = '/System/Library/Fonts/Supplemental/Georgia.ttf'
MONO = '/System/Library/Fonts/Menlo.ttc'

PUNCT_NO_START = set('、。，；：？！）》」』”’·—')
PUNCT_BREAK = set('。；！？，、：')


@lru_cache(None)
def font(size, family=SANS):
    return ImageFont.truetype(family, size)


def txt(d, xy, s, size=28, fill=INK, face=SANS, anchor='lt'):
    d.text(xy, s, font=font(size, face), fill=fill, anchor=anchor)


def wrap(d, text, width, size, face=SANS):
    f = font(size, face)
    result = []
    line = ''
    for ch in text:
        if line and d.textlength(line + ch, font=f) > width and ch not in PUNCT_NO_START:
            result.append(line)
            line = ''
        line += ch
    if line:
        result.append(line)
    if len(result) >= 2 and len(result[-1].rstrip('。，；：？！')) <= 2 and len(result[-2]) > 6:
        prev = result[-2]
        shift = 2
        if prev[-shift] in PUNCT_NO_START and len(prev) > 8:
            shift = 3
        cand_prev = prev[:-shift]
        cand_last = prev[-shift:] + result[-1]
        if d.textlength(cand_last, font=f) <= width:
            result[-2] = cand_prev
            result[-1] = cand_last
    return result


def wrap_balanced(d, text, width, size, face=SANS):
    f = font(size, face)
    if d.textlength(text, font=f) <= width:
        return [text]
    n = len(text)
    best = None
    best_score = 1e9
    for idx in range(max(3, n // 4), min(n - 3, (3 * n) // 4 + 1)):
        if text[idx] in PUNCT_NO_START:
            continue
        left, right = text[:idx], text[idx:]
        lw = d.textlength(left, font=f)
        rw = d.textlength(right, font=f)
        if lw <= width and rw <= width:
            diff = abs(lw - rw) / width
            punct_bonus = -0.35 if left[-1] in PUNCT_BREAK else 0.0
            score = diff + punct_bonus
            if score < best_score:
                best_score = score
                best = [left, right]
    if best is not None:
        return best
    return wrap(d, text, width, size, face)


def block(d, xy, s, width, size, fill=INK, spacing=1.38, face=SANS):
    x, y = xy
    for line in wrap(d, s, width, size, face):
        txt(d, (x, y), line, size, fill, face)
        y += round(size * spacing)
    return y


@lru_cache(None)
def _shadow_layer(w, h, radius, blur=14, alpha=130):
    pad = blur * 2
    sh = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((pad, pad, pad + w, pad + h), radius=radius, fill=(4, 6, 12, alpha))
    return sh.filter(ImageFilter.GaussianBlur(blur)), pad


def draw_panel(im, box, radius=10, fill=(15, 20, 30, 234), outline=(186, 158, 108, 145), width=2, shadow_alpha=125, shadow_blur=14):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sh, pad = _shadow_layer(w, h, radius, shadow_blur, shadow_alpha)
    base_rgba = im.convert('RGBA')
    base_rgba.alpha_composite(sh, (x0 - pad, y0 - pad + 5))
    panel = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=fill, outline=outline, width=width)
    base_rgba.alpha_composite(panel, (x0, y0))
    im.paste(base_rgba.convert('RGB'))


def draw_header(im, d, chapter, date, scene_idx):
    """Sleek 74px obsidian-navy header matching three-major-campaigns-video."""
    d.rectangle((0, 0, W, 74), fill=HEADER_BG)
    d.rounded_rectangle((36, 20, 43, 54), radius=2, fill=RED)
    txt(d, (58, 37), '中国抗日战争 · 南京保卫战', 28, GOLD, SONG, anchor='lm')
    d.line((454, 22, 454, 52), fill='#555e6e', width=2)
    txt(d, (476, 37), chapter, 22, '#ebe9e1', SANS, anchor='lm')
    # Right date pill
    d.rounded_rectangle((1580, 15, 1882, 59), radius=6, fill='#1c222e', outline='#9a8252', width=2)
    txt(d, (1731, 37), date, 22, GOLD, SANS, anchor='mm')
    # Bottom hairline + vivid crimson progress bar
    d.line((0, 73, W, 73), fill='#2c3442', width=2)
    prog_w = round(W * (scene_idx + 1) / len(scenes))
    d.rectangle((0, 71, prog_w, 75), fill=RED)


historic = {
    'wall': 'Aerial_shot_of_Nanking_city_wall_1930.jpg',
    'hospital': 'The_Central_Hospital_in_Nanjing_bombed_by_Japanese_warplane.JPG',
    'attack': 'Attacking_the_Gate_of_China02.jpg',
    'bridge': 'Destroyed_bridge_of_Nanking01.jpg',
    'captives': 'Chinese_captives_in_Nanking.jpg',
}
chapters = ['战前与布防', '合围与攻城', '撤退与沦陷', '占领与暴行', '安全区与见证', '审判与记忆']
lines = root.joinpath('scenes.txt').read_text().splitlines()
scenes = [line.split('|') for line in lines[::2]]

MAP_STAGES = {
    1: ['淞沪战场失利', '沪宁方向西进', '太湖南侧推进'],
    3: ['外围阵地', '近郊防御阵地', '南京城垣'],
    4: ['日军向南京推进', '句容与汤山方向', '日军逼近近郊阵地'],
    5: ['最后通牒', '日军发动总攻', '东、南多处同时受攻'],
    7: ['光华门遭反复攻击', '教导总队坚守紫金山', '城防联系受阻'],
    8: ['唐生智下令撤退', '守军涌向挹江门', '下关渡江受阻'],
    9: ['从挹江门至下关', '尝试渡江至浦口', '大量人员未能撤离'],
}

MAP_TAGLINES = {
    1: '淞沪撤退 · 日军两路西进逼近首都',
    3: '外围 · 近郊 · 城垣三级设防',
    4: '东、南多路推进 · 外围防线失守',
    5: '拒绝劝降 · 日军发起全线总攻',
    7: '城东激战 · 城防联系逐渐受阻',
    8: '夜间下令撤退 · 挹江门陷入混乱',
    9: '背水受阻 · 大量人员未能渡江',
}

LEGEND_ITEMS = {
    1: [('日军推进', RED, 'red_bar'), ('守军布防', BLUE, 'blue_bar'), ('沪宁铁路', '#e6dec8', 'rail'), ('交战点', RED, 'ring')],
    3: [('守军阵地', BLUE, 'blue_bar'), ('南京城墙', '#d6c294', 'wall'), ('要塞城门', '#d6c294', 'fort')],
    4: [('日军推进', RED, 'red_bar'), ('守军阵地', BLUE, 'blue_bar'), ('交战点', RED, 'ring')],
    8: [('守军撤离', BLUE, 'blue_bar'), ('南京城墙', '#d6c294', 'wall'), ('关键渡口', BLUE, 'ring')],
    9: [('守军撤离', BLUE, 'blue_bar'), ('南京城墙', '#d6c294', 'wall'), ('关键渡口', BLUE, 'ring')],
}
DEFAULT_LEGEND = [
    ('日军推进', RED, 'red_bar'),
    ('守军阵地', BLUE, 'blue_bar'),
    ('城墙', '#d6c294', 'wall'),
    ('激战点', RED, 'ring'),
]


def _draw_legend(im, i):
    """Compact bottom-left dark translucent legend pill matching three-major-campaigns-video."""
    items = LEGEND_ITEMS.get(i, DEFAULT_LEGEND)
    tmp_d = ImageDraw.Draw(im)
    f = font(17)
    widths = [32 + int(tmp_d.textlength(label, font=f)) for label, _, _ in items]
    gap = 22
    pad_x = 18
    total_w = pad_x * 2 + sum(widths) + gap * (len(items) - 1)
    y0, y1 = 886, 926
    box = (34, y0, 34 + total_w, y1)
    draw_panel(im, box, radius=7, fill=(14, 18, 26, 228), outline=(140, 125, 98, 120), width=1, shadow_alpha=95, shadow_blur=8)
    d = ImageDraw.Draw(im)
    x = 34 + pad_x
    cy = (y0 + y1) // 2
    for (label, color, kind), item_w in zip(items, widths):
        if kind in ('red_bar', 'blue_bar'):
            d.rounded_rectangle((x, cy - 4, x + 18, cy + 4), radius=2, fill=color)
        elif kind == 'rail':
            d.line((x, cy, x + 20, cy), fill='#2a221a', width=4)
            d.line((x + 2, cy, x + 8, cy), fill='#f6eeda', width=2)
            d.line((x + 12, cy, x + 18, cy), fill='#f6eeda', width=2)
        elif kind == 'wall':
            d.line((x, cy, x + 20, cy), fill='#6b5b44', width=6)
            d.line((x, cy, x + 20, cy), fill='#d6c294', width=2)
        elif kind == 'fort':
            d.rectangle((x + 4, cy - 5, x + 14, cy + 5), fill='#d6be8c', outline='#4a3e30', width=2)
        elif kind == 'ring':
            d.ellipse((x + 2, cy - 6, x + 14, cy + 6), outline=color, width=2)
            d.ellipse((x + 6, cy - 2, x + 10, cy + 2), fill=color)
        txt(d, (x + 25, cy), label, 17, '#ece6d8', SANS, anchor='lm')
        x += item_w + gap


def map_layout(scene, i, cue_index, progress):
    chapter, date, title, asset, caption, a, b = scene
    im = Image.new('RGB', (W, H), BG)
    map_img = tactical.make(i, progress)
    im.paste(map_img, (0, 74))

    # Bottom-left legend pill (reference style)
    _draw_legend(im, i)

    # Right HUD obsidian glass card (matching three-major-campaigns-video)
    card_box = (1410, 104, 1886, 882)
    draw_panel(im, card_box, radius=11, fill=(14, 19, 29, 235), outline=(186, 158, 108, 150), width=2, shadow_alpha=140, shadow_blur=18)

    d = ImageDraw.Draw(im)
    draw_header(im, d, chapter, date, i)

    # Vivid crimson 3px top accent bar inside HUD card
    d.rounded_rectangle((1412, 106, 1884, 110), radius=2, fill=RED)

    tx = 1438
    card_inner_w = 420
    # Chapter & Main Title in warm gold Songti Bold
    txt(d, (tx, 134), f'{chapter} · {date}', 19, '#b8c0cc')
    y = block(d, (tx, 168), title, card_inner_w, 38, GOLD, 1.18, SONG) + 14

    # Burgundy Tagline Pill (signature of three-major-campaigns-video)
    tagline = MAP_TAGLINES[i]
    d.rounded_rectangle((tx, y, 1858, y + 36), radius=6, fill='#4a1816', outline='#b86450', width=1)
    txt(d, ((tx + 1858) // 2, y + 18), tagline, 18, '#fae4be', SANS, anchor='mm')
    y += 54

    # Two concise key facts
    for idx_f, label in enumerate((a, b)):
        bar_col = RED if idx_f == 0 else BLUE
        d.rounded_rectangle((tx, y + 5, tx + 4, y + 25), radius=2, fill=bar_col)
        y = block(d, (tx + 15, y), label, card_inner_w - 15, 22, '#e6e8ec', 1.38) + 14

    y = max(y + 12, 468)
    active_stage = min(cue_index, 2)
    if i in (1, 5):
        active_stage = 2 if cue_index else int(progress > 0)

    # Phase / Stage cards matching 03_liaoshen.png / 05_huaihai.png / 06_pingjin.png
    for n, label in enumerate(MAP_STAGES[i]):
        curr = n == active_stage
        past = n < active_stage
        if curr:
            row_fill = '#591a16'
            row_edge = '#e8b964'
            dot_col = GOLD_BRIGHT
            txt_col = '#ffffff'
        elif past:
            row_fill = '#1b2230'
            row_edge = '#343e50'
            dot_col = RED
            txt_col = '#c5ccd6'
        else:
            row_fill = '#151b26'
            row_edge = '#283040'
            dot_col = '#4c5668'
            txt_col = '#6d7686'

        d.rounded_rectangle((tx, y, 1858, y + 60), radius=7, fill=row_fill, outline=row_edge, width=2 if curr else 1)
        d.ellipse((tx + 16, y + 24, tx + 26, y + 34), fill=dot_col)
        txt(d, (tx + 40, y + 30), label, 22, txt_col, SANS, anchor='lm')
        y += 74

    d.line((tx, 826, 1858, 826), fill='#2a3242', width=1)
    txt(d, (tx, 848), '战史示意 · 位置与路线经简化', 18, '#969eaa')
    return im


def base(s, i, step):
    chapter, date, title, asset, caption, a, b = s
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)

    if i == 0:
        # Full-bleed atmospheric dimmed title screen matching 01_title.png!
        photo = Image.open(root / 'wall.jpg').convert('RGB')
        photo = ImageOps.fit(photo, (W, H), centering=(.55, .48), method=Image.Resampling.LANCZOS)
        tint = Image.new('RGB', (W, H), '#0c1018')
        im = Image.blend(photo, tint, .72)
        d = ImageDraw.Draw(im)
        # Eyebrow above upper antique-gold rule
        txt(d, (960, 354), '历史地图纪实  ·  HISTORICAL DOCUMENTARY', 21, '#dfc287', SANS, anchor='mm')
        d.line((490, 384, 1430, 384), fill='#c4a66a', width=2)
        # Main centered Songti Bold title in warm parchment gold
        txt(d, (960, 476), '南京保卫战 · 与南京大屠杀', 82, '#f5e1b0', SONG, anchor='mm')
        txt(d, (960, 554), 'THE BATTLE OF NANKING  &  THE NANKING MASSACRE', 24, '#e6c98e', LATIN, anchor='mm')
        # Centered crimson accent bar
        d.rounded_rectangle((870, 594, 1050, 599), radius=2, fill=RED)
        txt(d, (960, 646), '1937.12  ·  战事、暴行、安全区与战后追责', 28, '#e8e4d8', SONG, anchor='mm')
        d.line((490, 704, 1430, 704), fill='#c4a66a', width=2)
        txt(d, (1860, 1034), '背景：南京城垣航拍 · 1930年  /  Wikimedia Commons', 19, '#9ba2ae', SANS, anchor='rt')
        return im

    draw_header(im, d, chapter, date, i)

    left_box = (54, 104, 1244, 898)
    right_box = (1276, 104, 1872, 898)
    draw_panel(im, left_box, radius=10, fill=(18, 23, 33, 255), outline=(62, 72, 90, 255), width=2, shadow_alpha=110, shadow_blur=14)
    draw_panel(im, right_box, radius=10, fill=(14, 19, 29, 255), outline=(186, 158, 108, 150), width=2, shadow_alpha=120, shadow_blur=14)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1278, 106, 1870, 110), radius=2, fill=RED)

    if asset == 'record':
        # Dramatic crimson-gold judicial summary matching 08_outro.png's grand summary box!
        txt(d, (106, 150), '战后司法档案 · 判决认定摘要', 24, GOLD)
        d.line((106, 194, 1192, 194), fill='#2c3546', width=2)
        if i == 20:
            # Crimson-gold highlight card
            d.rounded_rectangle((112, 268, 1186, 672), radius=12, fill='#591614', outline='#e4b868', width=2)
            txt(d, (649, 326), '南京审判战犯军事法庭 · 谷寿夫案判决认定', 25, '#f2d9a2', SANS, anchor='mm')
            txt(d, (649, 466), '逾 三 十 万', 124, GOLD_BRIGHT, SONG, anchor='mm')
            txt(d, (649, 594), '在日军集体屠杀与零散屠杀中遇难的中国军民人数', 28, '#f5eedc', SANS, anchor='mm')
        else:
            d.rounded_rectangle((112, 250, 1186, 444), radius=10, fill='#1b2232', outline='#8a7652', width=2)
            txt(d, (152, 300), '南京审判战犯军事法庭', 50, GOLD, SONG)
            txt(d, (152, 376), '谷寿夫案  ·  1947年3月10日宣判', 28, '#e89684')
            d.rounded_rectangle((112, 476, 1186, 670), radius=10, fill='#1b2232', outline='#8a7652', width=2)
            txt(d, (152, 526), '远东国际军事法庭', 50, GOLD, SONG)
            txt(d, (152, 602), '松井石根案  ·  认定南京暴行并判处死刑', 28, '#e89684')
        txt(d, (106, 836), '史料来源：中国国家档案局、南京市地方志办公室、联合国教科文组织', 21, MUTED)
    else:
        photo = Image.open(root / (asset + '.jpg')).convert('RGB')
        photo = ImageOps.contain(photo, (1130, 666), Image.Resampling.LANCZOS)
        px = 54 + (1190 - photo.width) // 2
        py = 126 + (666 - photo.height) // 2
        im.paste(photo, (px, py))
        d.rectangle((px - 1, py - 1, px + photo.width, py + photo.height), outline='#4e596c', width=2)
        d.line((90, 810, 1208, 810), fill='#2c3546', width=2)
        txt(d, (92, 826), caption, 22, '#f2ecdf')
        source = 'Wikimedia Commons · 历史照片' if asset in historic else '耶鲁大学神学院图书馆 · YDS-RG008-265-0002-' + asset
        if asset == 'judgment':
            source = '中国第二历史档案馆藏 · 国家档案局公布'
        txt(d, (92, 860), source, 18, MUTED)

    x = 1316
    txt(d, (x, 144), f'{chapter} · {date}', 21, '#b8c0cc')
    d.line((x, 184, 1834, 184), fill='#2c3546', width=2)
    y = block(d, (x, 218), title, 516, 48, GOLD, 1.22, SONG) + 34
    for idx_f, line in enumerate((a, b)):
        d.rounded_rectangle((x, y + 6, x + 5, y + 30), radius=2, fill=RED if idx_f == 0 else BLUE)
        y = block(d, (x + 20, y), line, 494, 26, '#edf0f4', 1.40) + 26

    d.line((x, 766, 1834, 766), fill='#2c3546', width=2)
    for j, name in enumerate(chapters):
        xx = x + j * 87
        d.rounded_rectangle((xx, 792, xx + 72, 798), radius=2, fill=RED if chapter == name else '#2d3646')
    ch_idx = chapters.index(chapter)
    txt(d, (x, 828), ' / '.join(chapters[max(0, ch_idx - 1):ch_idx + 2]), 21, MUTED)
    return im


def signoff():
    im = Image.new('RGB', (W, H), BG)
    draw_panel(im, (72, 86, 1848, 994), radius=12, fill=(14, 19, 29, 255), outline=(186, 158, 108, 150), width=2, shadow_alpha=140, shadow_blur=18)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((74, 88, 1846, 92), radius=2, fill=RED)
    d.rounded_rectangle((140, 170, 228, 175), radius=2, fill=RED)
    txt(d, (140, 216), '史料与影像出处', 82, GOLD, SONG)
    for y, title, desc in [
        (408, '战事经过', '抗日战争纪念网 · 《一九三七年南京保卫战》'),
        (504, '历史照片', '耶鲁大学神学院图书馆 · 南京大屠杀档案项目；Wikimedia Commons'),
        (600, '调查审判', '中国国家档案局、南京市地方志办公室、联合国教科文组织'),
    ]:
        d.line((142, y - 26, 1778, y - 26), fill='#2c3546', width=2)
        txt(d, (144, y), title, 26, GOLD)
        txt(d, (358, y), desc, 27, INK)
    d.line((142, 694, 1778, 694), fill='#2c3546', width=2)
    txt(d, (144, 806), '逐图出处与完整旁白见随片说明文档', 23, MUTED)
    txt(d, (1778, 892), '铭记历史 · 南京 1937', 25, GOLD, SONG, anchor='rt')
    return im


def draw_subtitle(picture, caption):
    """Sleek compact translucent obsidian subtitle pill matching three-major-campaigns-video."""
    sub_box = (220, 944, 1700, 1044)
    draw_panel(picture, sub_box, radius=12, fill=(12, 16, 24, 232), outline=(186, 168, 134, 115), width=2, shadow_alpha=140, shadow_blur=14)
    draw = ImageDraw.Draw(picture)
    caption_lines = wrap_balanced(draw, caption, 1390, 32)
    line_h = 42
    total_h = len(caption_lines) * line_h
    y = 994 - total_h // 2 + 4
    for line in caption_lines:
        txt(draw, (960, y), line, 32, '#fbf7ec', SANS, anchor='mt')
        y += line_h
    return caption_lines


if '--map-preview' in sys.argv:
    sample_captions = {
        1: '八月，淞沪会战爆发。十一月，中国军队从上海撤退。日军沿长江南岸及太湖以南等方向向西推进。',
        3: '守军依托外围和近郊阵地、山地与城垣防守。南京背靠长江，靠江的一侧也关系到部队能否有序撤离。',
        4: '随后，从句容、汤山方向逼近的日军压向城东，从溧水等方向而来的日军压向城南。',
        5: '九日，日军发出劝降通牒。南京守军没有接受。十日，日军开始总攻，多个方向同时发生激战。',
        7: '同时，日军多次进攻光华门。守军在城门和城墙一线反击。紫金山一带也在激战。',
        8: '十二日傍晚，唐生智下达撤退命令。夜间通信和指挥已很困难，许多人涌向挹江门和下关。',
        9: '从下关到浦口，中间隔着长江。有人等不到渡船，试图借助木板等漂浮物过江。',
    }
    for i in MAP_STAGES:
        im = map_layout(scenes[i], i, 1 if i in (4, 8, 9) else 0, 1)
        draw_subtitle(im, sample_captions[i])
        im.thumbnail((1280, 720), Image.Resampling.LANCZOS)
        im.save(root / 'mapv3' / f'panel-{i}.jpg', quality=92)
    raise SystemExit

if '--preview' in sys.argv:
    for i in [0, 11, 20]:
        b = base(scenes[i], i, 1)
        if i > 0:
            draw_subtitle(b, '据南京审判战犯军事法庭在谷寿夫案中的认定，在集体和零散屠杀中遇难的中国军民超过三十万。' if i == 20 else '这张照片记录了十二月十六日被日军拘押的中国俘虏。战后的调查和审判留下了多处集体杀害的记录。')
        b.thumbnail((1280, 720), Image.Resampling.LANCZOS)
        b.save(root / f'preview-{i}.jpg', quality=92)
    raise SystemExit

master = json.loads(root.joinpath('neural/timeline.json').read_text())
staged = root / 'mapv3/delivery'
staged.mkdir(exist_ok=True)
voices = [[] for s in scenes]
for cue in master['segments']:
    i = int(cue['id'].split('-')[0])
    voices[i].append(cue)
total_frames = math.ceil(master['totalDuration'] * 24)
all_cues = master['segments']
end_frames = {
    cue['id']: (int(all_cues[j + 1]['start'] * 24) if j + 1 < len(all_cues) else math.ceil(cue['end'] * 24) + 10)
    for j, cue in enumerate(all_cues)
}
fps = 24
visuals = ['ffconcat version 1.0']
cursor = 0
cues = []
chapters_at = []


def stamp(seconds, sub=False):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}' if sub else f'{h:02}:{m:02}:{s:02}'


tmp = root / 'mapv3/frames'
tmp.mkdir(exist_ok=True)
for i, (scene, group) in enumerate(zip(scenes, voices)):
    if not i or scene[0] != scenes[i - 1][0]:
        chapters_at.append((cursor, scene[0]))
    for j, cue in enumerate(group):
        caption = cue['caption']
        if cursor == 0:
            title_im = base(scene, i, j)
            title_im.save(tmp / 'title-neural.jpg', quality=95, subsampling=0)
            hold = int(cue['start'] * fps)
            visuals.extend(["file 'frames/title-neural.jpg'", 'option framerate 24', f'duration {hold / fps:.9f}'])
            cursor = hold
        end = end_frames[cue['id']]
        animation_cue = {1: 0, 4: 1, 5: 0, 7: 0, 8: 1, 9: 1}.get(i, -1)
        delay = {1: 100, 5: 103}.get(i, 0) if j == animation_cue else 0
        motion = min(90, end - cursor - delay - 2) if j == animation_cue else 0
        motion = max(0, motion - motion % 2)
        steps = motion // 2
        for frame in range(-int(delay > 0), steps + 1):
            progress = max(0, frame) / steps if steps else int(j >= animation_cue)
            picture = map_layout(scene, i, j, progress) if i in MAP_STAGES else base(scene, i, j)
            caption_lines = draw_subtitle(picture, caption)
            filename = f"map-{cue['id']}-{frame:02}.jpg"
            picture.save(tmp / filename, quality=91, subsampling=0)
            frame_duration = delay if frame < 0 else 2 if frame < steps else end - cursor - motion - delay
            visuals.extend([f"file 'frames/{filename}'", 'option framerate 24', f'duration {frame_duration / fps:.9f}'])
        cues.append((cue['start'], cue['end'], '\n'.join(caption_lines)))
        cursor = end

signoff().save(tmp / 'credits-neural.jpg', quality=95, subsampling=0)
visuals.extend([
    "file 'frames/credits-neural.jpg'",
    'option framerate 24',
    f'duration {(total_frames - cursor) / fps:.9f}',
    "file 'frames/credits-neural.jpg'",
    'option framerate 24',
])
cursor = total_frames
root.joinpath('mapv3/video.ffconcat').write_text('\n'.join(visuals) + '\n')
(staged / '南京保卫战.srt').write_text(
    '\n\n'.join(f'{i}\n{stamp(a, True)} --> {stamp(b, True)}\n{c}' for i, (a, b, c) in enumerate(cues, 1)) + '\n',
    encoding='utf-8-sig',
)
metadata = [';FFMETADATA1', 'title=南京保卫战与南京大屠杀', 'language=zho']
for i, (start, title) in enumerate(chapters_at):
    end = chapters_at[i + 1][0] if i + 1 < len(chapters_at) else cursor
    metadata.extend(['[CHAPTER]', 'TIMEBASE=1/24', f'START={start}', f'END={end}', f'title={title}'])
root.joinpath('mapv3/chapters.txt').write_text('\n'.join(metadata) + '\n')

refs = [
    ('南京保卫战经过', 'https://www.krzzjn.com/show-349-79904.html'),
    ('国家档案局：谷寿夫案判决书', 'https://www.saac.gov.cn/daj/njdtxdlj6/202006/30d7bb7032d049f7852248c7d9ed977c.shtml'),
    ('南京大学档案馆：揭露暴行、正义审判', 'https://historymuseum.nju.edu.cn/info/1201/70991.htm'),
    ('南京大屠杀与谷寿夫案判决', 'https://dsb.nanjing.gov.cn/xxcb/201311/t20131105_2084215.html'),
    ('夏淑琴案与南京暴行背景', 'https://www.court.gov.cn/zixun/xiangqing/474221.html'),
    ('中国国家档案局：《南京大屠杀档案》入选世界记忆名录', 'https://www.saac.gov.cn/daj/yaow/201510/ef5d83dad24045028fa809d43190fc33.shtml'),
    ('联合国教科文组织：南京大屠杀档案', 'https://www.unesco.org/en/memory-world/documents-nanjing-massacre'),
    ('世界记忆名录申报表与档案内容', 'https://media.unesco.org/sites/default/files/webform/mow001/china_nanjing_en.pdf'),
    ('耶鲁大学图书馆：南京大屠杀照片与影片目录', 'https://adhoc.yalepages.org/Collections/Nanking/Photographs.html'),
    ('耶鲁大学：约翰·马吉留存影片', 'https://news.yale.edu/2016/01/22/donated-film-reels-contain-footage-nanking-massacre'),
]
doc = [
    '# 南京保卫战与南京大屠杀',
    '旁白采用原项目的 Edge TTS 音色 zh-CN-YunjianNeural，语速 -4%，音高 -2 Hz，并用原项目的 Python 音频脚本混音。',
    '## 章节',
    '\n'.join(f'- {stamp(pos / fps)}  {title}' for pos, title in chapters_at),
    '## 史实出处',
    '\n'.join(f'- [{label}]({url})' for label, url in refs),
    '## 地图出处',
    '底图沿用参考项目的羊皮纸地形渲染脚本，重新绘制长江下游与南京城防。历史城垣、阵地和箭头均为示意。',
    '- [南京附近战斗经过要图](https://commons.wikimedia.org/wiki/File:Battle_of_Nanking_1937.jpg)\n- [南京安全区历史舆图](https://www.nankingsafetyzone.com/nankingcitymap)\n- [1937 年南京—上海地区地图](https://www.geographicus.com/P/AntiqueMap/nanjingshanghai-fuchida-1937)',
    '## 照片出处',
    '采用档案原图。',
]
photos = []
for scene in scenes:
    asset, caption = scene[3:5]
    if asset in historic:
        photos.append(f'- {caption}。[Wikimedia Commons 文件页](https://commons.wikimedia.org/wiki/File:{historic[asset]})')
    elif asset == 'judgment':
        photos.append(f'- {caption}。[中国第二历史档案馆档案图片](https://www.saac.gov.cn/zt/2014-12/11/content_77682.htm)')
    elif asset.isdigit():
        key = 'YDS-RG008-265-0002-' + asset
        photos.append(f'- {caption}。[{key}](https://divinity-adhoc.library.yale.edu/Nanking/Images/{key}.jpg)')
doc.extend(['\n'.join(photos), '## 旁白'])
for scene, script in zip(scenes, lines[1::2]):
    doc.extend([f'### {scene[2]}', script])
(staged / '旁白与史料出处.md').write_text('\n\n'.join(doc) + '\n')
print('seconds', cursor / fps, 'cues', len(cues), 'images', len(photos), flush=True)
