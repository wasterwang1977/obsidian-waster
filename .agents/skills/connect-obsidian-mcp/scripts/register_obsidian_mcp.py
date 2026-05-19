#!/usr/bin/env python3
"""Register a local Obsidian vault MCP server with Codex."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


DEFAULT_NAME = "obsidian-vault"
SERVER_RELATIVE = Path(".agents/servers/obsidian-vault/server.py")


def toml_quote(value):
    return json.dumps(str(value), ensure_ascii=False)


def build_toml_block(name, server_path, vault_path):
    return "\n".join(
        [
            f"[mcp_servers.{name}]",
            'command = "python3"',
            f"args = [{toml_quote(server_path)}]",
            f'env = {{ OBSIDIAN_VAULT_PATH = {toml_quote(vault_path)} }}',
            "",
        ]
    )


def find_vault(explicit):
    candidates = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    if os.environ.get("OBSIDIAN_VAULT_PATH"):
        candidates.append(Path(os.environ["OBSIDIAN_VAULT_PATH"]).expanduser())
    candidates.extend(
        [
            Path.cwd(),
            Path.home() / "Documents" / "Obsidian Vault",
            Path.home() / "Obsidian Vault",
        ]
    )
    docs = Path.home() / "Documents"
    if docs.exists():
        candidates.extend(p for p in docs.iterdir() if p.is_dir())

    seen = set()
    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        if (resolved / SERVER_RELATIVE).is_file():
            return resolved
    return None


def replace_table(config_text, name, block):
    header = f"[mcp_servers.{name}]"
    lines = config_text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip() == header:
            start = index
            break

    if start is None:
        prefix = config_text.rstrip()
        return (prefix + "\n\n" + block).lstrip()

    end = len(lines)
    for index in range(start + 1, len(lines)):
        stripped = lines[index].strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            end = index
            break

    new_lines = lines[:start] + block.rstrip().splitlines() + lines[end:]
    return "\n".join(new_lines).rstrip() + "\n"


def write_global_config(config_path, name, server_path, vault_path, dry_run):
    block = build_toml_block(name, server_path, vault_path)
    existing = config_path.read_text(encoding="utf-8") if config_path.exists() else ""
    updated = replace_table(existing, name, block)

    if dry_run:
        print(f"[dry-run] Would update {config_path}")
        print(block.rstrip())
        return

    config_path.parent.mkdir(parents=True, exist_ok=True)
    if config_path.exists():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = config_path.with_name(f"{config_path.name}.bak.obsidian-{stamp}")
        shutil.copy2(config_path, backup)
        print(f"[ok] Backup: {backup}")
    config_path.write_text(updated, encoding="utf-8")
    print(f"[ok] Updated Codex config: {config_path}")


def write_project_mcp(project_dir, name, server_path, vault_path, dry_run):
    mcp_path = project_dir / ".codex" / "mcp.json"
    payload = {
        "mcpServers": {
            name: {
                "command": "python3",
                "args": [str(server_path)],
                "env": {"OBSIDIAN_VAULT_PATH": str(vault_path)},
            }
        }
    }

    if dry_run:
        print(f"[dry-run] Would write {mcp_path}")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    mcp_path.parent.mkdir(parents=True, exist_ok=True)
    mcp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[ok] Wrote project reference config: {mcp_path}")


def run_check(command, cwd=None, env=None):
    result = subprocess.run(
        command,
        cwd=str(cwd) if cwd else None,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    output = (result.stdout + result.stderr).strip()
    if output:
        print(output)
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", help="Path to the Obsidian vault root")
    parser.add_argument("--server", help="Path to the MCP server.py file")
    parser.add_argument("--name", default=DEFAULT_NAME, help="Codex MCP server name")
    parser.add_argument("--config", default=str(Path.home() / ".codex" / "config.toml"))
    parser.add_argument("--project-dir", help="Also write a .codex/mcp.json reference file here")
    parser.add_argument("--dry-run", action="store_true", help="Print changes without writing")
    parser.add_argument("--test", action="store_true", help="Run smoke tests after writing")
    args = parser.parse_args()

    vault_path = find_vault(args.vault)
    if not vault_path:
        print("error: could not find a vault containing .agents/servers/obsidian-vault/server.py", file=sys.stderr)
        print("pass --vault '/path/to/Obsidian Vault'", file=sys.stderr)
        return 2

    server_path = Path(args.server).expanduser().resolve() if args.server else (vault_path / SERVER_RELATIVE).resolve()
    if not server_path.is_file():
        print(f"error: MCP server not found: {server_path}", file=sys.stderr)
        return 2

    config_path = Path(args.config).expanduser().resolve()
    print(f"[info] Vault: {vault_path}")
    print(f"[info] Server: {server_path}")
    print(f"[info] Codex config: {config_path}")

    write_global_config(config_path, args.name, server_path, vault_path, args.dry_run)

    if args.project_dir:
        write_project_mcp(Path(args.project_dir).expanduser().resolve(), args.name, server_path, vault_path, args.dry_run)

    if args.test and not args.dry_run:
        env = os.environ.copy()
        env["OBSIDIAN_VAULT_PATH"] = str(vault_path)
        default_config = (Path.home() / ".codex" / "config.toml").resolve()
        if config_path == default_config:
            print("[test] codex mcp get")
            run_check(["codex", "mcp", "get", args.name])
        else:
            print("[test] skipped codex mcp get because --config is not the default Codex config")
        print("[test] server --cli stats")
        code = run_check(["python3", str(server_path), "--cli", "stats"], cwd=vault_path, env=env)
        if code != 0:
            return code

        # 也跑完整的 MCP 三层握手测试（比 stats 更全面）
        test_script = server_path.parent / "test_connection.py"
        if test_script.is_file():
            print("[test] MCP handshake (test_connection.py)")
            handshake_code = run_check(["python3", str(test_script)], cwd=vault_path, env=env)
            if handshake_code != 0:
                print("[warn] MCP handshake test returned non-zero — server may still work for stats but check test_connection.py output above")
        else:
            print("[warn] test_connection.py not found — skipping full handshake test")

    print("[done] Restart Codex or start a new session so the MCP tools are loaded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
