#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""好运冠军团 · 换肤素材批量生成（AOD/通知/控制/耳机弹窗/耳机充电/手机充电）"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfy_client as cc

FELT = "手工针毡羊毛毡质感，毡面细密纤维，细微针脚，柔和窗光浅景深，颜色温柔低饱和，边缘微微起毡"

# (label, prefix, width, height, prompt, negative)
TASKS = [
    ("aod_landscape", "harmonyos/aod_display", 1440, 896,
     "极简暗黑熄屏显示设计，横版构图。纯黑背景中央，一只圆滚滚毛绒垂耳兔运动员剪影占据画面中心一半以上，"
     "胸前挂一枚发光金牌，头顶环绕冠军星环与四叶草光点，仅有暖金色荧光轮廓线，极简克制高级感。无文字，无水印。",
     "彩色，明亮，复杂，杂乱，文字，水印，浅色背景"),
    ("notification", "harmonyos/notification_bg", 1088, 2336,
     f"鸿蒙通知中心换肤背景，竖版满版构图。薄荷运动场绿到奶油白的柔和渐变，顶部有运动场跑道线毛绒纹理弧形，"
     f"散落四叶草、小金牌、彩带刺绣装饰，整体柔和清新不抢眼。{FELT}。无文字，无水印。",
     "彩色过艳，复杂，杂乱，文字，水印，暗色"),
    ("control", "harmonyos/control_bg", 1088, 2336,
     f"鸿蒙控制中心换肤背景，竖版满版构图。深蓝冠军夜色到薄荷晨色的柔和渐变，散落毛毡质感的星星、"
     f"彩带卷与一枚暖金小奖杯刺绣，整体沉稳内敛带庆祝氛围。{FELT}。无文字，无水印。",
     "彩色过艳，复杂，杂乱，文字，水印，亮色"),
    ("earphone_popup", "harmonyos/earphone_popup_ls", 1440, 896,
     "鸿蒙耳机弹窗换肤背景，横版构图。奶白奶油色调柔和渐变，画面中央偏左一只圆滚滚毛绒耳机充电仓打开着，"
     "两只毛绒无线耳机卧在仓内，仓盖上蹲着一只戴迷你金牌的毛绒小黄鸟，周围环绕彩带、四叶草与音符刺绣装饰。"
     f"{FELT}。无文字，无水印，无字母。",
     "彩色过艳，复杂，杂乱，文字，水印"),
    ("earphone_charge", "harmonyos/earphone_charge_ls", 1440, 896,
     "鸿蒙耳机充电动画背景，横版构图。奶白奶油色调柔和背景，画面中央偏左一只圆滚滚毛绒耳机充电仓闭合着，"
     "仓面亮起一枚暖金色的充电闪电徽章，徽章外圈是四叶草光环，仓边绕一圈幸运红绳，"
     "泡泡与星星粒子轻盈漂浮。无文字，无水印，无字母。",
     "彩色过艳，复杂，杂乱，文字，水印"),
    ("phone_charge", "harmonyos/phone_charge", 1088, 2336,
     "鸿蒙充电动效背景，竖版满版构图。深色背景中央圆滚滚毛绒垂耳兔运动员高举一只巨大的发光毛毡奖杯电池，"
     "电池充电条从空到满的暖金渐变光效，电池上系着幸运红绳，周围环绕彩带、四叶草与星星粒子，温暖治愈。无文字，无水印。",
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
        p[find(p, "KSampler")]["inputs"]["seed"] = 71000 + len(label)
        p[find(p, "SaveImage")]["inputs"]["filename_prefix"] = prefix
        t0 = time.time()
        try:
            item = cc.wait(cc.submit(p), timeout=900, verbose=False)
            print(f"  OK {label} ({time.time()-t0:.0f}s) {cc.outputs(item)[0][0]}")
        except Exception as e:
            print(f"  FAIL {label}: {str(e)[:100]}")


if __name__ == "__main__":
    main()
