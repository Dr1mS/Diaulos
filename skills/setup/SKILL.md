---
name: setup
description: Connect Diaulos to OpenAI Codex, Google Antigravity (agy) and Mistral Vibe on this computer.
disable-model-invocation: true
---

# Connect the other agents

Claude Code already has Diaulos: this plugin gives it the `send` and `list_agents` tools. The other agents need their own side, which the installer of this plugin writes.

1. Look which of these are on this computer: `codex` (or `~/.codex`), `agy` (or `~/.gemini`), `vibe` (or `~/.vibe`). If there is none, say so and stop: nothing to do.
2. Tell the user in two or three lines what the installer changes, and ask for their agreement. Each file is backed up first as `<file>.bak-agent-bridge`.
   - always: a copy of the bridge in `~/.agent-bridge`, hooks in `~/.gemini/config/hooks.json`, two skills in `~/.claude/skills/`, allow rules for the bridge in `~/.claude/settings.json`;
   - Codex: one marked block in `~/.codex/config.toml`; Mistral Vibe 3: a plugin in `~/.vibe/plugins/` and one marked block in `~/.vibe/config.toml`.
3. Run it:
   - Windows: `powershell -ExecutionPolicy Bypass -File "${CLAUDE_PLUGIN_ROOT}/install.ps1" -Plugin`
   - Linux: `bash "${CLAUDE_PLUGIN_ROOT}/install.sh" --plugin`
4. Report what its output says for each agent, then tell the user to restart their open Codex, agy and vibe sessions. After an update of this plugin, `/diaulos:setup` is to be run again.

To undo it: `uninstall.ps1` or `uninstall.sh`, in the same folder.
