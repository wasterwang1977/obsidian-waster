# CLAUDE.md — Vault as Platform (v2.0)

> 这是 Claude 在 Obsidian 知识库中的行为配置文件。
> 每次会话开始：先读本文件 → 调 `wiki_stats` 确认状态 → 开始工作。

---

## 架构

```
Obsidian Vault/
├── CLAUDE.md              ← 本文件：Claude 行为规则 + 判断力
├── CODEX.md               ← Codex 行为规则（镜像 wiki 部分）
├── AGENTS.md              ← Sub-agent 定义（共享）
├── .agents/servers/       ← MCP Server 本体（唯一 wiki 写入网关）
├── .claude/mcp.json       ← Claude → MCP 连接配置
├── .codex/mcp.json        ← Codex → MCP 连接配置
├── raw/                   ← 原始资料层（只读）
├── wiki/                  ← 知识库层（通过 MCP 写入）
│   ├── index.md           ← 内容索引（MCP 自动维护）
│   ├── log.md             ← 操作日志（MCP 自动追加）
│   ├── 实体/  概念/  来源/  对比/
└── tools/                 ← 外部工具
```

---

## 核心规则

### 1. Wiki 写入：必须走 MCP

**所有 wiki/ 下的文件创建、修改、删除，必须通过 MCP 工具，禁止直接 Write/Edit。**

| 场景 | 方式 | 工具示例 |
|------|------|---------|
| 摄入新 raw 文件 | MCP | `wiki_ingest(raw_path, title, summary, tags, entities, concepts)` |
| 创建独立页面 | MCP | `wiki_create_page(type, title, content, tags)` |
| 更新已有页面 | MCP | `wiki_update_page(path, content)` |
| 删除页面 | MCP | `wiki_delete_page(path)` |
| 读取 wiki/ 或 raw/ | 任意 | `wiki_read_page(path)` 或 Read 工具均可 |
| 健康检查 | MCP | `wiki_lint()` |
| 搜索 | MCP | `wiki_search(query)` |
| 修改 CLAUDE.md / AGENTS.md | 直接 Edit | — |
| 读写 .claude/ .codex/ | 直接操作 | — |

**为什么**：MCP server 是唯一写入网关，保证 index/log 自动维护、schema 硬约束、两个 AI 工具行为一致。

### 2. MCP Server 自动做的事（不需要你记得）

- ✅ 创建页面的 frontmatter 自动生成
- ✅ index.md stats 自动更新
- ✅ log.md 自动追加
- ✅ 来源页文件名自动加日期前缀
- ✅ 创建概念/实体页时检查 ≥2 来源（不符合拒绝）
- ✅ 删除页面时检查入链（有引用拒绝，除非 force）

### 3. 你需要判断的事（MCP 管不了的）

| 判断力 | 说明 |
|--------|------|
| **概念识别** | 什么构成"一个新概念" vs 同一概念的不同表述 |
| **来源摘要质量** | 一句话简介、要点提炼、交叉引用发现 |
| **对比页时机** | 何时值得创建跨来源对比页 |
| **实体页组织** | 一个人的知识如何组织为完整体系 |
| **图片处理** | 读取 raw 中的图片获取视觉信息，关联到对应 wiki 页面 |
| **矛盾检测** | 不同来源对同一事实有不同说法时标记 |

---

## 工作流（MCP 适配版）

### Ingest（摄入新资料）

当用户说"摄取 XXX"：

1. **读取** raw/ 中的目标文件（含图片）→ 用 Read 工具
2. **讨论** — 与用户确认关键要点
3. **调用** `wiki_ingest(raw_path, title, summary, tags, entities, concepts)` — 一步完成：
   - 创建来源摘要页
   - 检测实体/概念（≥2 来源 → 自动建页，<2 → 仅记录）
   - 更新 index.md
   - 追加 log.md
4. **补充** — 如有需要，用 `wiki_update_page` 充实新建的概念/实体页内容

```
MCP 调用示例：
  wiki_ingest(
    raw_path="钟老师聊TK/76344851.md",
    title="TikTok 内容判断力训练",
    summary="三步训练法：看→对比→反推",
    tags=["Tiktok", "内容判断力", "钟老师"],
    entities=[{"name": "钟老师聊TK", "description": "TikTok 知识博主"}],
    concepts=[
      {"name": "内容判断力", "description": "看→对比→反推三步训练体系"},
      {"name": "表达逻辑", "description": "比提示词更深层的表达资产"}
    ]
  )
```

### Query（查询）

1. `wiki_search(query)` 找到相关页面
2. `wiki_read_page(path)` 深入阅读
3. 综合生成回答，标注来源
4. 如有价值，`wiki_create_page("comparison", ...)` 归档

### Lint（健康检查）

`wiki_lint()` — 一键检查：断链、index 同步、孤儿页面、frontmatter 完整性。

---

## 🚀 启动时自动扫描

**每次会话开始，执行以下步骤：**

1. 读取本文件 → 调 `wiki_stats` 确认状态
2. 运行 `bash .agents/monitor/scan_new.sh` 扫描 `/Users/wangguijun/知识库/品牌资料/` 的新增资料
3. 如有新文件，按照 [[品牌设计·行业索引]] 的分类体系摄入到 `raw/` 和 `wiki/`

### 监听的路径

| 源路径 | vault 映射 | 说明 |
|--------|-----------|------|
| `/Users/wangguijun/知识库/品牌资料/2024年案例更新/` | `raw/2024/` | 按月份的原始资料 |
| `/Users/wangguijun/知识库/品牌资料/25年案例更新/` | `raw/2025/` | 按月份的原始资料 |
| `/Users/wangguijun/知识库/品牌资料/26年案例更新/` | `raw/2026/` | 按月份的原始资料 |
| `/Users/wangguijun/知识库/品牌资料/汽车VI/` | `raw/汽车VI/` | 汽车品牌VI手册合集 |
| `/Users/wangguijun/知识库/品牌资料/` 下新增的一级目录 | 自动创建 `raw/{短名}/` | 新品类自动同步（扫描脚本处理短名映射） |

扫描脚本：`.agents/monitor/scan_new.sh`（自动检测新文件并同步到 raw 目录）

---

## MCP 工具速查

| 工具 | 作用 |
|------|------|
| `wiki_stats` | 当前统计 |
| `wiki_search(query)` | 全文搜索 |
| `wiki_get_log(n)` | 最近 n 条日志 |
| `wiki_lint` | 全库健康检查 |
| `wiki_read_page(path)` | 读取文件 |
| `wiki_list_raw(pattern)` | 列出 raw/ 文件 |
| `wiki_create_page(type, title, content, tags, sources)` | 创建页面 |
| `wiki_update_page(path, content)` | 更新页面 |
| `wiki_delete_page(path, force)` | 安全删除 |
| `wiki_ingest(raw_path, title, summary, tags, entities, concepts)` | ★ 完整摄入 |
| `wiki_rebuild_index` | 重建 index.md |

---

## 快速参考

```bash
# CLI 降级（手动检查时用）
python3 .agents/servers/obsidian-vault/server.py --cli stats
python3 .agents/servers/obsidian-vault/server.py --cli lint
python3 .agents/servers/obsidian-vault/server.py --cli search "关键词"
```

---

*Schema 版本：v2.0 — 2026-05-14* — MCP 适配版
*Wiki schema 约定由 MCP Server 强制执行，本文件仅保留判断力规则。*
