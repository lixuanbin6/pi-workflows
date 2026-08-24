---
description: 线上问题排查（只读）
---
Triage prod issue: `$ARGUMENTS` (现象描述，可含时间窗/租户ID/接口)。

Load /skill:log-routing first. Then:
1. 解析输入 → 服务(HLK/admin) + 时间窗(默认15m) + 租户/接口
2. 用 es_query.py 查日志（先按路由表选 index）
3. 从 stack_trace/logger 定位代码：在 $HLK_REPO grep 类名，只读
4. 只报关键错误 + 代码定位（Class#method:line + 一句话原因），不要过程叙述

Read-only. 不改代码、不触发任何生产操作。
