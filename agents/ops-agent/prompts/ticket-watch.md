---
description: 缺陷增量归类（一次性执行）
---
Classify new Yunxiao defects: `$ARGUMENTS` (JSON 列表).
For each: 读缺陷标题/描述 → 用 yunxiao_read.py 查关联需求 → 按模块归类(customer/mall/stock/push...) + 判断是否关联在途 feature 分支。
输出：每缺陷一行「SN | 标题 | 模块 | 关联需求/分支 | 建议处理人」。只读，不写回云效。
