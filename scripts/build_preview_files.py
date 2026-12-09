#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""预览文件合规生成(官方5.0口径):
  封面图 960×1920 JPG(顶底80px无UI内容)
  详情图 1440×3120 JPG ≤20张: 详情图-熄屏显示/锁屏/桌面/图标/TWS耳机
  预览视频 1440×3120 ≤15s H.265建议
用法: python3 scripts/build_preview_files.py <theme_id>
"""
import os, sys, glob
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME = sys.argv[1] if len(sys.argv) > 1 else "sheep_year"
P = os.path.join(ROOT, "output", "theme_studio", THEME)
PV = os.path.join(P, "preview")
os.makedirs(PV, exist_ok=True)

def cover_960():
    """封面图 960×1920: 锁屏兜底等比铺满; 顶底80px为壁纸延伸(无UI元素)"""
    srcs = glob.glob(os.path.join(P, "lock", "bj.jpg")) + \
           sorted(glob.glob(os.path.join(ROOT, "output", "deliver", "wallpapers",
                                          "*_mobile_1080x2340.jpg")))
    if not srcs:
        print("  [缺] 封面源图")
        return
    im = Image.open(srcs[0]).convert("RGB")
    ar_t, ar_s = 960 / 1920, im.width / im.height
    if ar_s > ar_t:
        nh = int(im.height * (im.width / 960))
        im = im.resize((960, nh), Image.LANCZOS)
        top = (nh - 1920) // 2
        im = im.crop((0, top, 960, top + 1920))
    else:
        nw = int(im.height * (960 / 1920))
        im = im.resize((nw, 1920), Image.LANCZOS)
        x0 = (nw - 960) // 2
        im = im.crop((x0, 0, x0 + 960, 1920))
    im.save(os.path.join(PV, "cover.jpg"), quality=90)
    print(f"  preview/cover.jpg 960×1920")

def detail(name, src, size=(1440, 3120), pad_color=(12, 10, 10)):
    """详情图 1440×3120: 源图等比缩放居中, 余白纯深色"""
    im = Image.open(src).convert("RGB")
    ar_t, ar_s = size[0] / size[1], im.width / im.height
    if ar_s > ar_t:
        nw = size[0]
        nh = int(nw / ar_s)
    else:
        nh = size[1]
        nw = int(nh * ar_s)
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", size, pad_color)
    canvas.paste(im, ((size[0] - nw) // 2, (size[1] - nh) // 2))
    dst = os.path.join(PV, name)
    canvas.save(dst, quality=90)
    print(f"  preview/{name} {size[0]}×{size[1]}")

def main():
    # 封面
    cover_960()
    # 详情图(官方上传顺序: AOD→锁屏→桌面→图标→耳机弹窗)
    aod = sorted(glob.glob(os.path.join(P, "aod", "bj.png")))
    if aod:
        detail("详情图-熄屏显示.jpg", aod[0])
    lk = sorted(glob.glob(os.path.join(P, "lock", "bj.jpg")))
    if lk:
        detail("详情图-锁屏.jpg", lk[0])
    hm = sorted(glob.glob(os.path.join(P, "home", "bj.jpg")))
    if hm:
        detail("详情图-桌面.jpg", hm[0])
    sheet = sorted(glob.glob(os.path.join(ROOT, "output", "icons", "contact_sheet.png")))
    if sheet:
        detail("详情图-图标.jpg", sheet[0])
    epv = os.path.join(P, "skins", "earphone", "earphone.mp4")
    if os.path.isfile(epv):
        tmp = os.path.join(PV, "_epframe.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", epv,
                        "-vf", "select='eq(n,0)'", "-frames:v", "1", tmp], check=True)
        detail("详情图-TWS耳机.jpg", tmp)
        os.remove(tmp)
    # 预览视频: 沿用主题动态壁纸(≤15s 建议口径; 转H.264); 每主题专属源优先
    VIDEO_SRC = {
        "sheep_year": ["sheepyear_lantern_walk_1080x2340", "sheepyear_lantern_walk",
                       "sheepyear_lantern_fx_1080x2340", "sheepyear_lantern_fx"],
        "sheep_mengyun": ["mengyun_fortune_1080x2340", "mengyun_fortune"],
        "lucky_champs": ["luckychamps_koi_1080x2340", "luckychamps_koi"],
        "four_seasons": ["four_seasons_spring_1080x2340", "fourseasons_spring", "fourseasons"],
        "panda_ski": ["panda_ski_live"],
    }
    bases = [os.path.join(ROOT, "output", "deliver_demo", "live_wallpaper"),
             os.path.join(ROOT, "output", "theme_package", "assets_ski")]
    src = None
    for pref in VIDEO_SRC.get(THEME, []):
        for b in bases:
            hits = sorted(glob.glob(os.path.join(b, pref + "*.mp4")), key=os.path.getmtime)
            if hits:
                src = hits[-1]
                break
        if src:
            break
    if src is None:
        allv = []
        for b in bases:
            allv += glob.glob(os.path.join(b, "*.mp4"))
        src = max(allv, key=os.path.getmtime) if allv else None
    if src:
        dst = os.path.join(PV, "preview.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src,
                        "-vf", "scale=1440:3120:flags=lanczos,fps=30",
                        "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", dst], check=True)
        print(f"  preview/preview.mp4 (源: {os.path.basename(src)})")

if __name__ == "__main__":
    import subprocess
    main()
