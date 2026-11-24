#!/usr/bin/env bash
# 隧道看门狗：每 5 分钟自检 trycloudflare 隧道；断线自动重启并更新地址文件。
# 启动: setsid bash scripts/tunnel_watchdog.sh &
# 最新地址始终写入: /root/huawei_theme_kit/output/tunnel_url.txt
URLFILE=/root/huawei_theme_kit/output/tunnel_url.txt
PORT=8900

get_url() { grep -oE "https://[a-z]+(-[a-z]+){2,4}\.trycloudflare\.com" /tmp/opencode/tunnel_wd.log 2>/dev/null | head -1; }

ensure_server() {
  curl -s -o /dev/null -m 5 "http://127.0.0.1:$PORT/" || {
    cd /root/huawei_theme_kit/output/theme_package
    setsid python3 -m http.server $PORT --bind 0.0.0.0 > /tmp/opencode/http.log 2>&1 &
    sleep 2
  }
}

while true; do
  ensure_server
  if ! pgrep -x cloudflared > /dev/null; then
    setsid cloudflared tunnel --url "http://127.0.0.1:$PORT" \
      --no-autoupdate --protocol http2 > /tmp/opencode/tunnel_wd.log 2>&1 &
    sleep 16
  fi
  URL=$(get_url)
  if [ -n "$URL" ]; then
    CODE=$(curl -s -o /dev/null -m 25 -w "%{http_code}" --range 0-200 \
      "$URL/preview_light.html" 2>/dev/null)
    if [ "$CODE" = "200" ]; then
      echo "$URL" > "$URLFILE"
    else
      # 隧道注册了但链路坏掉：换一条
      for pid in $(pgrep -x cloudflared); do kill $pid; done
      sleep 3
      setsid cloudflared tunnel --url "http://127.0.0.1:$PORT" \
        --no-autoupdate --protocol http2 > /tmp/opencode/tunnel_wd.log 2>&1 &
      sleep 16
      NEW=$(get_url); [ -n "$NEW" ] && echo "$NEW" > "$URLFILE"
    fi
  else
    # 没拿到 URL：重启隧道
    for pid in $(pgrep -x cloudflared); do kill $pid; done
    sleep 3
    setsid cloudflared tunnel --url "http://127.0.0.1:$PORT" \
      --no-autoupdate --protocol http2 > /tmp/opencode/tunnel_wd.log 2>&1 &
    sleep 16
    NEW=$(get_url); [ -n "$NEW" ] && echo "$NEW" > "$URLFILE"
  fi
  sleep 300
done
