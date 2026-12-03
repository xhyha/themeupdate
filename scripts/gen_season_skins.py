#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""四季物语 · 鸿蒙换肤素材批量生成（AOD/通知中心/控制中心/耳机弹窗/充电动效）"""
import json
import os
import sys
import time

import argparse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import comfy_client as cc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FELT = "手工针毡羊毛毡质感，毡面细密纤维，细微针脚，柔和窗光，颜色温柔低饱和，边缘微微起毡"

TASKS = [
    ("aod_display", "harmonyos/aod_display",
     "极简暗黑熄屏显示设计，横版构图。纯黑深色背景，画面中央是一只蜷成圆月的毛绒小动物剪影，"
     "仅有柔和的青绿色荧光轮廓线，轮廓线旁环绕四枚极简四季小徽记：樱花、向日葵、枫叶、雪花，"
     "几点暖黄星光点缀，极简克制高级感。无文字，无水印。",
     "彩色，明亮，复杂，杂乱，文字，水印，浅色背景"),
    ("notification_bg", "harmonyos/notification_bg",
     f"鸿蒙通知中心换肤背景，竖版满版构图。奶油米色调的柔和模糊背景，顶部有四季花圃毛绒纹理渐变，"
     f"散落着樱花瓣、小雪花、枫叶和星星刺绣装饰，整体柔和清新不抢眼。{FELT}。无文字，无水印。",
     "彩色过艳，复杂，杂乱，文字，水印，暗色"),
    ("control_bg", "harmonyos/control_bg",
     f"鸿蒙控制中心换肤背景，竖版满版构图。深蓝夜空到浅蓝晨雾的柔和渐变，"
     f"散落着毛毡质感的雪花、星子与一轮暖黄小月亮刺绣，整体沉稳内敛。{FELT}。无文字，无水印。",
     "彩色过艳，复杂，杂乱，文字，水印，亮色"),
    ("earphone_popup", "harmonyos/earphone_popup",
     f"鸿蒙耳机弹窗换肤背景，竖版构图。奶油米色柔和背景，中央上方悬浮一副毛绒无线耳机，"
     f"耳机是暖棕与奶油色调，周围环绕四季小花与音符刺绣装饰。{FELT}。无文字，无水印。",
     "彩色过艳，复杂，杂乱，文字，水印"),
    ("charging_anim", "harmonyos/charging_anim",
     f"鸿蒙充电动效背景，竖版满版构图。深色背景中央圆滚滚毛绒小熊怀抱一颗巨大的发光毛毡电池，"
     f"电池充电条从空到满的暖金渐变光效，周围环绕四季小物（樱花/海浪/枫叶/雪花）与星星粒子，温暖治愈。{FELT}。无文字，无水印。",
     "彩色过艳，复杂，杂乱，文字，水印"),
]


def find(p, cls):
    return [k for k, v in p.items() if v["class_type"] == cls][0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    only = ap.parse_args().only
    wall = json.load(open(os.path.join(ROOT, "workflows/api/wallpaper_mobile.json"), encoding="utf-8"))
    for label, prefix, prompt, neg in TASKS:
        if only and label != only:
            continue
        p = json.loads(json.dumps(wall))
        p[find(p, "TextEncodeQwenImage21")]["inputs"]["prompt"] = prompt
        p[find(p, "TextEncodeQwenImage21")]["inputs"]["negative_prompt"] = neg
        p[find(p, "KSampler")]["inputs"]["seed"] = 52000 + len(label)
        p[find(p, "SaveImage")]["inputs"]["filename_prefix"] = prefix
        t0 = time.time()
        try:
            item = cc.wait(cc.submit(p), timeout=900, verbose=False)
            outs = cc.outputs(item)
            print(f"  OK {label} ({time.time()-t0:.0f}s) {outs[0][0]}")
        except Exception as e:
            print(f"  FAIL {label}: {str(e)[:100]}")


if __name__ == "__main__":
    main()
