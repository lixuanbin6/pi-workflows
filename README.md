# pi-workflows

团队 Pi 智能体资产仓库。结构见 [ARCHITECTURE.md](../ARCHITECTURE.md)。

| 智能体 | 位置 | 入口 |
|---|---|---|
| Java 通用开发 | `_shared/` | `projects/<项目>/pi-<项目>` |
| HLK 开发 | `projects/hlk-be-parent/` | `pi-hlk` |
| 线上排查 | `agents/ops-agent/` | `pi-ops` + `/triage` |
| 工单监控 | 同上 | `launchctl load ~/Library/LaunchAgents/com.pi.ticket-watch.plist` |

接入：`./install.sh` → 填 `.env`（模板 `.env.example`）。
