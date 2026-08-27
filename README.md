# pi-workflows

团队 Pi 智能体资产仓库。结构见 [ARCHITECTURE.md](../ARCHITECTURE.md)。

| 智能体 | 位置 | 入口 |
|---|---|---|
| Java 通用开发 | `_shared/` | `projects/<项目>/pi-<项目>` |
| HLK 开发 | `projects/hlk-be-parent/` | `pi-hlk` |
| 线上排查 | `agents/ops-agent/` | `pi-ops` + `/triage` |
| 工单监控 | 同上 | `launchctl load ~/Library/LaunchAgents/com.pi.ticket-watch.plist` |

接入：`./install.sh` → 填 `.env`（模板 `.env.example`）。

## 新项目接入（通用流程）

`_shared/` 是通用层（状态机/角色/8 prompts/2 skills），新项目只需 3 个文件：

```
projects/<项目名>/
├── pi-<项目名>        # launcher：cp hlk 的改 6 个 env（repo/scope/分支/JDK/Jenkins）+ clone 段
├── workspace.json     # repo 远程、yunxiao space、MCP、skills
└── APPEND_SYSTEM.md   # 项目规约（Oracle/路径/命名等，AGENTS.md §八补 类似物）
```

`./install.sh` 自动 symlink 所有 `projects/*/pi-*` 到 `~/.local/bin`。

launcher 注入的项目变量：`PI_PROJECT_NAME / PI_WORKSPACE / PI_YUNXIAO_SCOPES（scope名:工单前缀:spaceId）/ PI_MAIN_BRANCH / PI_DEVELOP_BRANCH / PI_JDK_HOME / PI_JENKINS_URL`。凭据走 `.env`（仓库外）。
