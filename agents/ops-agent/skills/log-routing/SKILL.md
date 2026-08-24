---
name: log-routing
description: "Use when triaging HLK prod issues via ES logs."
---

# HLK 日志路由表

| 目标 | index | 关键字段 |
|---|---|---|
| HLK nginx 慢/错误 | logs-nginx_gateway_hlk* | request_path, status, request_time |
| HLK 应用日志 | logs-spring_logs_hlk* | message.level, message.logger, message.merchant_id |
| Admin nginx | nginx_gateway_admin* | request_uri（不是 request_path！） |

- 租户ID = URL 路径 {merchantId}；日志字段 message.merchant_id（=parent_shop_id）
- shop_id 是门店，user_id 是操作员
- 查询一律走 `python3 $PI_OPS_WS/scripts/es_query.py`，凭据已在 env

## 定位流程
1. 现象 → 判断 nginx 层还是应用层（慢=nginx 先查，报错=spring 先查）
2. es_query.py 查出 ERROR / 慢请求样本
3. 从 logger/stack_trace 拿类名 → 在 $HLK_REPO 只读搜代码定位行号
4. 输出格式（固定）：
   【关键错误】<error message>
   【代码定位】Class#method:line — <一句话原因>
