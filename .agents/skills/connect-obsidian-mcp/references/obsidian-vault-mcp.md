# Obsidian Vault MCP Reference

## Expected Vault Layout

The skill assumes the Obsidian vault already contains the local MCP server:

```text
<vault>/.agents/servers/obsidian-vault/server.py
<vault>/.agents/servers/obsidian-vault/test_connection.py
```

The server should expose tools such as:

```text
wiki_stats
wiki_search
wiki_get_log
wiki_lint
wiki_read_page
wiki_list_raw
wiki_create_page
wiki_update_page
wiki_delete_page
wiki_ingest
wiki_rebuild_index
```

If the target device does not have this server directory, first copy or install the
vault-side server into the vault. Do not invent a new server unless the user asks
to build one.

## Codex Config Shape

The global Codex config is usually:

```text
~/.codex/config.toml
```

The MCP server entry should look like:

```toml
[mcp_servers.obsidian-vault]
command = "python3"
args = ["/path/to/Obsidian Vault/.agents/servers/obsidian-vault/server.py"]
env = { OBSIDIAN_VAULT_PATH = "/path/to/Obsidian Vault" }
```

`codex mcp list` should then show `obsidian-vault` as `enabled`.

## Verification Commands

Use these checks after registration:

```bash
codex mcp list
codex mcp get obsidian-vault

# 从 vault root 执行
cd "/path/to/Obsidian Vault"
python3 .agents/servers/obsidian-vault/test_connection.py
python3 .agents/servers/obsidian-vault/server.py --cli stats
```

Expected smoke-test result: the test script reports that initialize,
tools/list, and tools/call all pass, and stats returns a JSON-like count of
source, entity, concept, comparison, and total pages.

## Common Fixes

- If `codex mcp list` does not include `obsidian-vault`, write or replace the
  global config entry, then run `codex mcp get obsidian-vault`.
- If a running Codex session still cannot see the tools, restart Codex or start
  a new session. Existing sessions do not reliably hot-load new MCP servers.
- If the server test points at the wrong directory, run it from the vault root
  or set `OBSIDIAN_VAULT_PATH` explicitly.
- If paths contain spaces, always quote them in shell commands.
- Keep destructive wiki tools gated behind explicit user requests.
