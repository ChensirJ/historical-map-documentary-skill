from pathlib import Path
import sys
root = Path('work')
sys.path.insert(0, str(root / 'vendor'))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, str(root / 'mapv3'))
import tactical

W, H = 1920, 1080
SANS = '/System/Library/Fonts/STHeiti Medium.ttc'
SONG = '/System/Library/Fonts/Supplemental/Songti.ttc'
LATIN = '/System/Library/Fonts/Supplemental/Georgia.ttf'

RED = '#d42e24'
GOLD = '#f4db96'
GOLD_MID = '#d8b670'
WHITE = '#f6f2e8'


def font(size, face=SANS):
    return ImageFont.truetype(face, int(round(size)))


def draw_shadow_text(im, xy, text, size, fill, face=SANS, anchor='lt', blur=8, dy=4, alpha=175):
    tmp = Image.new('RGBA', im.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.text((xy[0], xy[1] + dy), text, font=font(size, face), fill=(4, 6, 12, alpha), anchor=anchor)
    if blur > 0:
        tmp = tmp.filter(ImageFilter.GaussianBlur(blur))
    im.alpha_composite(tmp)
    d = ImageDraw.Draw(im)
    d.text(xy, text, font=font(size, face), fill=fill, anchor=anchor)


def build_map_backdrop():
    """Render Nanjing city battle map positioned cleanly on the right side of the 4:3 safe area."""
    base = tactical.backing_4k('city').copy()
    draw = ImageDraw.Draw(base, 'RGBA')
    S = tactical.S

    # Fortified city wall with cobalt defense tint
    draw.polygon(tactical._sp(tactical.wall), fill=(42, 102, 180, 38))
    draw.line([((x + 2) * S, (y + 3) * S) for x, y in tactical.wall], fill=(18, 16, 14, 75), width=9 * S, joint='curve')
    draw.line(tactical._sp(tactical.wall), fill='#4e4030', width=8 * S, joint='curve')
    draw.line(tactical._sp(tactical.wall), fill='#dfc999', width=int(2.4 * S), joint='curve')

    tactical.text(draw, (528, 526), '南京城', 48, '#4a3d2d', SONG, anchor='mt', stroke=2, stroke_fill='#f2e7cf')
    tactical.text(draw, (528, 586), 'NANKING', 20, '#6a5a44', LATIN, anchor='mt', stroke=1, stroke_fill='#f2e7cf')
    tactical.text(draw, (682, 392), '玄武湖', 22, tactical.WATER_TXT, SANS, anchor='mm', stroke=2, stroke_fill=tactical.WATER_STROKE)

    # Blue defense perimeter arcs
    for curve in [
        [(476, 779), (547, 786), (615, 771), (681, 738)],
        [(742, 671), (785, 638), (815, 599)],
        [(795, 456), (868, 459), (925, 474), (984, 456)],
    ]:
        tactical.dash(draw, tactical.catmull(curve), (42, 102, 180, 220), width=4.6, on=13, off=8)

    # Translucent crimson offensive pressure zone on east/south
    tactical.zone(
        draw,
        [(920, 290), (1240, 290), (1250, 740), (740, 860), (680, 760), (830, 560)],
        (204, 34, 30, 36),
        (204, 34, 30, 125),
        width=2.4,
    )

    # Bold crimson offensive arrows
    for path in [
        [(1190, 390), (1085, 418), (988, 416), (950, 405), (924, 388)],
        [(1188, 570), (1048, 558), (942, 592), (826, 620), (742, 649)],
        [(692, 828), (642, 810), (602, 796), (591, 782), (578, 750)],
    ]:
        tactical.route(draw, path, 1.0, tactical.RED, width=12)

    # Key city forts & pulsing hotspots
    for label in ('紫金山', '光华门', '中华门', '雨花台'):
        pt = tactical.city[label]
        if label in tactical.forts:
            x, y = pt
            draw.rectangle(((x - 7) * S, (y - 7) * S, (x + 7) * S, (y + 7) * S), fill='#d6be8c', outline='#4a3e30', width=2 * S)
        x, y = pt
        for pr, pa, pw in [(34, 150, 3.2), (22, 200, 2.6)]:
            draw.ellipse(((x - pr) * S, (y - pr) * S, (x + pr) * S, (y + pr) * S), outline=(226, 48, 42, pa), width=int(pw * S))
        draw.ellipse(((x - 18) * S, (y - 18) * S, (x + 18) * S, (y + 18) * S), fill=(212, 34, 34, 48))
        draw.ellipse(((x - 9) * S, (y - 9) * S, (x + 9) * S, (y + 9) * S), fill=(15, 18, 22, 150))
        draw.ellipse(((x - 7) * S, (y - 7) * S, (x + 7) * S, (y + 7) * S), fill=(212, 34, 34, 250), outline=(255, 222, 132, 245), width=2 * S)
        draw.ellipse(((x - 2.5) * S, (y - 2.5) * S, (x + 2.5) * S, (y + 2.5) * S), fill=(255, 248, 225, 250))

    # Rich burgundy callout badges positioned well clear of bottom cards & right crop edge
    tactical.badge(draw, (836, 286), '① 紫金山阵地', '教导总队坚守山地', is_red=True)
    tactical.badge(draw, (812, 622), '② 光华门激战', '反复拉锯 · 城门攻坚', is_red=True)
    tactical.badge(draw, (370, 742), '③ 雨花台 · 中华门', '第88师血战城南', is_red=True)

    # Scale uniformly (1:1 aspect ratio) and shift up so Zhonghua Gate & Yuhuatai sit well above bottom cards
    scale = 1.15
    mw, mh = round(1280 * scale), round(900 * scale)  # 1472 x 1035
    resized = base.resize((mw, mh), Image.Resampling.LANCZOS)

    canvas = Image.new('RGB', (W, H), '#cfc0a3')
    ox = 448
    oy = -84
    canvas.paste(resized, (ox, oy))

    # Extend bottom parchment cleanly (bottom edge of map is pure parchment)
    bottom_y = oy + mh
    if bottom_y < H:
        bstrip = resized.crop((0, mh - 16, mw, mh)).resize((mw, H - bottom_y), Image.Resampling.BILINEAR)
        canvas.paste(bstrip, (ox, bottom_y))

    # Feather the left seam (x = 448..560) smoothly into solid dark-tinted parchment so no river stretch appears
    canvas_rgba = canvas.convert('RGBA')
    return canvas_rgba


def apply_cinema_vignette(im):
    """Smooth multi-pass composited obsidian vignette (zero harsh seam bands!)."""
    # Pass 1: Horizontal left-to-right dark curtain + subtle right vignette
    ov1 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(ov1)
    for x in range(W):
        if x < 540:
            a = 246
        elif x < 1260:
            u = (x - 540) / (1260.0 - 540.0)
            # Smooth cosine ease
            a = int(246 * ((1 - u) ** 1.55) + 18)
        else:
            u = (x - 1260) / (W - 1260.0)
            a = int(18 + 108 * (u ** 1.5))
        d1.line((x, 0, x, H), fill=(12, 16, 24, a))
    im.alpha_composite(ov1)

    # Pass 2: Smooth bottom grounding gradient
    ov2 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(ov2)
    for y in range(720, H):
        u = (y - 720) / (H - 720.0)
        a = int(195 * (u ** 1.45))
        d2.line((0, y, W, y), fill=(10, 14, 22, a))
    im.alpha_composite(ov2)

    # Pass 3: Subtle top vignette
    ov3 = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(ov3)
    for y in range(0, 140):
        u = 1 - y / 140.0
        a = int(115 * (u ** 1.6))
        d3.line((0, y, W, y), fill=(10, 14, 22, a))
    im.alpha_composite(ov3)


def rounded_card(im, box, radius=10, fill=(14, 19, 29, 232), outline=(194, 165, 110, 175), width=2):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sh = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((20, 20, 20 + w, 20 + h), radius=radius, fill=(4, 6, 12, 135))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    im.alpha_composite(sh, (x0 - 20, y0 - 15))
    panel = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=fill, outline=outline, width=width)
    im.alpha_composite(panel, (x0, y0))


def main():
    im = build_map_backdrop()
    apply_cinema_vignette(im)
    d = ImageDraw.Draw(im)

    # Top 6px vivid crimson documentary bar
    d.rectangle((0, 0, W, 6), fill=RED)

    # All core elements strictly inside 4:3 safe zone: x = 288..1632
    lx = 288

    # Red documentary pill + gold year
    rounded_card(im, (lx, 150, lx + 370, 198), radius=8, fill=(166, 26, 22, 240), outline=(245, 206, 126, 220), width=2)
    d = ImageDraw.Draw(im)
    d.text((lx + 185, 174), '历史地图纪实 · MAP DOCUMENTARY', font=font(20), fill='#fff6e2', anchor='mm')
    draw_shadow_text(im, (lx + 394, 174), '1937.12', 26, GOLD, LATIN, anchor='lm', blur=6, dy=2)

    # Eyebrow
    draw_shadow_text(im, (lx, 244), '中国抗日战争 · 1937 南京', 44, WHITE, SONG, anchor='lt', blur=8, dy=3)

    # HUGE Gold Songti Main Title
    draw_shadow_text(im, (lx - 4, 312), '南京保卫战', 124, GOLD, SONG, anchor='lt', blur=12, dy=5, alpha=190)

    # Crimson + Gold dual accent line
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((lx, 472, lx + 178, 479), radius=3, fill=RED)
    d.line((lx + 190, 475, lx + 628, 475), fill=GOLD_MID, width=2)

    # Subtitle
    draw_shadow_text(im, (lx, 500), '与南京大屠杀 · 战事、暴行与见证', 36, '#f2d99b', SONG, anchor='lt', blur=8, dy=3)
    draw_shadow_text(im, (lx, 556), 'THE BATTLE OF NANKING  &  THE NANKING MASSACRE', 20, '#d2d8e2', LATIN, anchor='lt', blur=6, dy=2)

    # Core Stat Callout Box
    stat_box = (lx, 612, lx + 628, 718)
    rounded_card(im, stat_box, radius=10, fill=(14, 19, 29, 232), outline=(228, 192, 120, 210), width=2)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((lx + 18, 632, lx + 25, 698), radius=3, fill=RED)
    d.text((lx + 42, 646), '城防血战 · 六周暴行 · 逾30万遇难', font=font(30), fill=GOLD, anchor='lm')
    d.text((lx + 42, 686), '地图复盘 · 耶鲁馆藏档案 · 战后审判史料', font=font(20), fill='#dce0e8', anchor='lm')

    # Bottom 3 Chapter Pillar Cards (strictly inside 4:3 safe zone x = 288..1632)
    cards = [
        ('① 合围与攻城', '雨花台 · 光华门 · 紫金山激战', RED),
        ('② 撤退与沦陷', '挹江门 · 下关渡江 · 六周浩劫', RED),
        ('③ 见证与审判', '国际安全区 · 谷寿夫案 · 世界记忆', '#e6b85c'),
    ]
    cw = 428
    gap = 30
    cy0, cy1 = 918, 1020
    for idx, (ctitle, csub, bar_col) in enumerate(cards):
        cx0 = lx + idx * (cw + gap)
        rounded_card(im, (cx0, cy0, cx0 + cw, cy1), radius=10, fill=(14, 19, 29, 235), outline=(170, 148, 108, 155), width=2)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((cx0 + 18, cy0 + 20, cx0 + 24, cy1 - 20), radius=3, fill=bar_col)
        d.text((cx0 + 40, cy0 + 36), ctitle, font=font(28), fill='#faf4e4', anchor='lm')
        d.text((cx0 + 40, cy0 + 74), csub, font=font(19), fill='#c4cbd6', anchor='lm')

    out_dir = Path('outputs')
    out_16x9 = out_dir / '封面_16x9_4x3安全区.png'
    out_4x3 = out_dir / '封面_4x3.png'
    rgb = im.convert('RGB')
    rgb.save(out_16x9, optimize=True)
    rgb.crop((240, 0, 1680, 1080)).save(out_4x3, optimize=True)
    print('Saved:', out_16x9, out_4x3)


if __name__ == '__main__':
    main()
