#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
喜气羊羊 · 耳机弹窗/充电 程序化合成首帧 + 背景图
产品形态(充电仓/耳机豆)程序化绘制——形态100%可控;
毛绒质感从小羊场景图取材, 小羊从生成图裁剪合成。
输出:
  output/theme_studio/sheep_year/skins/earphone/
    first_popup.png    1440×896  弹窗视频首帧(开盖仓+双耳机+小羊)
    first_charge.png   1440×896  充电视频首帧(闭盖仓+发光徽章+小羊)
    bj.png             1440×1792 弹窗背景图
"""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SRC = "/root/ComfyUI/output/harmonyos/earphone_popup_v2_00001_.png"  # 含小羊与毛绒纹理的源图
OUT = "output/theme_studio/sheep_year/skins/earphone"
os.makedirs(OUT, exist_ok=True)

CREAM = (247, 242, 233)
CREAM_DK = (233, 226, 212)
LINEN = (238, 231, 219)
WHITE = (252, 250, 247)
GOLD = (255, 196, 110)
GOLD_DK = (214, 160, 80)
SHADOW = (60, 52, 44)


def felt_texture(size, base=CREAM, seed=7):
    """程序化毛绒纹理: 噪声+模糊+细纤维"""
    im = Image.new("RGB", size, base)
    d = ImageDraw.Draw(im)
    random.seed(seed)
    for _ in range(int(size[0] * size[1] / 220)):
        x, y = random.randint(0, size[0] - 1), random.randint(0, size[1] - 1)
        c = random.randint(-14, 14)
        d.point((x, y), fill=tuple(max(0, min(255, v + c)) for v in base))
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    return im


def rounded_case_mask(size, radius):
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
    return mask


def paste_felt(base, region, color, seed):
    """在 region 内贴一块毛绒纹理"""
    tex = felt_texture(region[2:], base=color, seed=seed)
    m = rounded_case_mask(region[2:], radius=min(region[2:]) // 3)
    base.paste(tex, region[:2], m)
    return base


def draw_stitch(d, bbox, color=(214, 160, 110), n=26, r_off=0):
    """沿椭圆画一圈缝线虚线"""
    import math
    cx = (bbox[0] + bbox[2]) / 2
    cy = (bbox[1] + bbox[3]) / 2
    rx = (bbox[2] - bbox[0]) / 2 - 2 - r_off
    ry = (bbox[3] - bbox[1]) / 2 - 2 - r_off
    for i in range(n):
        a = 2 * math.pi * i / n
        x1 = cx + rx * math.cos(a) - 3 * math.sin(a) / 2
        y1 = cy + ry * math.sin(a)
        x2 = cx + rx * math.cos(a + 0.09) - 3 * math.sin(a + 0.09) / 2
        y2 = cy + ry * math.sin(a + 0.09)
        d.line([x1, y1, x2, y2], fill=color, width=2)


def earbud(canvas, cx, cy, scale=1.0, flip=False):
    """单只耳机豆: 圆头+短柄(朝下微右), 白色绒感+高光+柔影"""
    r = int(26 * scale)
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    dsh = ImageDraw.Draw(sh)
    dsh.ellipse([cx - r + 4, cy - r + 8, cx + r + 6, cy + r + 12],
                fill=(80, 70, 60, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    canvas.alpha_composite(sh)
    d = ImageDraw.Draw(canvas)
    stem_w = int(20 * scale)
    stem_h = int(44 * scale)
    sx = cx + (6 if not flip else -6) * scale
    sy = cy + int(r * 0.7)
    d.rounded_rectangle([sx - stem_w // 2, sy, sx + stem_w // 2, sy + stem_h],
                        radius=stem_w // 2, fill=(250, 248, 244, 255),
                        outline=(225, 218, 205, 255), width=2)
    d.ellipse([cx - r, cy - int(r * 1.05), cx + r, cy + r],
              fill=(252, 250, 246, 255), outline=(228, 221, 208, 255), width=2)
    d.ellipse([cx - int(r * 0.55), cy - int(r * 0.75), cx - int(r * 0.1),
               cy - int(r * 0.3)], fill=(255, 255, 255, 255))
    d.ellipse([sx + stem_w // 2 - 4, sy + stem_h - int(10 * scale),
               sx + stem_w // 2 + 2, sy + stem_h - 2],
              fill=(90, 86, 80, 255))


def sheep_from_src(base, box, dst_box, flip=True):
    """从源图裁剪小羊(软边羽化)贴到 base 的 dst_box"""
    src = Image.open(SRC).convert("RGBA")
    crop = src.crop(box).resize((dst_box[2] - dst_box[0],
                                 dst_box[3] - dst_box[1]), Image.LANCZOS)
    # 椭圆羽化蒙版避免生硬边界
    m = Image.new("L", crop.size, 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([6, 6, crop.size[0] - 6, crop.size[1] - 6],
                        radius=min(crop.size) // 4, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(10))
    crop.putalpha(m)
    if flip:
        crop = crop.transpose(Image.FLIP_LEFT_RIGHT)
    base.alpha_composite(crop, (dst_box[0], dst_box[1]))
    return base


def build_popup_frame():
    """弹窗首帧 1440×896: 左=开盖仓+双耳机豆, 右=毛绒小羊趴看"""
    W, H = 1440, 896
    base = felt_texture((W, H)).convert("RGBA")
    # 地面/背景分区: 上浅下深
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(grad)
    for y in range(H):
        a = int(60 * y / H)
        dg.line([(0, y), (W, y)], fill=(190, 170, 150, a))
    base.alpha_composite(grad)
    # 仓体(含开盖): 底座圆角椭圆
    case_box = [90, 400, 760, 790]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([case_box[0] + 6, case_box[3] - 26,
                                case_box[2] + 14, case_box[3] + 16],
                               fill=(60, 52, 44, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    base.alpha_composite(sh)
    # 底座: 外圈奶油绒 + 内槽
    tex = felt_texture((case_box[2] - case_box[0], case_box[3] - case_box[1]),
                       base=CREAM, seed=11)
    mask = rounded_case_mask(tex.size, radius=(case_box[3] - case_box[1]) // 2)
    base.paste(tex, (case_box[0], case_box[1]), mask)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle(case_box, radius=(case_box[3] - case_box[1]) // 2,
                        outline=CREAM_DK, width=5)
    draw_stitch(d, case_box)
    inner = [case_box[0] + 34, case_box[1] + 40,
             case_box[2] - 34, case_box[3] - 30]
    d.rounded_rectangle(inner, radius=(inner[3] - inner[1]) // 2,
                        fill=(240, 233, 220, 255), outline=CREAM_DK, width=3)
    # 开盖(上方, 轻微后仰的椭圆盖)
    lid_box = [case_box[0] + 30, 120, case_box[2] - 10, 430]
    lid = felt_texture((lid_box[2] - lid_box[0], lid_box[3] - lid_box[1]),
                       base=(250, 246, 238), seed=13)
    lmask = rounded_case_mask(lid.size, radius=(lid_box[3] - lid_box[1]) // 2)
    lid_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lid_layer.paste(lid, (lid_box[0], lid_box[1]), lmask)
    d2 = ImageDraw.Draw(lid_layer)
    d2.rounded_rectangle(lid_box, radius=(lid_box[3] - lid_box[1]) // 2,
                         outline=(250, 246, 238), width=6)
    lid_layer = lid_layer.filter(ImageFilter.GaussianBlur(1))
    base.alpha_composite(lid_layer)
    # 内槽里两只耳机豆(并排, 柄朝下)
    earbud(base, case_box[0] + 190, case_box[1] + 250, scale=1.15)
    earbud(base, case_box[0] + 430, case_box[1] + 250, scale=1.15, flip=True)
    # 小羊(源图裁剪, 贴右侧看仓)
    sheep_from_src(base, (1020, 180, 1440, 620), (980, 420, 1440, 800))
    # 梅花点缀
    random.seed(5)
    for _ in range(6):
        x, y = random.randint(60, W - 120), random.choice(
            [random.randint(50, 200), random.randint(700, H - 90)])
        d3 = ImageDraw.Draw(base)
        for ang in range(5):
            import math
            a = ang * 144 * 3.14159 / 180
            px, py = x + 16 * math.cos(a), y + 16 * math.sin(a)
            d3.ellipse([px - 9, py - 9, px + 9, py + 9],
                       fill=(247, 205, 205, 235))
        d3.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 214, 130, 240))
    base.convert("RGB").save(os.path.join(OUT, "first_popup.png"), quality=95)
    print("first_popup.png ✓")


def build_charge_frame():
    """充电首帧 1440×896: 闭盖仓+发光徽章+小羊注视"""
    W, H = 1440, 896
    base = felt_texture((W, H), base=(36, 32, 30), seed=21).convert("RGBA")
    d = ImageDraw.Draw(base, "RGBA")
    # 夜色渐变
    for y in range(H):
        a = int(120 * (1 - y / H))
        d.line([(0, y), (W, y)], fill=(70, 40, 30, a))
    # 闭合仓(居中偏左): 圆角方椭圆
    case_box = [250, 230, 830, 700]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [case_box[0] + 10, case_box[3] - 10, case_box[2] + 16, case_box[3] + 22],
        radius=80, fill=(0, 0, 0, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    base.alpha_composite(sh)
    tex = felt_texture((case_box[2] - case_box[0], case_box[3] - case_box[1]),
                       base=(250, 246, 238), seed=31)
    mask = rounded_case_mask(tex.size, radius=90)
    base.paste(tex, (case_box[0], case_box[1]), mask)
    d = ImageDraw.Draw(base, "RGBA")
    d.rounded_rectangle(case_box, radius=90, outline=CREAM_DK, width=5)
    draw_stitch(d, case_box, color=(200, 150, 100))
    # 发光闪电徽章 + 四叶草光环
    cx, cy = (case_box[0] + case_box[2]) // 2, (case_box[1] + case_box[3]) // 2
    for rr, col in ((120, (255, 196, 110, 70)), (95, (255, 224, 160, 110))):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col, width=10)
    bolt = [(cx + 14, cy - 52), (cx - 26, cy + 6), (cx - 2, cy + 6),
            (cx - 14, cy + 52), (cx + 26, cy - 8), (cx + 2, cy - 8)]
    d.polygon(bolt, fill=(255, 214, 130, 255))
    # 光晕
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - 150, cy - 150, cx + 150, cy + 150],
                                 fill=(255, 200, 120, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    base.alpha_composite(glow)
    # 小羊(源图裁剪, 贴右下注视)
    sheep_from_src(base, (1020, 180, 1440, 620), (1020, 480, 1440, 860))
    # 星星粒子
    random.seed(9)
    for _ in range(16):
        x, y = random.randint(60, W - 60), random.randint(60, H - 60)
        r = random.randint(2, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 226, 160, 200))
    base.convert("RGB").save(os.path.join(OUT, "first_charge.png"), quality=95)
    print("first_charge.png ✓")


def build_bj():
    """弹窗背景 1440×1792: 上虚化暖毯 + 下开盖仓双耳机 + 右下小羊"""
    W, H = 1440, 1792
    base = felt_texture((W, H), base=(245, 240, 230), seed=17).convert("RGBA")
    d = ImageDraw.Draw(base, "RGBA")
    # 顶部虚化暖毯 + 梅枝(从源图取梅花区放大虚化)
    src = Image.open(SRC).convert("RGBA")
    fl = src.crop((0, 0, 500, 400)).resize((700, 560), Image.LANCZOS)
    fl = fl.filter(ImageFilter.GaussianBlur(6))
    fl.putalpha(150)
    base.alpha_composite(fl, (60, 40))
    # 中下: 开盖仓 + 双耳机豆
    case_box = [420, 900, 1020, 1260]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([case_box[0], case_box[3] - 20,
                                case_box[2], case_box[3] + 26],
                               fill=(70, 60, 50, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    base.alpha_composite(sh)
    tex = felt_texture((case_box[2] - case_box[0], case_box[3] - case_box[1]),
                       base=CREAM, seed=23)
    mask = rounded_case_mask(tex.size, radius=(case_box[3] - case_box[1]) // 2)
    base.paste(tex, (case_box[0], case_box[1]), mask)
    d.rounded_rectangle(case_box, radius=(case_box[3] - case_box[1]) // 2,
                        outline=CREAM_DK, width=5)
    draw_stitch(d, case_box)
    inner = [case_box[0] + 30, case_box[1] + 36,
             case_box[2] - 30, case_box[3] - 26]
    d.rounded_rectangle(inner, radius=(inner[3] - inner[1]) // 2,
                        fill=(240, 233, 220, 255), outline=CREAM_DK, width=3)
    earbud(base, case_box[0] + 160, case_box[1] + 220, scale=1.0)
    earbud(base, case_box[0] + 360, case_box[1] + 220, scale=1.0, flip=True)
    # 小羊(右下角探头)
    sheep_from_src(base, (1020, 180, 1440, 620), (1060, 1380, 1440, 1730))
    base.convert("RGB").save(os.path.join(OUT, "bj.png"), optimize=True)
    kb = os.path.getsize(os.path.join(OUT, "bj.png")) // 1024
    print(f"bj.png ✓ {W}×{H} {kb}KB" + (" ✓≤4MB" if kb <= 4096 else " ✗超4MB"))


if __name__ == "__main__":
    build_popup_frame()
    build_charge_frame()
    build_bj()
