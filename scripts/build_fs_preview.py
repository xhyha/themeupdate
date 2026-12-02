#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""四季物语 · 在线预览页构建（缩略图 + 季节标签切换 + 手机壳模拟）"""
import glob
import os
import shutil

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "output", "theme_package")
ASSETS = os.path.join(PKG, "fs_assets")
WALLS = os.path.join(ROOT, "output", "deliver", "wallpapers")
ICONS = os.path.join(ROOT, "output", "deliver", "icons", "256")
FS = os.path.join(ROOT, "output", "theme_studio", "four_seasons")

SCENES = [
    ("spring", "春", [("sunny", "晴"), ("rain", "雨")]),
    ("summer", "夏", [("sunny", "晴"), ("thunder", "雷雨")]),
    ("autumn", "秋", [("sunny", "晴"), ("foggy", "雾")]),
    ("winter", "冬", [("snowy", "雪"), ("clear", "晴")]),
]
ICON_SHOW = ["com.tencent.wechat", "com.tencent.mqq", "com.alipay.mobile.client",
             "com.taobao.taobao4hmos", "com.jd.hm.mall", "com.ss.hm.ugc.aweme",
             "com.baidu.baiduapp", "com.amap.hmapp", "com.sina.weibo.stage",
             "yylx.danmaku.bili", "com.xingin.xhs_hos", "com.huawei.hmos.settings",
             "com.huawei.hmos.photos", "com.huawei.hmos.clock", "com.huawei.hmos.weather",
             "com.huawei.hmsapp.thememanager"]


def find_wall(sid, kind):
    hits = sorted(glob.glob(os.path.join(WALLS, f"{sid}_{kind}_*.jpg")))
    return hits[0] if hits else None


def thumb(src, dst, size, quality=82):
    im = Image.open(src).convert("RGB")
    im.thumbnail(size, Image.LANCZOS)
    im.save(dst, quality=quality)
    return dst


def main():
    os.makedirs(ASSETS, exist_ok=True)
    # 场景缩略图
    for season, _cn, weathers in SCENES:
        for w, _wn in weathers:
            sid = f"{season}_{w}"
            d = find_wall(sid, "desktop")
            m = find_wall(sid, "mobile")
            if d:
                thumb(d, os.path.join(ASSETS, f"{sid}_d.jpg"), (1200, 1200))
            if m:
                thumb(m, os.path.join(ASSETS, f"{sid}_m.jpg"), (390, 840))
    # AOD / 深色 / 卡片 / 图标 / 视频
    aod = sorted(glob.glob(os.path.join(FS, "aod", "bj.png")))
    if aod:
        thumb(aod[0], os.path.join(ASSETS, "aod.jpg"), (810, 558))
    for rel, out, size in (("dark/home/bj.png", "dark_home.jpg", (900, 900)),
                           ("dark/lock/bj.png", "dark_lock.jpg", (900, 900)),
                           ("home/bj.png", "home_light.jpg", (900, 900)),
                           ("lock/bj.png", "lock_light.jpg", (900, 900))):
        src = os.path.join(FS, rel)
        if os.path.isfile(src):
            thumb(src, os.path.join(ASSETS, out), size)
    for c in sorted(glob.glob(os.path.join(ROOT, "output", "deliver", "cards", "*.png"))):
        name = os.path.splitext(os.path.basename(c))[0]
        im = Image.open(c).convert("RGBA")
        bg = Image.new("RGBA", im.size, (245, 243, 238, 255))
        bg.alpha_composite(im)
        bg.thumbnail((360, 360), Image.LANCZOS)
        bg.convert("RGB").save(os.path.join(ASSETS, f"card_{name}.jpg"), quality=85)
    n_icons = 0
    for i, iid in enumerate(ICON_SHOW):
        hits = sorted(glob.glob(os.path.join(ICONS, f"{iid}*.png")))
        if hits:
            shutil.copy(hits[0], os.path.join(ASSETS, f"icon_{i}.png"))
            n_icons += 1
    vids = sorted(glob.glob(os.path.join(FS, "home", "video_1080x2340.mp4")))
    if vids:
        shutil.copy(vids[0], os.path.join(ASSETS, "wall_video.mp4"))

    html = """<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>四季物语 · 毛绒天气 — 主题预览</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:PingFang SC,Microsoft YaHei,sans-serif;background:#f6f3ee;color:#4a4038}
header{padding:28px 16px 10px;text-align:center}
h1{font-size:26px;font-weight:700;letter-spacing:2px}
header p{color:#9a8f83;margin-top:6px;font-size:13px}
.tabs{display:flex;justify-content:center;gap:10px;margin:18px 0 6px}
.tabs button{border:0;border-radius:999px;padding:9px 22px;font-size:15px;cursor:pointer;background:#e8e2d8;color:#7a6f62}
.tabs button.on{background:#4a4038;color:#fff}
.chips{display:flex;justify-content:center;gap:8px;margin:6px 0 14px}
.chips span{border-radius:999px;padding:5px 14px;font-size:13px;background:#efeae2;color:#8d8175;cursor:pointer}
.chips span.on{background:#c96f4a;color:#fff}
.hero{max-width:1100px;margin:0 auto;border-radius:18px;overflow:hidden;box-shadow:0 8px 30px rgba(74,64,56,.14)}
.hero img{width:100%;display:block}
.mock{display:flex;gap:34px;justify-content:center;align-items:flex-start;flex-wrap:wrap;margin:30px auto;max-width:1100px}
.phone{width:270px;border-radius:34px;border:9px solid #3a332c;background:#000;overflow:hidden;box-shadow:0 14px 40px rgba(0,0,0,.25)}
.phone img{width:100%;display:block}
.phone .bar{position:relative}
.phone .bar b{position:absolute;top:14px;left:0;right:0;text-align:center;color:#fff;font-size:34px;font-weight:300;text-shadow:0 1px 6px rgba(0,0,0,.45);font-family:Helvetica Neue}
.phone .bar i{position:absolute;top:10px;right:16px;color:#fff;font-size:12px;font-style:normal;text-shadow:0 1px 4px rgba(0,0,0,.4)}
.dock{display:grid;grid-template-columns:repeat(8,1fr);gap:10px;max-width:560px;margin:8px auto 30px;padding:14px;background:#fff;border-radius:16px}
.dock img{width:100%;border-radius:24%}
section{max-width:1100px;margin:26px auto;padding:0 8px}
section h2{font-size:17px;color:#7a6f62;margin-bottom:12px;font-weight:600}
.grid{display:flex;gap:12px;flex-wrap:wrap}
.grid img{border-radius:12px;box-shadow:0 4px 16px rgba(74,64,56,.12)}
.grid img.h{height:200px}
.grid img.w{width:100%;max-width:520px}
video{max-width:280px;border-radius:26px;box-shadow:0 14px 40px rgba(0,0,0,.25)}
.note{max-width:1100px;margin:10px auto 40px;color:#9a8f83;font-size:12px;text-align:center;line-height:1.8}
</style></head><body>
<header><h1>四季物语 · 毛绒天气</h1>
<p>手工针毡羊毛毡 · 季节 × 天气场景自适应 · HarmonyOS 5.0+ 主题工程预览</p></header>
<div class="tabs" id="tabs"></div>
<div class="chips" id="chips"></div>
<div class="hero"><img id="hero" src=""></div>
<div class="mock">
  <div class="phone"><div class="bar"><img id="mockM" src=""><b id="mockTime">9:41</b><i>5G ▮</i></div></div>
  <div class="phone"><div class="bar"><img id="mockD" src=""><b style="opacity:.0">9:41</b></div></div>
</div>
<section><h2>熄屏显示 · AOD（1080×744 · 数字时钟 120×192 系统绘制）</h2>
<div class="grid"><img class="w" id="aod" src="fs_assets/aod.jpg" style="max-width:720px"></div></section>
<section><h2>应用图标 · 93 全套按官方包名（节选 16）</h2><div class="dock" id="dock"></div></section>
<section><h2>百变卡片 · 2275px/格（4×4 / 2×4 / 2×2 / 1×2）</h2>
<div class="grid">
<img class="h" src="fs_assets/card_spring_kite.jpg"><img class="h" src="fs_assets/card_summer_beach.jpg">
<img class="h" src="fs_assets/card_autumn_acorn.jpg"><img class="h" src="fs_assets/card_winter_snowman.jpg">
</div></section>
<section><h2>视频桌面 · 春·晴（H.264 60fps · 直板/PuraX/两折叠 三分辨率）</h2>
<div class="grid"><video src="fs_assets/wall_video.mp4" autoplay muted loop playsinline></video></div></section>
<p class="note">深色模式：dark/ 镜像树 · 全素材尺寸与浅色一致<br>
工程目录 output/theme_studio/four_seasons/ · 图标 93 = 官方39 + 三方54 · 本页由 AI 主题工坊生成</p>
<script>
const DATA = __DATA__;
const tabsEl = document.getElementById('tabs'), chipsEl = document.getElementById('chips');
let curSeason = 'spring', curWeather = 0;
function renderTabs(){
  tabsEl.innerHTML='';
  for (const s of DATA){
    const b=document.createElement('button');
    b.textContent=s.cn; b.className = s.id===curSeason?'on':'';
    b.onclick=()=>{curSeason=s.id; curWeather=0; renderTabs(); renderChips(); renderHero();};
    tabsEl.appendChild(b);
  }
}
function renderChips(){
  const s = DATA.find(x=>x.id===curSeason);
  chipsEl.innerHTML='';
  s.weathers.forEach((w,i)=>{
    const sp=document.createElement('span');
    sp.textContent=w.cn; sp.className = i===curWeather?'on':'';
    sp.onclick=()=>{curWeather=i; renderChips(); renderHero();};
    chipsEl.appendChild(sp);
  });
}
function renderHero(){
  const s = DATA.find(x=>x.id===curSeason);
  const w = s.weathers[curWeather];
  document.getElementById('hero').src = `fs_assets/${s.id}_${w.id}_d.jpg`;
  document.getElementById('mockM').src = `fs_assets/${s.id}_${w.id}_m.jpg`;
}
renderTabs(); renderChips(); renderHero();
const icons = __ICONS__;
const dock = document.getElementById('dock');
icons.forEach(p=>{const im=document.createElement('img'); im.src='fs_assets/'+p; dock.appendChild(im);});
</script></body></html>"""
    data = [{"id": s, "cn": cn, "weathers": [{"id": w, "cn": wn} for w, wn in ws]}
            for s, cn, ws in SCENES]
    icon_files = [f"icon_{i}.png" for i in range(n_icons)]
    out = html.replace("__DATA__", str(data)).replace("__ICONS__", str(icon_files))
    with open(os.path.join(PKG, "fs_preview.html"), "w", encoding="utf-8") as f:
        f.write(out)
    size = sum(os.path.getsize(os.path.join(ASSETS, f)) for f in os.listdir(ASSETS))
    print(f"预览页: output/theme_package/fs_preview.html")
    print(f"资产: {len(os.listdir(ASSETS))} 文件, {size/1e6:.1f}MB")


if __name__ == "__main__":
    main()
