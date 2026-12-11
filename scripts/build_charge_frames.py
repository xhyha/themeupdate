#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""喜气羊羊充电动画(确定性):
   原画构图不变(小羊举灯笼电池过头顶); 电量窗口自下而上点亮 0%→100%
   输出 frames/frame_0001..0121.png → charge.mp4(30fps) / turbo.mp4(60fps 2×速)"""
import os, glob, math, random
from PIL import Image, ImageDraw, ImageFilter

SRC_ART = sorted(glob.glob('/root/ComfyUI/output/harmonyos/phone_charge_*.png'),
                 key=os.path.getmtime)[-1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'output', 'theme_studio', 'sheep_year', 'skins', 'charge', 'frames')
os.makedirs(OUT, exist_ok=True)
WIN = (395, 895, 695, 1332)          # 电量窗口(标定)
TOTAL, FILL_FRAMES = 121, 100

art = Image.open(SRC_ART).convert('RGB')
W, H = art.size

# 0% 基底: 窗口压暗去饱和
base = art.copy()
wx0, wy0, wx1, wy1 = WIN
win_crop = art.crop(WIN)
dark = win_crop.point(lambda v: int(v * 0.22))
dmask = Image.new('L', win_crop.size, 0)
ImageDraw.Draw(dmask).rounded_rectangle(
    [4, 4, win_crop.width - 5, win_crop.height - 5], radius=30, fill=255)
dmask = dmask.filter(ImageFilter.GaussianBlur(4))
base.paste(dark, (wx0, wy0), dmask)

# 100% 满电帧素材: 原画窗口(自带金色分段)
full = art.copy()

def render(idx):
    pct = min(1.0, idx / FILL_FRAMES)
    frame = base.copy()
    # 点亮擦除: 自底部向上露出原画金色
    h = int((wy1 - wy0 - 8) * pct)
    if h > 2:
        region = art.crop((wx0 + 3, wy1 - 4 - h, wx1 - 3, wy1 - 4))
        m = Image.new('L', region.size, 0)
        dm = ImageDraw.Draw(m)
        dm.rounded_rectangle([0, 0, region.width - 1, region.height - 1],
                             radius=24, fill=255)
        dm.rectangle([0, 0, region.width, 8], fill=0)   # 底缘羽化
        m = m.filter(ImageFilter.GaussianBlur(3))
        frame.paste(region, (wx0 + 3, wy1 - 4 - h), m)
    # 光晕随电量增强
    cx, cy = (wx0 + wx1) // 2, (wy0 + wy1) // 2
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gr = int(120 + 140 * pct)
    gd.ellipse([cx - gr, cy - gr, cx + gr, cy + gr],
               fill=(255, 190, 100, int(20 + 60 * pct)))
    glow = glow.filter(ImageFilter.GaussianBlur(50))
    frame.paste(glow, (0, 0), glow)
    # 满电星光
    if pct >= 0.995:
        rnd = random.Random(idx)
        dd = ImageDraw.Draw(frame, 'RGBA')
        for _ in range(12):
            ang = rnd.random() * 6.283
            dist = rnd.randint(140, 400)
            x, y = cx + int(dist * math.cos(ang)), cy + int(dist * math.sin(ang))
            r = rnd.randint(2, 5)
            dd.ellipse([x-r, y-r, x+r, y+r],
                       fill=(255, 226, 160, rnd.randint(150, 235)))
    return frame

for i in range(TOTAL):
    render(i).save(os.path.join(OUT, f'frame_{i+1:04d}.png'))
    if (i + 1) % 20 == 0:
        print(f'  帧 {i+1}/{TOTAL}')
print(f'完成 {TOTAL} 帧')
