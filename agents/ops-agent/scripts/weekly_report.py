#!/usr/bin/env python3
"""从 state.json 出工单周报：各阶段分布 + 每工单阶段耗时。Usage: weekly_report.py"""
import json, os, sys
from datetime import datetime

wf = os.environ.get("PI_WORKFLOWS_ROOT", os.path.expanduser("~/.pi/workspaces/pi-workflows"))
state = json.load(open(os.path.join(wf, "state.json")))
tickets = [t for t in state["tickets"].values() if not t["id"].startswith("sched:")]
stages = {}
for t in tickets: stages.setdefault(t["stage"], []).append(t)

print(f"## 工单周报（{datetime.now():%m-%d %H:%M}）\n")
print("| 阶段 | 数量 | 工单 |")
print("|---|---|---|")
order = ["picked", "confirmed", "developing", "done", "cased", "deployed"]
names = {"picked": "需求分析", "confirmed": "已确认", "developing": "开发中", "done": "审查通过", "cased": "已生成 Case", "deployed": "已部署"}
for st in order:
    ts = stages.get(st, [])
    if ts: print(f"| {names[st]} | {len(ts)} | {', '.join(t['id'] for t in ts)} |")

print("\n## 产物与验证\n")
for t in tickets:
    arts = t.get("artifacts") or {}
    if not arts: continue
    done = arts.get("done")
    if done: print(f"- {t['id']}: done={done.get('verdict')} ({done['at'][:10]})")
print(f"\n共 {len(tickets)} 单，{sum(1 for t in tickets if t['stage']=='deployed')} 已部署。")
