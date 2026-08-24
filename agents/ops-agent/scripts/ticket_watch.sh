#!/bin/zsh
# 工单增量监控：云效搜缺陷 → diff state.json → 增量交 pi 归类 → 企微 webhook
set -e
WF="$HOME/.pi/workspaces/pi-workflows"
WS="$WF/agents/ops-agent"
STATE="$WS/state.json"
set -a; source "$WF/.env" 2>/dev/null || true; set +a
export PI_YUNXIAO_ORG PI_YUNXIAO_SPACE YUNXIAO_TOKEN

# 1. 搜 open 缺陷（标题含关键词时自行加 --details）
RAW=$(python3 "$WF/_shared/scripts/yunxiao_read.py" search "" --scope hlk --category Bug 2>/dev/null) || exit 0
[[ -z "$RAW" ]] && exit 0

# 2. 提 ID 集合 diff
IDS=$(echo "$RAW" | /usr/bin/python3 -c "import json,sys; d=json.load(sys.stdin); print('\n'.join(x['item']['serialNumber']+'|'+x['item']['subject'][:60] for x in d.get('matches',[]) if x.get('item',{}).get('serialNumber')))" 2>/dev/null) || IDS=""
[[ -z "$IDS" ]] && exit 0
SEEN=$(cat "$STATE" 2>/dev/null || echo '{"ids":[]}')
NEW=$(comm -13 <(echo "$SEEN" | /usr/bin/python3 -c "import json,sys;print('\n'.join(sorted(json.load(sys.stdin)['ids'])))") <(echo "$IDS" | sort))
[[ -z "$NEW" ]] && exit 0

# 3. pi 归类（一次性执行）
SUMMARY=$( "$WS/pi-ops" -q "运行 /ticket-watch：$NEW" 2>/dev/null || echo "归类失败，见日志" )

# 4. 企微群机器人
if [[ -n "${WECOM_WEBHOOK:-}" ]]; then
  curl -s -m 10 "$WECOM_WEBHOOK" -H 'Content-Type: application/json' \
    -d "$(printf '{"msgtype":"text","text":{"content":"【工单监控】新缺陷:\n%s"}}' "$SUMMARY")" >/dev/null || true
fi

# 5. 记 state
echo "$IDS" | /usr/bin/python3 -c "import json,sys; print(json.dumps({'ids':sorted(set(sys.stdin.read().split()))}))" > "$STATE"
