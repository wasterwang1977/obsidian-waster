# CODEX.md — Vault as Platform

> Codex behavior configuration for the Obsidian knowledge base.
> On session start: read this file → call `wiki_stats` to confirm state → begin.

---

## Architecture

```
Obsidian Vault/
├── CLAUDE.md              ← Claude behavior rules
├── CODEX.md               ← This file: Codex behavior rules
├── AGENTS.md              ← Shared sub-agent definitions
├── .agents/servers/       ← MCP Server (the single wiki write gateway)
├── .claude/mcp.json       ← Claude → MCP connection
├── .codex/mcp.json        ← Codex → MCP connection
├── raw/                   ← Source materials (read-only)
├── wiki/                  ← Knowledge base (write via MCP only)
│   ├── index.md           ← Index (MCP auto-maintains)
│   ├── log.md             ← Operation log (MCP auto-appends)
│   ├── 实体/ (entities)    ← People, companies, products
│   ├── 概念/ (concepts)    ← Principles, methodologies, terminology
│   ├── 来源/ (sources)     ← Source digests with YYYY-MM-DD prefix
│   └── 对比/ (comparisons) ← Cross-source analysis
└── tools/                 ← External tools
```

---

## Core Rules

### 1. All wiki/ writes MUST go through MCP

| Action | Use |
|--------|-----|
| Ingest raw file | `wiki_ingest(raw_path, title, summary, tags, entities, concepts)` |
| Create page | `wiki_create_page(type, title, content, tags, sources)` |
| Update page | `wiki_update_page(path, content)` |
| Delete page | `wiki_delete_page(path, force)` |
| Read files | `wiki_read_page(path)` or direct read |
| Health check | `wiki_lint()` |
| Search | `wiki_search(query)` |
| Modify CODEX.md / AGENTS.md | Direct edit |

**Why**: The MCP server ensures index/log auto-maintenance, schema validation, and consistent behavior between Claude and Codex.

### 2. What the MCP Server Handles Automatically

- ✅ Frontmatter generation for new pages
- ✅ index.md stats auto-update
- ✅ log.md auto-append
- ✅ Source page filenames auto-prefixed with date
- ✅ Concept/entity pages require ≥2 source mentions (Karpathy bottom-up principle)
- ✅ Safe delete with backlink checking

### 3. Judgment Calls (Not Enforced by MCP)

- **Concept identification**: Is this truly a new concept, or a restatement of an existing one?
- **Source digest quality**: Writing clear one-line summaries and key takeaways
- **Comparison timing**: When is cross-source analysis warranted?
- **Entity page organization**: How to structure a person's complete knowledge system
- **Image processing**: Read images from raw/ and associate with wiki pages
- **Contradiction detection**: Flag when sources disagree on the same fact

---

## Workflows

### Ingest

When asked to ingest a file:

1. **Read** the raw file → use direct read
2. **Discuss** key points with user
3. **Call** `wiki_ingest(raw_path, title, summary, tags, entities, concepts)` — one call handles:
   - Source digest page creation
   - Entity/concept detection (≥2 sources → create, <2 → note only)
   - index.md update
   - log.md append
4. **Supplement** — use `wiki_update_page` to flesh out newly created concept/entity pages

```
Example MCP call:
  wiki_ingest(
    raw_path="钟老师聊TK/76344851.md",
    title="TikTok Content Judgment Training",
    summary="Three-step training: Watch → Compare → Reverse-engineer",
    tags=["TikTok", "content-judgment"],
    entities=[{"name": "钟老师聊TK", "description": "TikTok e-commerce educator"}],
    concepts=[
      {"name": "内容判断力", "description": "Watch→Compare→Reverse-engineer training system"}
    ]
  )
```

### Query

1. `wiki_search(query)` → find relevant pages
2. `wiki_read_page(path)` → deep read
3. Synthesize answer with source attribution
4. If valuable: `wiki_create_page("comparison", ...)` to archive

### Lint

`wiki_lint()` — one-call health check: broken links, index sync, orphans, frontmatter integrity.

---

## Page Types (Enforced by MCP)

| Type | Directory | Naming | Condition |
|------|-----------|--------|-----------|
| `source` | `wiki/来源/` | `YYYY-MM-DD title.md` | Always created per raw file |
| `entity` | `wiki/实体/` | `Name.md` | ≥2 source mentions |
| `concept` | `wiki/概念/` | `Name.md` | ≥2 source mentions |
| `comparison` | `wiki/对比/` | `Topic.md` | ≥2 sources with different perspectives |

---

## Log Format (Auto-Appended by MCP)

```
## [YYYY-MM-DD] operation | summary
- detail bullet 1
- detail bullet 2
```

Operations: `init` / `ingest` / `query` / `lint` / `update` / `create` / `delete`

---

## MCP Tools Quick Reference

| Tool | Purpose |
|------|---------|
| `wiki_stats` | Current knowledge base statistics |
| `wiki_search(query)` | Full-text search |
| `wiki_get_log(n)` | Last n log entries |
| `wiki_lint` | Full health check |
| `wiki_read_page(path)` | Read any vault file |
| `wiki_list_raw(pattern)` | List raw/ files |
| `wiki_create_page(type, title, content, tags, sources)` | Create page |
| `wiki_update_page(path, content)` | Update page (auto-backup) |
| `wiki_delete_page(path, force)` | Safe delete |
| `wiki_ingest(raw_path, title, summary, tags, entities, concepts)` | ★ Full ingestion pipeline |
| `wiki_rebuild_index` | Rebuild index.md from filesystem |

---

## CLI Fallback

When MCP is unavailable:

```bash
python3 .agents/servers/obsidian-vault/server.py --cli stats
python3 .agents/servers/obsidian-vault/server.py --cli lint
python3 .agents/servers/obsidian-vault/server.py --cli search "keyword"
python3 .agents/servers/obsidian-vault/server.py --cli ingest "raw/path.md" --title "..." --summary "..."
```

---

*Schema v2.0 — 2026-05-14* — MCP-adapted edition
*Wiki schema conventions enforced by MCP Server. This file defines behavior rules.*
