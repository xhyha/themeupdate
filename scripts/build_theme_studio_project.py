#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
组装 Theme Studio Pro 可导入的主题工程目录（HarmonyOS 5.0+）。

结构依据官方规范章节与引擎原文：
  icons/   每个包名一组分层: foreground.png + background.png (512×512)
           三方统一模板三件套: background.png / foreground.png / icon_mask.png
           实时图标: ic_deskclock_background|hour|second.png
  lock/    锁屏背景 bj.png
  home/    桌面背景 bj.png
  aod/     熄屏显示 bj.png
  skins/   通知中心/控制中心/播控中心/音量条/文件夹/耳机弹窗/充电动效 各 bj.png
  preview/ cover.jpg + detail_0.jpg + preview.mp4

用法: python3 scripts/build_theme_studio_project.py
"""
import glob
import json
import os
import random
import re
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icon_manifest import all_icons

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS_1024 = os.path.join(ROOT, "output", "icons", "1024")
SKIER_ASSETS = os.path.join(ROOT, "output", "theme_package", "assets_ski")
HARMONY_ASSETS = os.path.join(ROOT, "output", "deliver", "harmonyos_assets")
CARDS = os.path.join(ROOT, "output", "deliver", "cards")
WALLS = os.path.join(ROOT, "output", "deliver", "wallpapers")
THEME = sys.argv[1] if len(sys.argv) > 1 else "panda_ski"
PROJECT = os.path.join(ROOT, "output", "theme_studio", THEME)

# Theme Studio Pro 实测规格 (2026-12-03)
SPEC = {
    "lock_fallback": (3120, 3120),       # 锁屏兜底图
    "home_static": (3120, 3120),         # 静态桌面
    "home_video": [(1080, 2340), (1440, 2208), (1148, 2480)],  # 直板机/PuraX/两折叠, 60fps
    "aod_bg": (1080, 492),               # 熄屏背景图
    "aod_digit": (120, 192),             # 数字时钟单个数字
    "aod_colon": (48, 192),              # 冒号
    "aod_digit": (120, 192),             # 数字时钟数字(系统绘制)
    "fa_cell": 2275,                     # 百变卡片 2275px/格
    "fa_canvas": {"4x4": (9100, 9100), "2x4": (4550, 9100),
                  "2x2": (4550, 4550), "1x2": (2275, 4550)},
}


def corner_color(im, n=24):
    w, h = im.size
    patches = [im.crop((0, 0, n, n)), im.crop((w - n, 0, w, n)),
               im.crop((0, h - n, n, h)), im.crop((w - n, h - n, w, h))]
    px = np.concatenate([np.asarray(p).reshape(-1, 3) for p in patches], axis=0)
    return tuple(int(v) for v in np.median(px, axis=0))


def fg_from_bg(icon512, bg):
    """前景层: 主体保留, 背景色像素置透明"""
    arr = np.asarray(icon512.convert("RGBA")).astype(np.int16)
    diff = np.abs(arr[:, :, :3] - np.array(bg, dtype=np.int16)).max(axis=2)
    mask = diff > 20
    arr[:, :, 3] = np.where(mask, arr[:, :, 3], 0)
    # 背景层区域做羽化, 避免硬边
    alpha = arr[:, :, 3].astype(np.float32)
    alpha[alpha < 255] *= 0.85
    arr[:, :, 3] = alpha.astype(np.uint8)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def bg_layer(bg, size=512):
    """背景层: 上下轻微渐变, 避免死板纯色"""
    im = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(im)
    top = tuple(min(255, v + 14) for v in bg)
    bot = tuple(max(0, v - 14) for v in bg)
    for y in range(size):
        t = y / (size - 1)
        d.line([(0, y), (size, y)],
               fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)))
    return im


def mask_layer(size=512):
    """遮罩层: 纯黑圆角方块居中, 黑色外切矩形 400px ≥ 官方要求 216px"""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    inset = 56  # 黑区外切 400×400 ≥ 216
    d.rounded_rectangle([inset, inset, size - inset, size - inset],
                        radius=96, fill=(0, 0, 0, 255))
    return im


def icon_master(icon_id):
    """取该图标最新版本的母版(多批次生成时按修改时间)"""
    hits = sorted(glob.glob(os.path.join(ICONS_1024, f"{icon_id}*.png")))
    return max(hits, key=os.path.getmtime) if hits else None


def build_icons():
    out = os.path.join(PROJECT, "icons")
    os.makedirs(out, exist_ok=True)
    manifest = all_icons()
    done, missing = 0, []
    for icon_id, (_cn, pkg, confirmed, _cat) in manifest.items():
        src = icon_master(icon_id)
        if not src:
            missing.append(icon_id)
            continue
        name = pkg if (confirmed and pkg) else icon_id
        d512 = os.path.join(out, name)
        os.makedirs(d512, exist_ok=True)
        im = Image.open(src).convert("RGB").resize((512, 512), Image.LANCZOS)
        bg = corner_color(im)
        bg_layer(bg).save(os.path.join(d512, "background.png"), optimize=True)
        fg_from_bg(im, bg).save(os.path.join(d512, "foreground.png"), optimize=True)
        done += 1
    if missing:
        print(f"  [缺母版] {missing}")
    print(f"  icons: {done} 组 foreground+background (512×512)")

    # 三方统一模板三件套
    bg_layer((247, 244, 238)).save(os.path.join(out, "background.png"), optimize=True)
    Image.new("RGBA", (512, 512), (0, 0, 0, 0)).save(
        os.path.join(out, "foreground.png"), optimize=True)
    mask_layer().save(os.path.join(out, "icon_mask.png"), optimize=True)

    # 实时时钟三层
    rt = os.path.join(ROOT, "output", "deliver", "icons", "realtime")
    for f in glob.glob(os.path.join(rt, "*.png")):
        shutil.copy(f, out)
    print("  icons: 三方模板三件套 + 实时时钟三层")


def copy_skin(src_glob, dst_dir, label):
    hits = sorted(glob.glob(os.path.join(HARMONY_ASSETS, src_glob)))
    if not hits:
        print(f"  [缺] {label}")
        return
    os.makedirs(os.path.join(PROJECT, dst_dir), exist_ok=True)
    shutil.copy(hits[0], os.path.join(PROJECT, dst_dir, "bj.png"))
    print(f"  {dst_dir}/bj.png")


def wall_3120(src, dst):
    """兜底图: 3120×3120, 画稿等比居中 + 同图模糊放底填充空白"""
    W, H = SPEC["lock_fallback"]
    im = Image.open(src).convert("RGB")
    base = im.resize((W, H)).filter(ImageFilter.GaussianBlur(56))
    art = im.copy()
    art.thumbnail((W, H), Image.LANCZOS)
    base.paste(art, ((W - art.width) // 2, (H - art.height) // 2))
    base.save(dst, quality=92)
    print(f"  {os.path.relpath(dst, PROJECT)} {W}×{H}")


def aod_bg(src, dst):
    """熄屏背景 1080×492: 长边适配后取中央横幅"""
    W, H = SPEC["aod_bg"]
    im = Image.open(src).convert("RGB")
    scale = W / im.width
    im = im.resize((W, int(im.height * scale)), Image.LANCZOS)
    top = (im.height - H) // 2
    im.crop((0, top, W, top + H)).save(dst, quality=92)
    print(f"  {os.path.relpath(dst, PROJECT)} {W}×{H}")


def write_aod_digits():
    """数字时钟: single_number_0..9.png (120×192) + single_colon.png (48×192)
    奶白绒感数字+暖金描边+柔影, 透明底, 时钟可读性优先"""
    from PIL import ImageFont
    W, H = SPEC["aod_digit"]
    font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 148)
    out = os.path.join(PROJECT, "aod")
    os.makedirs(out, exist_ok=True)

    def draw_digit(ch):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((W // 2 + 3, H // 2 + 4), ch, font=font, anchor="mm",
               fill=(30, 26, 20, 160))
        d.text((W // 2, H // 2), ch, font=font, anchor="mm",
               fill=(255, 250, 240, 255),
               stroke_width=4, stroke_fill=(255, 196, 110, 255))
        return im

    for i in range(10):
        draw_digit(str(i)).save(os.path.join(out, f"single_number_{i}.png"),
                                optimize=True)
    cw, chh = SPEC["aod_colon"]
    im = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = 11
    for cy in (chh // 3, chh * 2 // 3):
        d.ellipse([cw//2 - r - 3, cy - r + 3, cw//2 + r + 3, cy + r + 3],
                  fill=(30, 26, 20, 150))
        d.ellipse([cw//2 - r, cy - r, cw//2 + r, cy + r],
                  fill=(255, 250, 240, 255),
                  outline=(255, 196, 110, 255), width=3)
    im.save(os.path.join(out, "single_colon.png"), optimize=True)
    print(f"  aod/single_number_0..9.png + single_colon.png ({W}×{H}, {cw}×{chh})")


def write_aod_frames():
    """帧动画组: 熄屏背景 + 星光闪烁变化 ×30 帧 (官方要求≥30张)"""
    src = os.path.join(PROJECT, "aod", "bj.png")
    if not os.path.isfile(src):
        return
    base = Image.open(src).convert("RGBA")
    W, H = base.size
    fd = os.path.join(PROJECT, "aod", "frames")
    os.makedirs(fd, exist_ok=True)
    for old in glob.glob(os.path.join(fd, "*.png")):
        os.remove(old)
    random.seed(42)
    stars = [(random.randint(40, W - 40), random.randint(30, H - 30),
              random.randint(0, 29)) for _ in range(26)]
    gold = [(255, 214, 130), (160, 240, 220), (255, 250, 240)]
    for f in range(30):
        im = base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        for x, y, phase in stars:
            a = 90 + int(70 * abs((f + phase) % 30 - 15) / 15)
            r = 2 + (f + phase) % 3
            d.ellipse([x - r, y - r, x + r, y + r],
                      fill=gold[(phase + f) % 3] + (a,))
        im.convert("RGB").save(os.path.join(fd, f"frame_{f+1:03d}.png"), optimize=True)
    print(f"  aod/frames/: 帧动画 ×30 (星光呼吸循环)")


def video_wall(src, w, h, dst):
    """视频桌面: H.264 60fps, 三种机型分辨率"""
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,"
          f"crop={w}:{h},fps=60")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src,
                    "-vf", vf, "-c:v", "libx264", "-crf", "20",
                    "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", dst], check=True)
    print(f"  {os.path.relpath(dst, PROJECT)} {w}×{h}@60")


def fa_cards():
    """百变卡片: 2275px/格 × {4x4,2x4,2x2,1x2}, 画稿等比居中于透明画布"""
    out = os.path.join(PROJECT, "fa")
    os.makedirs(out, exist_ok=True)
    pref = {"sheep_mengyun": "mengyun_", "lucky_champs": "champ_"}.get(THEME)
    all_cards = sorted(glob.glob(os.path.join(CARDS, "*.png")))
    if pref:
        themed = [c for c in all_cards if os.path.basename(c).startswith(pref)]
        arts = themed or all_cards
    else:
        arts = all_cards
    if not arts:
        print("  [缺] 百变卡片画稿")
        return
    for i, (grid, (W, H)) in enumerate(SPEC["fa_canvas"].items()):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        art = Image.open(arts[i % len(arts)]).convert("RGBA")
        art.thumbnail((W, H), Image.LANCZOS)
        canvas.paste(art, ((W - art.width) // 2, (H - art.height) // 2), art)
        canvas.save(os.path.join(out, f"{grid}.png"), optimize=True)
        print(f"  fa/{grid}.png {W}×{H}")


def darken(im, factor=0.55):
    """暗色变体: 简单压暗(全出血图/背景层用)"""
    arr = np.asarray(im.convert("RGB")).astype(np.float32) * factor
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def build_dark():
    """深色模式镜像树: 尺寸与浅色一致, 背景压暗, 前景/遮罩/时钟不变"""
    out = os.path.join(PROJECT, "dark")

    # 全出血背景: 锁屏/桌面 3120² 压暗, 熄屏本就深色原样复制
    for rel, factor in (("lock/bj.png", 0.55), ("home/bj.png", 0.55),
                        ("aod/bj.png", 1.0)):
        src = os.path.join(PROJECT, rel)
        if not os.path.isfile(src):
            continue
        dst = os.path.join(out, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im = Image.open(src).convert("RGB")
        (im if factor == 1.0 else darken(im, factor)).save(dst, quality=92)

    # skins 背景压暗
    for bj in glob.glob(os.path.join(PROJECT, "skins", "*", "bj.png")):
        rel = os.path.relpath(bj, PROJECT)
        dst = os.path.join(out, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        darken(Image.open(bj).convert("RGB")).save(dst, quality=92)

    # 图标: 背景层压暗重生成, 前景原样
    done = 0
    for d in sorted(glob.glob(os.path.join(PROJECT, "icons", "*"))):
        if not os.path.isdir(d):
            continue
        name = os.path.basename(d)
        bgp = os.path.join(d, "background.png")
        fgp = os.path.join(d, "foreground.png")
        ddst = os.path.join(out, "icons", name)
        os.makedirs(ddst, exist_ok=True)
        if os.path.isfile(bgp):
            bgc = corner_color(Image.open(bgp).convert("RGB").resize((8, 8)))
            bg_layer(bgc, 512)
            darken(Image.open(bgp).convert("RGB"), 0.45).save(
                os.path.join(ddst, "background.png"), optimize=True)
        if os.path.isfile(fgp):
            shutil.copy(fgp, os.path.join(ddst, "foreground.png"))
        done += 1
    # 模板三件套 + 实时时钟(遮罩/前景不变)
    for f in ("icon_mask.png", "foreground.png"):
        fp = os.path.join(PROJECT, "icons", f)
        if os.path.isfile(fp):
            shutil.copy(fp, os.path.join(out, "icons", f))
    tp = os.path.join(PROJECT, "icons", "background.png")
    if os.path.isfile(tp):
        darken(Image.open(tp).convert("RGB"), 0.45).save(
            os.path.join(out, "icons", "background.png"), optimize=True)
    for f in glob.glob(os.path.join(PROJECT, "icons", "ic_deskclock*.png")):
        shutil.copy(f, os.path.join(out, "icons"))
    print(f"  dark/: 锁屏/桌面/熄屏 + skins×7 + icons×{done} 镜像完成")


def write_weather_switch():
    """场景壁纸切换脚本: 桌面<Wallpaper>位置, #weather_idx 枚举驱动"""
    order = ["spring_sunny", "spring_rain", "summer_sunny", "summer_thunder",
             "autumn_sunny", "autumn_foggy", "winter_snowy", "winter_clear"]
    lines = ['<?xml version="1.0" encoding="utf-8"?>',
             '<!-- 桌面<Wallpaper>场景切换脚本',
             '     #weather_idx 枚举: 0春晴 1春雨 2夏晴 3夏雷 4秋晴 5秋雾 6冬雪 7冬晴',
             '     变量名以 Theme Studio Pro 引擎文档为准 -->',
             '<Wallpaper>']
    for i, sid in enumerate(order):
        if os.path.isfile(os.path.join(PROJECT, "home", "scenes",
                                       f"{sid}_desktop_3120.png")):
            lines.append(f'  <Image scaleType="fill" x="0" y="0" w="#w" h="#h" '
                         f'src="scenes/{sid}_desktop_3120.png" '
                         f'visibility="eq(#weather_idx,{i})" />')
    lines.append('</Wallpaper>')
    if len(lines) > 5:
        with open(os.path.join(PROJECT, "home", "weather_switch.xml"), "w",
                  encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"  home/weather_switch.xml ({len(lines)-5} 场景, Wallpaper 位置)")


def write_charge_script():
    """充电动效脚本: 快充 turbo.mp4 / 普通 charge.mp4 (官方原文语法)"""
    sd = os.path.join(PROJECT, "skins", "charge")
    turbo = os.path.isfile(os.path.join(sd, "turbo.mp4"))
    charge = os.path.isfile(os.path.join(sd, "charge.mp4"))
    if not (turbo or charge):
        return
    lines = ['<?xml version="1.0" encoding="utf-8"?>',
             '<!-- 充电动效: 根标签<ChargingSkin>(官方表1验证); turbo_status=2 为快充 -->',
             '<Charging>']
    if turbo:
        lines.append('  <Video name="video1" h="#h" looping="true" play="true" sound="0" '
                     'src="turbo.mp4" scaleType="center_crop" isTransparent="true" '
                     'visibility="eq(#turbo_status,2)" w="#w" />')
    if charge:
        lines.append('  <Video name="video2" h="#h" looping="true" play="true" sound="0" '
                     'src="charge.mp4" scaleType="center_crop" isTransparent="true" '
                     'visibility="ne(#turbo_status,2)" w="#w" />')
    lines.append('</ChargingSkin>')
    with open(os.path.join(sd, "charge.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  skins/charge/charge.xml (turbo={turbo} charge={charge})")


THEME_META_MAP = {
    "panda_ski": {"title": "熊猫滑雪", "title_en": "PandaSki",
                  "style": "雪境羊毛毡"},
    "four_seasons": {"title": "四季物语", "title_en": "FourSeasons",
                     "style": "毛绒天气手工针毡"},
    "lucky_champs": {"title": "好运冠军团", "title_en": "LuckyChamps",
                     "style": "毛绒运动好运手工针毡"},
    "sheep_year": {"title": "喜气羊羊", "title_en": "LuckySheep",
                   "style": "羊年新春毛绒"},
    "sheep_mengyun": {"title": "萌运羊羊", "title_en": "MengYunSheep",
                      "style": "可爱好运毛绒"},
}
CHAMP_SCENES = ["champ_koi", "champ_track", "champ_pool", "champ_court",
                "champ_skate", "champ_bball", "champ_slalom", "champ_podium"]
SHEEP_SCENES = ["sheep_lantern", "sheep_lion", "sheep_fireworks", "sheep_redpacket",
                "sheep_knot", "sheep_goldcoin", "sheep_snowball", "sheep_reunion"]
MENGYUN_SCENES = ["mengyun_fortune", "mengyun_clover", "mengyun_persimmon",
                  "mengyun_star", "mengyun_daruma", "mengyun_cloud",
                  "mengyun_koi_pond", "mengyun_windmill"]
SEASON_SCENES = ["spring_sunny", "spring_rain", "summer_sunny", "summer_thunder",
                 "autumn_sunny", "autumn_foggy", "winter_snowy", "winter_clear"]


def write_interactive_script():
    """可交互桌面<CommonWallpaper>: 双击空白处触发庆祝层(参考实现,
       事件属性名以主题引擎文档为准)"""
    confetti = {"lucky_champs": "confetti.png", "sheep_year": "confetti.png",
                "panda_ski": "snow_burst.png",
                "sheep_mengyun": "petal_burst.png"}.get(THEME)
    scene = {"lucky_champs": "scenes/champ_podium_desktop_3120.png",
             "sheep_year": "scenes/sheep_lantern_desktop_3120.png",
             "panda_ski": "bj.jpg",
             "sheep_mengyun": "scenes/mengyun_fortune_desktop_3120.png"}.get(THEME)
    if confetti is None:
        return
    if not os.path.isfile(os.path.join(PROJECT, "home", confetti)) or \
       not os.path.isfile(os.path.join(PROJECT, "home", scene)):
        return
    xml = f"""<?xml version="1.0" encoding="utf-8"?>
<!-- 可交互桌面<CommonWallpaper>: 桌面空白处双击 → 触发庆祝动效层
     事件绑定属性名以主题引擎文档为准 (dblclick 事件为参考写法) -->
<CommonWallpaper>
  <Image scaleType="fill" x="0" y="0" w="#w" h="#h"
         src="{scene}" visibility="true" />
  <Image name="confetti" x="0" y="0" w="#w" h="#h" src="{confetti}"
         visibility="false" />
  <Command target="confetti" property="visibility" value="toggle"
           event="dblclick" />
</CommonWallpaper>
"""
    with open(os.path.join(PROJECT, "home", "interactive_desktop.xml"), "w",
              encoding="utf-8") as f:
        f.write(xml)
    print("  home/interactive_desktop.xml (<CommonWallpaper> 双击庆祝层)")


def build():
    if os.path.isdir(PROJECT):
        shutil.rmtree(PROJECT)
    os.makedirs(PROJECT)

    THEME_META = {
        "panda_ski": {"title": "熊猫滑雪", "title_en": "PandaSki",
                      "style": "雪境羊毛毡"},
        "four_seasons": {"title": "四季物语", "title_en": "FourSeasons",
                         "style": "毛绒天气手工针毡"},
    }.get(THEME, {"title": THEME, "title_en": THEME, "style": "毛绒手作"})
    with open(os.path.join(PROJECT, "description.json"), "w", encoding="utf-8") as f:
        json.dump({
            "title": THEME_META["title"],
            "title_en": THEME_META["title_en"],
            "author": "AI Theme Studio",
            "version": "1.0.0",
            "target": "HarmonyOS 5.0+",
            "style": THEME_META["style"],
            "icon_count": 93,
        }, f, ensure_ascii=False, indent=2)

    build_icons()

    if THEME == "panda_ski":
        wall_sources = [
            ("home/bj.jpg", os.path.join(SKIER_ASSETS, "panda_wall_desktop*.png")),
            ("lock/bj.jpg", os.path.join(SKIER_ASSETS, "panda_wall_mobile*.png")),
        ]
    else:
        # 场景主题: 门面场景作兜底, 全部场景入 home/scenes/
        scene_ids = SHEEP_SCENES if THEME == "sheep_year" else \
            (MENGYUN_SCENES if THEME == "sheep_mengyun" else \
             (CHAMP_SCENES if THEME == "lucky_champs" else SEASON_SCENES))
        scenes = []
        for sid in scene_ids:
            hits = sorted(glob.glob(os.path.join(WALLS, f"{sid}_desktop_*.jpg")))
            if hits:
                scenes.append(hits[0])
        wall_sources = []
        if scenes:
            front_id = {"lucky_champs": "champ_koi",
                        "sheep_year": "sheep_lantern",
                        "sheep_mengyun": "mengyun_fortune"}.get(THEME, "spring_sunny")
            front = sorted(glob.glob(os.path.join(WALLS, f"{front_id}_desktop_*.jpg")))
            home_src = front[0] if front else scenes[0]
            lock_src = home_src.replace("_desktop_3120_", "_mobile_1080x2340_")
            wall_sources.append(("home/bj.jpg", home_src))
            wall_sources.append(("lock/bj.jpg", lock_src))
            sd = os.path.join(PROJECT, "home", "scenes")
            os.makedirs(sd, exist_ok=True)
            for s in scenes:
                clean = re.sub(r"_0000\d+_$", "", os.path.splitext(os.path.basename(s))[0])
                shutil.copy(s, os.path.join(sd, clean + ".jpg"))  # 场景壁纸为摄影类JPG, 不伪装PNG
            print(f"  home/scenes/: {len(scenes)} 张场景壁纸")

    for dst, pattern in wall_sources:
        hits = sorted(glob.glob(pattern)) if not os.path.isfile(pattern) else [pattern]
        if hits:
            os.makedirs(os.path.join(PROJECT, os.path.dirname(dst)), exist_ok=True)
            wall_3120(hits[0], os.path.join(PROJECT, dst))
        else:
            print(f"  [缺] {dst}")

    if THEME == "four_seasons":
        write_weather_switch()

    if THEME == "panda_ski":
        live = os.path.join(SKIER_ASSETS, "panda_ski_live.mp4")
    else:
        pref = {"lucky_champs": "luckychamps_koi",
                "sheep_year": "sheepyear_lantern",
                "sheep_mengyun": "mengyun_fortune"}.get(THEME, "")
        cands = sorted(glob.glob(os.path.join(ROOT, "output", "deliver_demo",
                                              "live_wallpaper", "*.mp4")),
                       key=os.path.getmtime)
        if pref:
            named = [c for c in cands if os.path.basename(c).startswith(pref)]
            cands = named or cands
        live = cands[-1] if cands else None
    if live and os.path.isfile(live):
        vd = os.path.join(PROJECT, "home")
        os.makedirs(vd, exist_ok=True)
        for w, h in SPEC["home_video"]:
            video_wall(live, w, h, os.path.join(vd, f"video_{w}x{h}.mp4"))
    else:
        print("  [缺] 视频桌面源")

    aod_hits = sorted(glob.glob(os.path.join(HARMONY_ASSETS, "aod_display*.png")))
    if aod_hits:
        os.makedirs(os.path.join(PROJECT, "aod"), exist_ok=True)
        aod_bg(aod_hits[0], os.path.join(PROJECT, "aod", "bj.png"))
        write_aod_digits()
        write_aod_frames()
    else:
        print("  [缺] 熄屏显示背景")

    fa_cards()

    # 可交互桌面: 双击触发庆祝层(冠军=彩带 / 羊年=红包金雨 / 滑雪=雪花爆发 / 萌运=花瓣星雨)
    if THEME == "sheep_mengyun":
        hd3 = os.path.join(PROJECT, "home")
        os.makedirs(hd3, exist_ok=True)
        petal = Image.new("RGBA", (1080, 2340), (0, 0, 0, 0))
        pd = ImageDraw.Draw(petal)
        random.seed(33)
        pcols = [(255, 183, 197), (144, 214, 152), (255, 214, 130), (255, 250, 240)]
        for _ in range(150):
            x, y = random.randint(0, 1040), random.randint(0, 2300)
            w2, h2 = random.randint(10, 26), random.randint(8, 18)
            pd.ellipse([x, y, x + w2, y + h2],
                       fill=pcols[random.randint(0, 3)] + (random.randint(140, 220),))
        petal.save(os.path.join(hd3, "petal_burst.png"), optimize=True)
        print("  home/petal_burst.png (花瓣星雨层)")
    if THEME == "panda_ski":
        hd0 = os.path.join(PROJECT, "home")
        os.makedirs(hd0, exist_ok=True)
        snow = Image.new("RGBA", (1080, 2340), (0, 0, 0, 0))
        sdw = ImageDraw.Draw(snow)
        random.seed(11)
        for _ in range(180):
            x, y = random.randint(0, 1060), random.randint(0, 2320)
            r = random.randint(3, 16)
            sdw.ellipse([x, y, x + r * 2, y + r * 2],
                        fill=(255, 255, 255, random.randint(120, 220)))
        snow.save(os.path.join(hd0, "snow_burst.png"), optimize=True)
        print("  home/snow_burst.png (雪花爆发层)")
    if THEME in ("lucky_champs", "sheep_year"):
        hd = os.path.join(PROJECT, "home")
        os.makedirs(hd, exist_ok=True)
        conf = Image.new("RGBA", (1080, 2340), (0, 0, 0, 0))
        d = ImageDraw.Draw(conf)
        cols = ([(230, 57, 70), (255, 183, 77), (76, 175, 120),
                 (33, 150, 243), (255, 224, 178)] if THEME == "lucky_champs"
                else [(212, 30, 46), (255, 200, 90), (255, 240, 214),
                      (190, 24, 93), (255, 214, 90)])
        random.seed(7 if THEME == "lucky_champs" else 18)
        for _ in range(150):
            x, y = random.randint(0, 1040), random.randint(0, 2280)
            wd, ht = random.randint(14, 40), random.randint(6, 12)
            strip = Image.new("RGBA", (wd * 2, ht * 2), (0, 0, 0, 0))
            sd = ImageDraw.Draw(strip)
            sd.rounded_rectangle([0, 0, wd * 2 - 1, ht * 2 - 1], radius=ht,
                                 fill=cols[random.randint(0, 4)] + (230,))
            conf.alpha_composite(strip.rotate(random.randint(-60, 60), expand=True), (x, y))
        conf.save(os.path.join(hd, "confetti.png"), optimize=True)
        print("  home/confetti.png (彩带庆祝层)")
        write_interactive_script()
    copy_skin("notification_bg*.png", "skins/notification", "通知中心")
    copy_skin("control_bg*.png", "skins/control_center", "控制中心")
    copy_skin("earphone_popup_00001*.png", "skins/earphone", "耳机弹窗静态兜底")
    # 耳机弹窗背景图(规格: PNG 1440×1792 ≤4MB; 弹窗高度≥448px)
    ebj = os.path.join(HARMONY_ASSETS, f"earphone_bj_{THEME}.png")
    if os.path.isfile(ebj):
        ed = os.path.join(PROJECT, "skins", "earphone")
        os.makedirs(ed, exist_ok=True)
        shutil.copy(ebj, os.path.join(ed, "bj.png"))
        for old in ("bj.jpg", "bj.png"):
            fp = os.path.join(ed, old)
            if old == "bj.png" and os.path.isfile(fp):
                continue
            if os.path.isfile(fp):
                os.remove(fp)
        print(f"  skins/earphone/bj.png (PNG 1440×1792, 主题定制)")
    ev = None
    ep_pref = {"lucky_champs": ["luckychamps_epopup*.mp4"],
               "sheep_year": ["sheepyear_epopup*.mp4"],
               "sheep_mengyun": ["mengyun_epopup*.mp4"]}.get(THEME, [])
    for cand in ep_pref + ["earphone_popup.mp4"]:
        hits = sorted(glob.glob(os.path.join(HARMONY_ASSETS, cand)))
        if hits:
            ev = hits[-1]
            break
    if ev:
        ed = os.path.join(PROJECT, "skins", "earphone")
        os.makedirs(ed, exist_ok=True)
        shutil.copy(ev, os.path.join(ed, "earphone.mp4"))
        print(f"  skins/earphone/earphone.mp4 ({os.path.basename(ev)})")
    else:
        print("  [缺] skins/earphone/earphone.mp4")
    ec = None
    ec_pref = {"lucky_champs": ["luckychamps_echarge*.mp4"],
               "sheep_year": ["sheepyear_echarge*.mp4"],
               "sheep_mengyun": ["mengyun_echarge*.mp4"]}.get(THEME, [])
    for cand in ec_pref + ["earphone_charge.mp4"]:
        hits = sorted(glob.glob(os.path.join(HARMONY_ASSETS, cand)))
        if hits:
            ec = hits[-1]
            break
    if ec:
        ed = os.path.join(PROJECT, "skins", "earphone")
        os.makedirs(ed, exist_ok=True)
        shutil.copy(ec, os.path.join(ed, "earphone_charge.mp4"))
        print(f"  skins/earphone/earphone_charge.mp4 (耳机充电动画)")
    for v in ("charge.mp4", "turbo.mp4"):
        vp = os.path.join(HARMONY_ASSETS, v)
        if os.path.isfile(vp):
            cd = os.path.join(PROJECT, "skins", "charge")
            os.makedirs(cd, exist_ok=True)
            shutil.copy(vp, os.path.join(cd, v))
    # 耳机充电动画(好运冠军团新增)
    ecg = os.path.join(HARMONY_ASSETS, "earphone_charge.mp4")
    if os.path.isfile(ecg):
        ed2 = os.path.join(PROJECT, "skins", "earphone")
        os.makedirs(ed2, exist_ok=True)
        shutil.copy(ecg, os.path.join(ed2, "earphone_charge.mp4"))
    # 动态锁屏(视频主题)
    lock_src = {"lucky_champs": "luckychamps_lock",
                "sheep_year": "sheepyear_lock",
                "sheep_mengyun": "mengyun_star_lock"}.get(THEME)

    lock_video = None
    if lock_pref := lock_src:
        lv = sorted(glob.glob(os.path.join(ROOT, "output", "deliver_demo",
                                           "live_wallpaper", lock_pref + "*.mp4")),
                    key=os.path.getmtime)
        lock_video = lv[-1] if lv else None
    elif THEME == "panda_ski":
        lock_video = os.path.join(SKIER_ASSETS, "panda_ski_live.mp4")
    if lock_video and os.path.isfile(lock_video):
        ld = os.path.join(PROJECT, "lock")
        os.makedirs(ld, exist_ok=True)
        video_wall(lock_video, 1080, 2340, os.path.join(ld, "video_1080x2340.mp4"))
    else:
        print("  [缺] 动态锁屏视频源")
    print("  skins/charge/: 视频" + ("charge+turbo" if os.path.isfile(os.path.join(HARMONY_ASSETS, "turbo.mp4")) else "charge"))
    copy_skin("charging_anim*.png", "skins/charge", "充电动效")

    # 播控中心 / 音量条 / 文件夹: 用通知中心背景同风格替代位, 后续单独生成
    notif = os.path.join(PROJECT, "skins", "notification", "bj.png")
    for sub in ("play_control", "volume", "folder"):
        if os.path.isfile(notif):
            os.makedirs(os.path.join(PROJECT, "skins", sub), exist_ok=True)
            shutil.copy(notif, os.path.join(PROJECT, "skins", sub, "bj.png"))

    pv = os.path.join(PROJECT, "preview")
    os.makedirs(pv, exist_ok=True)
    cover_src = os.path.join(PROJECT, "home", "bj.png")
    if os.path.isfile(cover_src):
        wall = Image.open(cover_src)
    else:
        wall = Image.open(glob.glob(
            os.path.join(SKIER_ASSETS, "panda_wall_desktop*.png"))[0])
    cover = wall.copy()
    cover.thumbnail((600, 840), Image.LANCZOS)
    cover.convert("RGB").save(os.path.join(pv, "cover.jpg"), quality=90)
    sheet = os.path.join(ROOT, "output", "icons", "contact_sheet.png")
    if os.path.isfile(sheet):
        shutil.copy(sheet, os.path.join(pv, "detail_0.jpg").replace(".jpg", "_tmp.png"))
        Image.open(os.path.join(pv, "detail_0_tmp.png")).convert("RGB").save(
            os.path.join(pv, "detail_0.jpg"), quality=90)
        os.remove(os.path.join(pv, "detail_0_tmp.png"))
    theme_video = os.path.join(PROJECT, "home", "video_1080x2340.mp4")
    if os.path.isfile(theme_video):
        shutil.copy(theme_video, os.path.join(pv, "preview.mp4"))
    print("  preview: cover.jpg + detail_0.jpg + preview.mp4")
    write_charge_script()
    write_interactive_script()
    build_dark()
    # 官方对齐重构(icons三分目录 + aod官方包镜像 + lock/home JPG兜底): 必须最后执行
    subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts", "restructure_icons_aod.py"), THEME],
                   check=False)


if __name__ == "__main__":
    build()
    total = sum(len(fs) for _, _, fs in os.walk(PROJECT))
    print(f"\n工程根: {PROJECT}\n文件总数: {total}")
