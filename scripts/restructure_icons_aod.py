#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主题工程重构: 按官方样包与图标规范对齐四主题
  1) icons/ → app|static|realtime 三分目录, {pkg}_fg/_bg.png 256×256 ≤500KB
  2) aod/   → 官方包镜像: description.xml(formatType=3) + com.huawei.aod/res/
              (single+dual 数字/colon/digit_bg/dynamic 帧动画) + preview/三件
  3) home|lock 兜底 → 3120×3120 JPG ≤3MB
  4) earphone 背景 → 1440×1792 PNG ≤4MB
用法: python3 scripts/restructure_icons_aod.py <theme_id>
"""
import glob
import os
import random
import re
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icon_manifest import all_icons

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(ROOT, "output", "theme_studio", sys.argv[1])
THEME = os.path.basename(PROJ)
ICONS = os.path.join(PROJ, "icons")
AOD = os.path.join(PROJ, "aod")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

SINGLE, SINGLE_COLON = (120, 192), (48, 192)
DUAL, DUAL_COLON = (72, 147), (24, 147)
DIGIT_BG = (1080, 744)
BJ = (1080, 492)
DYN = (810, 744)
DYN_FRAMES = 24


def jpg_le(src, dst, size, limit_mb):
    """3120² JPG 压到 ≤limit MB"""
    im = Image.open(src).convert("RGB").resize(size, Image.LANCZOS)
    q = 92
    while True:
        im.save(dst, quality=q, optimize=True)
        if os.path.getsize(dst) <= limit_mb * 1024 * 1024 or q <= 60:
            break
        q -= 6
    print(f"  {os.path.relpath(dst, PROJ)} {size} q{q} {os.path.getsize(dst)/1e6:.2f}MB")


def restructure_icons():
    """icons → app|static|realtime 三分目录, {pkg}_fg/_bg 256×256"""
    manifest = all_icons()
    mapping = {}
    for iid, (cn, pkg, confirmed, cat) in manifest.items():
        sub = "static" if cat == "official_static" else "app"
        name = pkg if (confirmed and pkg) else iid
        mapping[iid] = (sub, name)
        if pkg:
            mapping[pkg] = (sub, name)
    moved = 0
    for d in sorted(glob.glob(os.path.join(ICONS, "*"))):
        if not os.path.isdir(d) or os.path.basename(d) in ("app", "static", "realtime"):
            continue
        iid = os.path.basename(d)
        if iid not in mapping:
            continue
        sub, name = mapping[iid]
        tgt = os.path.join(ICONS, sub)
        os.makedirs(tgt, exist_ok=True)
        fg_src = os.path.join(d, "foreground.png")
        bg_src = os.path.join(d, "background.png")
        def save_png(im, path):
            im.save(path, optimize=True)
            if os.path.getsize(path) > 500 * 1024:   # 调色板化压至 ≤500KB
                im.quantize(256, method=Image.MEDIANCUT).save(path, optimize=True)
        if os.path.isfile(fg_src):
            save_png(Image.open(fg_src).convert("RGBA").resize((256, 256), Image.LANCZOS),
                     os.path.join(tgt, f"{name}_fg.png"))
        if os.path.isfile(bg_src):
            save_png(Image.open(bg_src).convert("RGBA").resize((256, 256), Image.LANCZOS),
                     os.path.join(tgt, f"{name}_bg.png"))
        shutil.rmtree(d)
        moved += 1
    # 模板三件套移入 app/ 保留(三方图标统一风格用)
    app_dir = os.path.join(ICONS, "app")
    os.makedirs(app_dir, exist_ok=True)
    for tpl in ("background.png", "foreground.png", "icon_mask.png"):
        f = os.path.join(ICONS, tpl)
        if os.path.isfile(f):
            shutil.move(f, os.path.join(app_dir, tpl))
    # 实时图标 5 件: 背板/表盘/时针/分针/秒针
    rt = os.path.join(ICONS, "realtime")
    os.makedirs(rt, exist_ok=True)
    W, H = 480, 480
    base = Image.open(os.path.join(ROOT, "output", "theme_studio", THEME,
                                   "aod", "bj.png")).convert("RGBA")
    dial = base.resize((W, W), Image.LANCZOS)
    dial.save(os.path.join(rt, "ic_deskclock_bg.png"), optimize=True)
    dial.save(os.path.join(rt, "ic_deskclock_dial.png"), optimize=True)
    dark = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dark)
    dd.ellipse([8, 8, W - 8, W - 8], fill=(20, 18, 16, 255),
               outline=(255, 196, 110, 255), width=6)
    dark.save(os.path.join(rt, "ic_deskclock_backplate.png"), optimize=True)

    def hand(length, width, color, name):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cx, cy = W // 2, H // 2
        d.line([cx, cy + 20, cx, cy - length], fill=color, width=width)
        d.ellipse([cx - width, cy - width, cx + width, cy + width], fill=color)
        im.save(os.path.join(rt, name), optimize=True)
    hand(int(W * 0.30), 26, (255, 250, 240, 255), "ic_deskclock_hour.png")
    hand(int(W * 0.40), 20, (255, 250, 240, 255), "ic_deskclock_minute.png")
    hand(int(W * 0.45), 10, (255, 170, 90, 255), "ic_deskclock_second.png")
    print(f"  icons: {moved} 组 → app|static, realtime×5(bg/dial/hour/minute/second)")
    oversize = []
    for f in glob.glob(os.path.join(ICONS, "*", "*.png")):
        if os.path.getsize(f) > 500 * 1024:
            oversize.append(os.path.basename(f))
    print(f"  ≤500KB 复核: {'全部合规' if not oversize else oversize}")


def restructure_aod():
    """aod → 官方包镜像"""
    os.makedirs(AOD, exist_ok=True)
    # 数字/冒号: 从 aod 根搬入 drawable-xxhdpi + 生成 dual 变体
    res = os.path.join(AOD, "com.huawei.aod", "res", "drawable-xxhdpi")
    os.makedirs(res, exist_ok=True)
    for f in glob.glob(os.path.join(AOD, "single_*.png")):
        shutil.copy(f, res)
    for f in glob.glob(os.path.join(AOD, "single_number_*.png")):
        im = Image.open(f).convert("RGBA")
        im.resize(DUAL, Image.LANCZOS).save(
            os.path.join(res, "dual_" + os.path.basename(f).replace("single_", "")),
            optimize=True)
    sc = os.path.join(AOD, "single_colon.png")
    if os.path.isfile(sc):
        Image.open(sc).convert("RGBA").resize(DUAL_COLON, Image.LANCZOS).save(
            os.path.join(res, "dual_colon.png"), optimize=True)
    # digit_bg 1080×744 + bj 1080×492
    hits = sorted(glob.glob(os.path.join(ROOT, "output", "deliver",
                                         "harmonyos_assets", "aod_display_*.png")))
    if hits:
        im = Image.open(hits[-1]).convert("RGB")
        ar = DIGIT_BG[0] / DIGIT_BG[1]
        w, h = im.size
        if w / h > ar:
            nw = int(h * ar)
            im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
        else:
            nh = int(w / ar)
            im = im.crop((0, (h - nh) // 2, w, (h + nh) // 2))
        im.resize(DIGIT_BG, Image.LANCZOS).save(os.path.join(res, "digit_bg.png"), optimize=True)
    # dynamic 帧动画: 以 digit_bg 构图 + 星光呼吸 ×24
    import random
    bgf = os.path.join(res, "digit_bg.png")
    base = Image.open(bgf).convert("RGBA") if os.path.isfile(bgf) else \
        Image.new("RGBA", DYN, (12, 10, 10, 255))
    base = base.resize(DYN, Image.LANCZOS).convert("RGBA")
    random.seed(99)
    stars = [(random.randint(30, DYN[0] - 30), random.randint(25, DYN[1] - 25),
              random.randint(0, 11)) for _ in range(20)]
    gold = [(255, 214, 130), (160, 240, 220), (255, 250, 240)]
    for f in range(DYN_FRAMES):
        im = base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        for x, y, ph in stars:
            a = 80 + int(75 * abs((f + ph) % 12 - 6) / 6)
            r = 2 + (f + ph) % 3
            d.ellipse([x - r, y - r, x + r, y + r],
                      fill=gold[(ph + f) % 3] + (a,))
        im.convert("P", palette=Image.ADAPTIVE).save(
            os.path.join(res, f"dynamic_{f}.png"), optimize=True)
    # description.xml (formatType=3 AOD 包)
    titles = {"lucky_champs": ("LuckyChamps", "好运冠军团"),
              "sheep_year": ("LuckySheep", "喜气羊羊"),
              "four_seasons": ("FourSeasons", "四季物语"),
              "panda_ski": ("PandaSki", "熊猫滑雪")}
    te, tc = titles.get(THEME, (THEME, THEME))
    with open(os.path.join(AOD, "description.xml"), "w", encoding="utf-8") as f:
        f.write(f"""<?xml version="1.0" encoding="UTF-8"?>
<HwTheme>
    <title>{te}</title>
    <title-cn>{tc}</title-cn>
    <author>AI Theme Studio</author>
    <designer>AI Theme Studio</designer>
    <screen>FHD</screen>
    <version>10.0.0</version>
    <font>Default</font>
    <font-cn>默认</font-cn>
    <briefinfo></briefinfo>
    <formatType>3</formatType>
</HwTheme>
""")
    # preview 三件 (官方: cover 1080×1920 + preview_aod 1080×2160 ×2)
    pv = os.path.join(AOD, "preview")
    os.makedirs(pv, exist_ok=True)
    lockjpg = glob.glob(os.path.join(PROJ, "lock", "*.jpg"))
    src = lockjpg[0] if lockjpg else None
    if not src:
        mp = glob.glob(os.path.join(PROJ, "lock", "bj.png"))
        src = mp[0] if mp else None
    if src:
        im = Image.open(src).convert("RGB")
        im.resize((1080, 1920), Image.LANCZOS).save(
            os.path.join(pv, "cover_aod.jpg"), quality=90)
        im.resize((1080, 2160), Image.LANCZOS).save(
            os.path.join(pv, "preview_aod_0.jpg"), quality=90)
        im.save(os.path.join(pv, "preview_aod_1.jpg"), quality=90)
    print("  aod: 官方包镜像(single/dual数字+digit_bg+dynamic×%d+description+preview×3)" % DYN_FRAMES)


def restructure_home_lock_earphone():
    # home/lock 兜底 JPG ≤3MB
    for sub in ("home", "lock"):
        png = os.path.join(PROJ, sub, "bj.png")
        if os.path.isfile(png):
            jpg_le(png, os.path.join(PROJ, sub, "bj.jpg"), (3120, 3120), 3)
    # earphone 背景 PNG 1440×1792 ≤4MB (从 bj.jpg 转)
    ej = os.path.join(PROJ, "skins", "earphone", "bj.jpg")
    if os.path.isfile(ej):
        im = Image.open(ej).convert("RGB").resize((1440, 1792), Image.LANCZOS)
        dst = os.path.join(PROJ, "skins", "earphone", "bj.png")
        im.save(dst, optimize=True)
        if os.path.getsize(dst) > 4 * 1024 * 1024:
            im.quantize(256, method=Image.MEDIANCUT).save(dst, optimize=True)
        print(f"  skins/earphone/bj.png 1440×1792 {os.path.getsize(dst)/1e6:.2f}MB")


def main():
    print(f"══ 重构 {THEME} ══")
    restructure_icons()
    restructure_aod()
    restructure_home_lock_earphone()


if __name__ == "__main__":
    main()
