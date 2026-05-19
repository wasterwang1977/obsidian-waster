---
name: connect-obsidian-mcp
description: Connect a Codex installation to a local Obsidian knowledge base through an existing vault-side MCP server. Use when the user wants to link Codex to Obsidian, migrate the Obsidian MCP setup to another device, register or repair the `obsidian-vault` MCP server, verify `wiki_*` tools, configure `~/.codex/config.toml`, or make a repeatable Codex-to-Obsidian knowledge base bridge.
---

# Connect Obsidian MCP

## Overview

Register an existing Obsidian vault MCP server with Codex, verify the server, and explain the restart/new-session step needed for Codex to load the new tools.

The vault-side server is expected to already exist at:

```text
<vault>/.agents/servers/obsidian-vault/server.py
```

For detailed config shape and troubleshooting, read `references/obsidian-vault-mcp.md`.

## Workflow

1. Locate the Obsidian vault.
   - Prefer a user-provided vault path.
   - Otherwise check `OBSIDIAN_VAULT_PATH`, the current directory, `~/Documents/Obsidian Vault`, `~/Obsidian Vault`, and likely directories under `~/Documents`.
   - Confirm the vault contains `.agents/servers/obsidian-vault/server.py`.

2. Register the MCP server.
   - Use the bundled script unless there is a strong reason to edit config manually:

```bash
# 从 vault root 执行（脚本自动检测 vault 位置）
python3 .agents/skills/connect-obsidian-mcp/scripts/register_obsidian_mcp.py \
  --vault "/path/to/Obsidian Vault" \
  --test
```

   - 如果 skill 在 Codex 的全局 skill 目录（`~/.codex/skills/`），用绝对路径：
```bash
python3 ~/.codex/skills/connect-obsidian-mcp/scripts/register_obsidian_mcp.py \
  --vault "/path/to/Obsidian Vault" \
  --test
```

   - The script updates `~/.codex/config.toml`, creates a timestamped backup when replacing an existing config, and writes this block:

```toml
[mcp_servers.obsidian-vault]
command = "python3"
args = ["/path/to/Obsidian Vault/.agents/servers/obsidian-vault/server.py"]
env = { OBSIDIAN_VAULT_PATH = "/path/to/Obsidian Vault" }
```

3. Optionally mirror a project reference config.
   - If the user has a dedicated bridge project, pass `--project-dir`:

```bash
python3 .agents/skills/connect-obsidian-mcp/scripts/register_obsidian_mcp.py \
  --vault "/path/to/Obsidian Vault" \
  --project-dir "/path/to/codex-obsidian-project" \
  --test
```

   - This writes `<project>/.codex/mcp.json` for documentation and portability. The global `~/.codex/config.toml` registration is still the important part for Codex discovery.

4. Verify registration.
   - Run:

```bash
codex mcp list
codex mcp get obsidian-vault
```

   - Expected: `obsidian-vault` is `enabled`, uses `stdio`, command `python3`, and args point to the vault-side `server.py`.

5. Verify the vault server.
   - If `test_connection.py` exists, run it from the vault root:

```bash
cd "/path/to/Obsidian Vault"
python3 ".agents/servers/obsidian-vault/test_connection.py"
```

   - Also verify CLI stats:

```bash
OBSIDIAN_VAULT_PATH="/path/to/Obsidian Vault" \
python3 "/path/to/Obsidian Vault/.agents/servers/obsidian-vault/server.py" --cli stats
```

6. Tell the user the loading boundary.
   - Existing Codex sessions may not hot-load newly registered MCP servers.
   - Ask the user to restart Codex or start a new session from the desired project.
   - After restart, use read-only tools first: `wiki_stats`, `wiki_search`, `wiki_read_page`, `wiki_list_raw`, `wiki_get_log`, and `wiki_lint`.

## Script Options

Use the helper script for repeatability:

```bash
# 从 vault root（skill 在 .agents/skills/ 内）
python3 .agents/skills/connect-obsidian-mcp/scripts/register_obsidian_mcp.py --help
# 或从 Codex 全局 skill 目录
python3 ~/.codex/skills/connect-obsidian-mcp/scripts/register_obsidian_mcp.py --help
```

Useful flags:

- `--vault`: explicit Obsidian vault root.
- `--server`: explicit MCP `server.py` path if it is not under the default vault layout.
- `--name`: MCP server name, default `obsidian-vault`.
- `--config`: alternate Codex config path for testing.
- `--project-dir`: also write a project `.codex/mcp.json`.
- `--dry-run`: show the config without writing.
- `--test`: run `codex mcp get` when using the default config and run `server.py --cli stats`.

## Safety

Only register and verify the MCP connection unless the user explicitly asks for wiki writes or ingestion. Treat Obsidian write tools as gated operations:

```text
wiki_create_page
wiki_update_page
wiki_delete_page
wiki_ingest
wiki_rebuild_index
```

Before updates or deletes, read the target page and summarize the intended change.
