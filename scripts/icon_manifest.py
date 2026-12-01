#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
鸿蒙 HarmonyOS 5.0+ 必做图标清单（93 = 官方39 + 三方54）
数据来源: developer.huawei.com HarmonyOS 5.0主题设计指导及规范 (表4 及 5.1节)
          prompts/themeskill.yaml v3.0 与本文件保持同步

用途:
  - batch_icons.py 生成图标时读取 (icon_id → 中文名/palette 提示词)
  - build_hwt_official.py 打包 icons 嵌套zip时绑定 {harmonyos_pkg}.png
  - 任何脚本需要图标↔包名映射, 一律 import 本文件, 禁止再写死 Android 包名

鸿蒙原生包名 ≠ Android 包名 (微信: com.tencent.wechat 而非 com.tencent.mm)
confirmed=False 的包名尚未从官方文档核实, 打包时以 app_id.png 占位
"""

# ------------------------------------------------------------
# 官方系统图标 36 静态 (全部需要重新绘制, 保留官方中心识别元素的除外)
# ------------------------------------------------------------
OFFICIAL_STATIC_36 = {
    # icon_id: (中文名, 鸿蒙包名)
    "sys_ailife":      ("智慧生活", "com.huawei.hmos.ailife"),
    "sys_browser":     ("浏览器",   "com.huawei.hmos.browser"),
    "sys_calculator":  ("计算器",   "com.huawei.hmos.calculator"),
    "sys_calendar":    ("日历",     "com.huawei.hmos.calendar"),
    "sys_camera":      ("相机",     "com.huawei.hmos.camera"),
    "sys_clock":       ("时钟",     "com.huawei.hmos.clock"),
    "sys_clouddrive":  ("云空间",   "com.huawei.hmos.clouddrive"),
    "sys_dataclone":   ("手机克隆", "com.huawei.hmos.dataclone"),
    "sys_email":       ("电子邮件", "com.huawei.hmos.email"),
    "sys_files":       ("文件管理", "com.huawei.hmos.files"),
    "sys_finddevice":  ("查找设备", "com.huawei.hmos.finddevice"),
    "sys_health":      ("运动健康", "com.huawei.hmos.health"),
    "sys_hiskytone":   ("天际通",   "com.huawei.hmos.hiskytone"),
    "sys_meetime":     ("畅连",     "com.huawei.hmos.meetime"),
    "sys_notepad":     ("备忘录",   "com.huawei.hmos.notepad"),
    "sys_photos":      ("图库",     "com.huawei.hmos.photos"),
    "sys_remotectl":   ("遥控器",   "com.huawei.hmos.remotecontroller"),
    "sys_soundrec":    ("录音机",   "com.huawei.hmos.soundrecorder"),
    "sys_settings":    ("设置",     "com.huawei.hmos.settings"),
    "sys_simtool":     ("SIM工具",  "com.huawei.hmos.simtoolkits"),
    "sys_tips":        ("玩机技巧", "com.huawei.hmos.tips"),
    "sys_vmall":       ("华为商城", "com.huawei.hmos.vmall"),
    "sys_wallet":      ("华为钱包", "com.huawei.hmos.wallet"),
    "sys_appgallery":  ("应用市场", "com.huawei.hmsapp.appgallery"),
    "sys_books":       ("华为阅读", "com.huawei.hmsapp.books"),
    "sys_compass":     ("指南针",   "com.huawei.hmsapp.compass"),
    "sys_gamecenter":  ("游戏中心", "com.huawei.hmsapp.gamecenter"),
    "sys_himovie":     ("华为视频", "com.huawei.hmsapp.himovie"),
    "sys_litegames":   ("小游戏",   "com.huawei.hmsapp.litegames"),
    "sys_music":       ("音乐",     "com.huawei.hmsapp.music"),
    "sys_theme":       ("主题",     "com.huawei.hmsapp.thememanager"),
    "sys_weather":     ("天气",     "com.huawei.hmsapp.totemweather"),
    "sys_myhuawei":    ("我的华为", "com.huawei.hmos.myhuawei"),
    "sys_contacts":    ("电话",     "com.ohos.contacts"),
    "sys_mms":         ("信息",     "com.ohos.mms"),
    "sys_contactsm":   ("联系人",   "com.ohos.contacts.EntryAbility"),
}

# ------------------------------------------------------------
# 官方实时图标 3 件 (时钟三层, 由 sys_clock 素材切层产出)
# ------------------------------------------------------------
OFFICIAL_REALTIME_3 = {
    "ic_deskclock_background.png": "背景层",
    "ic_deskclock_hour.png":       "时针",
    "ic_deskclock_second.png":     "秒针",
}
REALTIME_SOURCE = "sys_clock"  # 切层素材来源
REALTIME_PKG = "com.huawei.hmos.calendar"

# ------------------------------------------------------------
# 三方图标 54 (29 个包名已核实 + 25 个候补)
# ------------------------------------------------------------
# 全部 confirmed: icon_id → (中文名, 鸿蒙包名)
THIRD_PARTY_CONFIRMED_29 = {
    "wechat":      ("微信",         "com.tencent.wechat"),
    "qq":          ("QQ",           "com.tencent.mqq"),
    "alipay":      ("支付宝",       "com.alipay.mobile.client"),
    "douyin":      ("抖音",         "com.ss.hm.ugc.aweme"),
    "kuaishou":    ("快手",         "com.kuaishou.hmapp"),
    "qqbrowser":   ("QQ浏览器",     "com.tencent.mtthm"),
    "qqmusic":     ("QQ音乐",       "com.tencent.hm.qqmusic"),
    "taobao":      ("淘宝",         "com.taobao.taobao4hmos"),
    "pinduoduo":   ("拼多多",       "com.xunmeng.pinduoduo.hos"),
    "jd":          ("京东",         "com.jd.hm.mall"),
    "baidu":       ("百度",         "com.baidu.baiduapp"),
    "baidumap":    ("百度地图",     "com.baidu.hmmap"),
    "amap":        ("高德地图",     "com.amap.hmapp"),
    "meituan":     ("美团",         "com.sankuai.hmeituan"),
    "weibo":       ("微博",         "com.sina.weibo.stage"),
    "bilibili":    ("哔哩哔哩",     "yylx.danmaku.bili"),
    "toutiao":     ("今日头条",     "com.ss.hm.article.news"),
    "xigua":       ("西瓜视频",     "com.ss.hm.article.video"),
    "xiaohongshu": ("小红书",       "com.xingin.xhs_hos"),
    "tencentvideo":("腾讯视频",     "com.tencent.videohm"),
    "iqiyi":       ("爱奇艺",       "com.qiyi.video.hmy"),
    "youku":       ("优酷视频",     "com.youku.next"),
    "kugou":       ("酷狗音乐",     "com.kugou.hmmusic"),
    "dingtalk":    ("钉钉",         "com.dingtalk.hmos"),
    "fanqie":      ("番茄免费小说", "com.dragon.read.next"),
    "wps":         ("WPS移动版",    "cn.wps.mobileoffice.hap"),
    "icbc":        ("中国工商银行", "com.icbc.harmonyclient"),
    "ccb":         ("中国建设银行", "com.ccb.mobilebank.hm"),
    "abc":         ("中国农业银行", "com.bankabc.openharmonyapp.release"),
}

# 候补 25: icon_id → (中文名, 待核实的鸿蒙包名或 None)
# 包名核对途径: Theme Studio Pro 图标选择器内置清单
THIRD_PARTY_PENDING_25 = {
    "neteasemusic":   ("网易云音乐", None),
    "boc":            ("中国银行",   None),
    "cmb":            ("招商银行",   None),
    "bocom":          ("交通银行",   None),
    "psbc":           ("邮储银行",   None),
    "unionpay":       ("云闪付",     None),
    "ctrip":          ("携程旅行",   None),
    "rail12306":      ("铁路12306",  None),
    "didi":           ("滴滴出行",   None),
    "eleme":          ("饿了么",     None),
    "dianping":       ("大众点评",   None),
    "meituanwaimai":  ("美团外卖",   None),
    "wuba":           ("58同城",     None),
    "xianyu":         ("闲鱼",       None),
    "suning":         ("苏宁易购",   None),
    "vipshop":        ("唯品会",     None),
    "dewu":           ("得物",       None),
    "baidunetdisk":   ("百度网盘",   None),
    "tencentmeeting": ("腾讯会议",   None),
    "feishu":         ("飞书",       None),
    "neteaseNews":    ("网易新闻",   None),
    "tencentNews":    ("腾讯新闻",   None),
    "ucbrowser":      ("UC浏览器",   None),
    "jianying":       ("剪映",       None),
    "meitu":          ("美图秀秀",   None),
}

# 已有但不在必做清单的备用图标 (游戏类, 审核清单外可做加分项)
SPARE_ICONS = {
    "honorofkings": ("王者荣耀", "com.tencent.tmgp.sgame"),       # Android 包名, 鸿蒙包待核
    "yuanmeng":     ("元梦之星", "com.tencent.tmgp.yuanmengzx"),  # Android 包名, 鸿蒙包待核
    "zhihu":        ("知乎",     None),
}


def all_icons():
    """返回 icon_id → (中文名, 包名, confirmed, category) 的完整93清单"""
    out = {}
    for k, v in OFFICIAL_STATIC_36.items():
        out[k] = (v[0], v[1], True, "official_static")
    for k, v in THIRD_PARTY_CONFIRMED_29.items():
        out[k] = (v[0], v[1], True, "third_party")
    for k, v in THIRD_PARTY_PENDING_25.items():
        out[k] = (v[0], v[1], False, "third_party")
    return out


def count_check():
    """官方规范数量自检: 官方39 + 三方54 = 93"""
    official = len(OFFICIAL_STATIC_36) + len(OFFICIAL_REALTIME_3)
    third = len(THIRD_PARTY_CONFIRMED_29) + len(THIRD_PARTY_PENDING_25)
    assert official == 39, f"官方图标应为39, 实际{official}"
    assert third == 54, f"三方图标应为54, 实际{third}"
    return {"official": official, "third_party": third, "total": official + third}


if __name__ == "__main__":
    import json
    print(json.dumps(count_check(), ensure_ascii=False, indent=2))
    total = sum(1 for _, _, c, _ in all_icons().values() if c)
    print(f"包名已核实: {total}/93")
