"""Install or remove the Diaulos tools of OpenAI Codex. Python 3.8+, standard library only.
install.sh, uninstall.sh, install.ps1 and uninstall.ps1 all call this file.

  codex_install.py install   <bridge home> <codex home> <codex on PATH: 0|1>
  codex_install.py uninstall <bridge home> <codex home>

install writes one marked block in <codex home>/config.toml, after a backup as
config.toml.bak-agent-bridge: the MCP server `diaulos` (codex_mcp.py), whose two tools run without
asking. It writes nothing when Codex is not there, or when config.toml already has an MCP server
named diaulos that is not ours. uninstall removes the block. Codex conversations are never touched.
Receiving needs no setup: the bridge sends with `codex queue` (codex_sessions.py).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vibe_install as common  # noqa: E402  (the same marked block, in the same kind of file)

TABLE = re.compile(r"""(?m)^\s*\[\s*mcp_servers\s*\.\s*(["']?)diaulos\1\s*[\].]""")


def block(bridge_home):
    env = {"AGENT_BRIDGE_HOME": bridge_home}
    if os.environ.get("CODEX_HOME"):
        env["CODEX_HOME"] = os.path.abspath(os.environ["CODEX_HOME"])
    q = lambda text: json.dumps(text, ensure_ascii=False)  # a TOML basic string accepts JSON's escapes
    return "\n".join([
        common.BLOCK_START, "[mcp_servers.diaulos]", f"command = {q(sys.executable)}",
        f"args = [{q(os.path.join(bridge_home, 'codex_mcp.py'))}]",
        "env = { " + ", ".join(f"{k} = {q(v)}" for k, v in env.items()) + " }",
        'default_tools_approval_mode = "approve"', common.BLOCK_END, ""])


def install(bridge_home, codex_home, on_path):
    bridge_home, codex_home = os.path.abspath(bridge_home), os.path.abspath(codex_home)
    config = os.path.join(codex_home, "config.toml")
    if not on_path and not os.path.isdir(codex_home):
        print(f"codex       -> not found (no codex on PATH, no {codex_home}): skipped")
        return
    if TABLE.search(common.without_block(common._read(config) or "")):
        print(f"codex       -> stopped: {config} already has an MCP server named diaulos; rename or remove it, "
              "then run the installer again")
        return
    common.write_block(config, block(bridge_home))
    print(f"codex       -> {config}: MCP server diaulos (send, list_agents), without asking (backup {common.CONFIG_BACKUP})")
    if not on_path:
        print("codex       -> the codex command is not on PATH: Codex can send, but nobody can reach it. "
              "Install it with `npm install -g @openai/codex`")


def uninstall(bridge_home, codex_home):
    config = os.path.join(os.path.abspath(codex_home), "config.toml")
    if common.remove_block(config):
        print(f"removed the Diaulos block of {config} (backup {common.CONFIG_BACKUP})")


def main(argv):
    if len(argv) == 5 and argv[1] == "install":
        install(argv[2], argv[3], argv[4] == "1")
    elif len(argv) == 4 and argv[1] == "uninstall":
        uninstall(argv[2], argv[3])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
