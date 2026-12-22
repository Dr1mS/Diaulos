"""The Claude Code plugin: its manifests, and its MCP server started as Claude Code starts it."""
import json
import os
import re
import shutil
import subprocess

from helpers import ROOT, WINDOWS, BridgeTest


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class PluginTest(BridgeTest):

    def serve(self):
        """The answers of the plugin's server to `initialize` and `tools/list`."""
        server = json.loads(read(".claude-plugin", "plugin.json"))["mcpServers"]["agent-bridge"]
        command = server["command"].replace("${CLAUDE_PLUGIN_ROOT}", ROOT) + (".cmd" if WINDOWS else "")
        env = dict(self.env, **server["env"])
        env.pop("CLAUDE_CONFIG_DIR", None)
        requests = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
        done = subprocess.run([command], input="".join(json.dumps(r) + "\n" for r in requests), capture_output=True,
                              text=True, encoding="utf-8", env=env, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        first, second = (json.loads(line)["result"] for line in done.stdout.splitlines())
        return first, [t["name"] for t in second["tools"]]

    def test_server(self):
        first, tools = self.serve()
        self.assertEqual(tools, ["send", "list_agents"])
        self.assertEqual(first["serverInfo"]["version"], json.loads(read(".claude-plugin", "plugin.json"))["version"])

    def test_the_server_of_the_installer_comes_first(self):
        path = os.path.join(self.home, ".claude.json")
        for args, tools in ((["/x/.agent-bridge/mcp_channel.py"], []), (["/x/other.py"], ["send", "list_agents"])):
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"mcpServers": {"agent-bridge": {"command": "python3", "args": args}}}, f)
            self.assertEqual(self.serve()[1], tools)

    def test_manifests(self):
        plugin, market = (json.loads(read(".claude-plugin", f)) for f in ("plugin.json", "marketplace.json"))
        self.assertEqual([(p["name"], p["source"]) for p in market["plugins"]], [(plugin["name"], "./")])
        self.assertIn(f"## [{plugin['version']}]", read("CHANGELOG.md"))
        # The names that the installers allow and that a message gives to Claude are those of this plugin.
        for f in (("install.ps1",), ("install.sh",)):
            self.assertIn(f'"mcp__plugin_{plugin["name"]}_agent-bridge__send"', read(*f))
        self.assertIn(f"plugin_{plugin['name']}_", read("bridge", "mcp_channel.py"))
        for option in re.findall(r"install\.(?:sh|ps1)\" (--?\w+)", read("skills", "setup", "SKILL.md")):
            self.assertTrue(option.strip("-").lower() == "plugin", option)
        if not WINDOWS and shutil.which("git") and os.path.exists(os.path.join(ROOT, ".git")):
            mode = subprocess.run(["git", "-C", ROOT, "ls-files", "-s", "bridge/claude-mcp"], capture_output=True, text=True).stdout
            self.assertTrue(mode.startswith("100755"), "the launcher must be executable: " + mode)
