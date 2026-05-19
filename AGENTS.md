# Agents — 专用子任务代理

> 本文件定义可被 spawn 的专用 sub-agent。行为规则（Schema）见 [[CLAUDE.md]]。

---

## tk-exporter

- **用途**：从 TikTok Ads 后台自动导出昨日 GMV Max 创意报表
- **位置**：`tools/tiktok-ads-gmvmax-creative-exporter/`
- **运行方式**：
  ```bash
  cd tools/tiktok-ads-gmvmax-creative-exporter
  source .venv/bin/activate
  python export_gmvmax_creatives.py
  ```
- **前置条件**：需先完成首次 `assisted_login.py` 登录（验证码/2FA 手动处理），之后浏览器状态自动保存
- **输出**：`downloads/yyyy-MM-dd/` 下 .xlsx + .json
- **多账号**：编辑 `accounts.json`，每个账号配置 `id/name/url`

---

## wiki-linter

- **用途**：知识库健康检查（断链/孤儿/索引同步/内容矛盾）
- **规则参照**：`CLAUDE.md` → 工作流 → Lint
- **检查项**：
  - 断裂 wikilinks（指向不存在页面）
  - 孤儿页面（无入链）
  - index.md 与实际文件是否同步
  - 内容矛盾与过时信息
  - 值得新建的汇总/对比页
- **输出**：修复报告 + 追加 `wiki/log.md`

---

## qclaw-connector

- **用途**：QClaw AI Agent 连接本知识库 MCP Server
- **连接方式**：stdio MCP — `python3 .agents/servers/obsidian-vault/server.py`
- **Skill 文件**：`.agents/skills/connect-obsidian-mcp/agents/qclaw.md`
- **注册方式**：
  ```bash
  mcporter config add obsidian-vault --stdio \
    "python3 /Users/Zhuanz/Documents/Obsidian Vault/.agents/servers/obsidian-vault/server.py" \
    --env "OBSIDIAN_VAULT_PATH=/Users/Zhuanz/Documents/Obsidian Vault"
  ```
- **验证**：`mcporter call obsidian-vault.wiki_stats`

---

## notebooklm-exporter

- **用途**：批量导出 NotebookLM 笔记本源指南到 Obsidian
- **方式**：CDP 连接用户已有 Chrome（端口 9222），保留登录态
- **Skill**：已有 `/notebooklm-export` skill，此处为批量任务的 agent 封装

---

## google-flow-exporter

- **用途**：批量导出 Google Flow 内容（规划中）
- **方式**：CDP 连接真实 Chrome + Flow Automator 插件，避免反爬检测
- **状态**：⚠️ 方案已讨论，待实现

---

*本文件和 [[CLAUDE.md]] 共同构成知识库的 Agent 配置层。CLAUDE.md 管行为，AGENTS.md 管分工。*
