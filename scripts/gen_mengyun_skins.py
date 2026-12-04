#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""萌运羊羊 · 换肤素材批量生成（AOD/通知/控制/耳机弹窗/耳机充电/手机充电）"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfy_client as cc

FELT = "手工针毡羊毛毡质感，毡面细密纤维，细微针脚，柔和窗光浅景深，颜色温柔低饱和，边缘微微起毡"

TASKS = [
    ("aod_landscape", "harmonyos/aod_display", 1440, 896,
     "极简暗黑熄屏显示设计，横版构图。纯黑背景中央，一只圆滚滚毛绒小绵羊剪影占据画面中心一半以上，"
     "身畔一盏发光红灯笼与一串金色小星星，羊角卷卷的轮廓线用暖金色荧光勾勒，"
     "几点梅花瓣光点明灭，极简克制高级感。无文字，无水印。",
     "彩色，明亮，复杂，杂乱，文字，水印，浅色背景"),
    ("notification", "harmonyos/notification_bg", 1088, 2336,
     f"鸿蒙通知中心换肤背景，竖版满版构图。喜庆红到奶油白的柔和渐变，顶部有祥云与梅花毛绒纹理弧形，"
     f"散落小灯笼、金元宝、四叶草刺绣装饰，整体喜庆柔和。{FELT}。无文字，无水印。",
     "彩色过艳，复杂，杂乱，文字，水印，暗色"),
    ("control", "harmonyos/control_bg", 1088, 2336,
     f"鸿蒙控制中心换肤背景，竖版满版构图。深红夜色到暖金晨色的柔和渐变，"
     f"散落毛毡质感的流星尾迹、四叶草与一串小风车刺绣，整体沉稳内敛带年味。{FELT}。无文字，无水印。",
     "彩色过艳，复杂，杂乱，文字，水印，亮色"),
    ("earphone_popup", "harmonyos/earphone_popup", 1440, 896,
     "鸿蒙耳机弹窗换肤背景，横版构图。奶白奶油色调柔和渐变，画面中央偏左一只圆滚滚毛绒小绵羊趴在"
     "打开的毛绒耳机充电仓旁好奇张望，两只毛绒无线耳机卧在仓内，仓盖上挂着迷你红灯笼，"
     "周围环绕梅花、金元宝与音符刺绣装饰。无文字，无水印，无字母。",
     "彩色过艳，复杂，杂乱，文字，水印"),
    ("earphone_charge", "harmonyos/earphone_charge", 1440, 896,
     "鸿蒙耳机充电动画背景，横版构图。奶白奶油色调柔和背景，画面中央偏左一只闭合的圆滚滚毛绒耳机充电仓，"
     "仓面亮起一枚暖金色充电闪电徽章，徽章外圈是四叶草光环，仓边绕着一圈锦鲤小旗，"
     "泡泡与金色星星粒子轻盈漂浮。无文字，无水印，无字母。",
     "彩色过艳，复杂，杂乱，文字，水印"),
    ("phone_charge", "harmonyos/phone_charge", 1088, 2336,
     "鸿蒙充电动效背景，竖版满版构图。深色新春夜色背景中央，圆滚滚毛绒小绵羊高举一只巨大的发光毛毡灯笼造型电池，"
     "电池充电条从空到满的暖金渐变光效，电池提梁上挂着锦鲤纸鸢，周围环绕四叶草、流星与星星粒子，温暖喜庆。无文字，无水印。",
     "彩色过艳，复杂，杂乱，文字，水印"),
]


def find(p, cls):
    return [k for k, v in p.items() if v["class_type"] == cls][0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    wall = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                       "workflows/api/wallpaper_mobile.json"), encoding="utf-8"))
    for label, prefix, w, h, prompt, neg in TASKS:
        if args.only and label != args.only:
            continue
        p = json.loads(json.dumps(wall))
        p[find(p, "EmptyLatentImage")]["inputs"].update(width=w, height=h)
        p[find(p, "TextEncodeQwenImage21")]["inputs"]["prompt"] = prompt
        p[find(p, "TextEncodeQwenImage21")]["inputs"]["negative_prompt"] = neg
        p[find(p, "KSampler")]["inputs"]["seed"] = 82000 + len(label)
        p[find(p, "SaveImage")]["inputs"]["filename_prefix"] = prefix
        t0 = time.time()
        try:
            item = cc.wait(cc.submit(p), timeout=900, verbose=False)
            print(f"  OK {label} ({time.time()-t0:.0f}s) {cc.outputs(item)[0][0]}")
        except Exception as e:
            print(f"  FAIL {label}: {str(e)[:100]}")


if __name__ == "__main__":
    main()
