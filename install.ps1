# Install the Claude Code <-> agy agent bridge for the current Windows user.
# Windows counterpart of install.sh; same targets:
#   ~/.agent-bridge/bridge.py            the bridge (mailbox data lives next to it)
#   ~/.gemini/config/hooks.json          global agy hooks, under the key "agent-bridge"
#   ~/.claude/skills/agy-bridge/SKILL.md Claude Code skill (and diaulos-remote, for other machines)
#   ~/.claude/settings.json              allow rule for bridge commands
#   ~/.vibe/plugins/diaulos/             Mistral Vibe 3 plugin, if vibe is installed ($env:VIBE_HOME), and
#                                        one marked block in ~/.vibe/config.toml; vibe-diaulos.cmd
#   ~/.codex/config.toml                 one marked block, if OpenAI Codex is installed ($env:CODEX_HOME)
# Re-run it to update. Each config file it edits is backed up first as <file>.bak-agent-bridge.
#   powershell -ExecutionPolicy Bypass -File .\install.ps1 [-Shell] [-Plugin]
# -Plugin: for the Claude Code plugin (skills/setup), which brings its own MCP server.
param([switch]$Shell, [switch]$Plugin)
$ErrorActionPreference = 'Stop'

$Repo = $PSScriptRoot
$BridgeHome = if ($env:AGENT_BRIDGE_HOME) { $env:AGENT_BRIDGE_HOME } else { Join-Path $HOME '.agent-bridge' }

# Absolute interpreter path: hooks and the MCP server then never depend on PATH or app aliases.
$Python = $null
foreach ($name in 'python3', 'python', 'py') {
    if (Get-Command $name -ErrorAction SilentlyContinue) {
        # No double quotes in -c: Windows PowerShell does not escape them for native programs.
        $exe = & $name -c 'import sys; assert sys.version_info >= (3, 8); print(sys.executable)' 2>$null
        if ($LASTEXITCODE -eq 0 -and $exe) { $Python = $exe.Trim(); break }
    }
}
if (-not $Python) { throw 'Python 3.8+ not found (python3, python or py)' }
Write-Host "python      -> $Python"

New-Item -ItemType Directory -Force $BridgeHome | Out-Null
Copy-Item (Join-Path $Repo 'bridge\bridge.py') $BridgeHome -Force
Copy-Item (Join-Path $Repo 'bridge\mcp_channel.py') $BridgeHome -Force
Copy-Item (Join-Path $Repo 'bridge\remote.py') $BridgeHome -Force
foreach ($f in 'vibe_sessions.py', 'vibe_runner.py', 'vibe_mcp.py', 'vibe_hook.py', 'vibe_relay.py', 'vibe_diaulos.py', 'codex_sessions.py', 'codex_mcp.py') {
    Copy-Item (Join-Path $Repo "bridge\$f") $BridgeHome -Force
}
Remove-Item (Join-Path $BridgeHome 'vibe_plugin.py') -Force -ErrorAction SilentlyContinue  # vibe 2.20
Write-Host "bridge      -> $BridgeHome\{bridge,mcp_channel,remote,vibe_sessions,vibe_runner,vibe_mcp,vibe_hook,vibe_relay,vibe_diaulos,codex_sessions,codex_mcp}.py"

# Mistral Vibe 3: the plugin in $VIBE_HOME\plugins\diaulos, one marked block in config.toml (same code as install.sh).
$VibeHome = if ($env:VIBE_HOME) { $env:VIBE_HOME } else { Join-Path $HOME '.vibe' }
$VibeOnPath = if (Get-Command vibe -ErrorAction SilentlyContinue) { '1' } else { '0' }
& $Python (Join-Path $Repo 'install\vibe_install.py') install $Repo $BridgeHome $VibeHome $VibeOnPath
if ($LASTEXITCODE -ne 0) { throw 'vibe tools step failed' }

# OpenAI Codex: one marked block in $CODEX_HOME\config.toml, for its tools send and list_agents.
$CodexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$CodexOnPath = if (Get-Command codex -ErrorAction SilentlyContinue) { '1' } else { '0' }
& $Python (Join-Path $Repo 'install\codex_install.py') install $BridgeHome $CodexHome $CodexOnPath
if ($LASTEXITCODE -ne 0) { throw 'codex step failed' }
$ErrorActionPreference = 'Continue'
& $Python -c 'import cryptography' 2>$null | Out-Null
$hasCrypto = $LASTEXITCODE -eq 0
$ErrorActionPreference = 'Stop'
if (-not $hasCrypto) { Write-Host 'remote      -> optional: python -m pip install cryptography, to message other machines' }

# MCP server for every Claude Code session. It wakes the session through its own inbox (Claude Code
# 2.1.224, Windows 2.1.234), or through the channel when claude was started with it.
if (Get-Command claude -ErrorAction SilentlyContinue) {
    $ErrorActionPreference = 'Continue'
    claude mcp remove -s user agent-bridge 2>$null | Out-Null
    $ok = $true
    if (-not $Plugin) {
        claude mcp add -s user agent-bridge -- $Python (Join-Path $BridgeHome 'mcp_channel.py') | Out-Null
        $ok = $LASTEXITCODE -eq 0
    }
    $ErrorActionPreference = 'Stop'
    if (-not $ok) { throw 'claude mcp add failed' }
    Write-Host $(if ($Plugin) { 'claude mcp  -> left to the diaulos plugin' } else { 'claude mcp  -> agent-bridge (user scope)' })
} else {
    Write-Host 'claude CLI not found: skipped MCP server registration'
}

$SkillDir = Join-Path $HOME '.claude\skills\agy-bridge'
New-Item -ItemType Directory -Force $SkillDir | Out-Null
Copy-Item (Join-Path $Repo 'install\claude-skill\SKILL.md') $SkillDir -Force
$RemoteSkillDir = Join-Path $HOME '.claude\skills\diaulos-remote'
New-Item -ItemType Directory -Force $RemoteSkillDir | Out-Null
Copy-Item (Join-Path $Repo 'install\claude-skill-remote\SKILL.md') $RemoteSkillDir -Force
Write-Host 'claude skill -> ~/.claude/skills/{agy-bridge,diaulos-remote}/SKILL.md'

# Kept ASCII-only: Windows PowerShell pipes text to native programs in ASCII.
$Configure = @'
import json, os, shutil, sys

template, python, script, hook_cmd = sys.argv[1:5]

def load(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            text = f.read().strip()
        return json.loads(text) if text else {}
    except (OSError, json.JSONDecodeError):
        return {}

def save(path, data):
    if os.path.exists(path):
        shutil.copy2(path, path + ".bak-agent-bridge")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)

# agy runs hooks with `cmd /c <command>`. Windows cmd /c strips outer quotes
# if multiple quoted tokens exist. Using a dedicated batch launcher avoids
# quoting issues even when python or bridge.py paths contain spaces.
# cmd.exe reads batch files in the active OEM code page: write agy-hook.cmd
# using the "oem" codec so accented characters in user paths work.
try:
    with open(hook_cmd, "w", encoding="oem") as f:
        f.write(f'@"{python}" "{script}" agy-hook %1\n')
except UnicodeEncodeError as e:
    sys.exit(f"path {hook_cmd!r} contains characters not representable in Windows OEM code page: {e}")

launcher = '"%s"' % hook_cmd if " " in hook_cmd else hook_cmd

home = os.path.expanduser("~")

hooks_path = os.path.join(home, ".gemini", "config", "hooks.json")
hooks = load(hooks_path)
with open(template, encoding="utf-8") as f:
    spec = json.load(f)
for event, handlers in spec.items():
    for h in handlers:
        h["command"] = f"{launcher} {event}"
hooks["agent-bridge"] = spec
save(hooks_path, hooks)
print("agy hooks   -> ~/.gemini/config/hooks.json (key agent-bridge)")

settings_path = os.path.join(home, ".claude", "settings.json")
settings = load(settings_path)
allow = settings.setdefault("permissions", {}).setdefault("allow", [])
rules = ["Bash(python3 ~/.agent-bridge/bridge.py *)",
         "Bash(python3 -u ~/.agent-bridge/bridge.py watch *)",
         "mcp__agent-bridge__send",
         "mcp__agent-bridge__list_agents",
         "mcp__plugin_diaulos_agent-bridge__send",
         "mcp__plugin_diaulos_agent-bridge__list_agents"]
for r in rules:
    if r not in allow:
        allow.append(r)
save(settings_path, settings)
print("claude allow -> ~/.claude/settings.json")
'@
$Configure | & $Python - (Join-Path $Repo 'install\agy-hooks.json') $Python (Join-Path $BridgeHome 'bridge.py') (Join-Path $BridgeHome 'agy-hook.cmd')
if ($LASTEXITCODE -ne 0) { throw 'configuration step failed' }

$Wrapper = Join-Path $BridgeHome 'claude-channel.ps1'
Copy-Item (Join-Path $Repo 'install\claude-channel.ps1') $Wrapper -Force
$CmdWrapper = Join-Path $BridgeHome 'claude-channel.cmd'
Copy-Item (Join-Path $Repo 'install\claude-channel.cmd') $CmdWrapper -Force
$Mark = '# agent-bridge: claude starts with the MCP channel'
if ($Shell) {
    # PowerShell: a function in the profile.
    $ProfilePath = $PROFILE.CurrentUserAllHosts
    $current = if (Test-Path $ProfilePath) { Get-Content $ProfilePath -Raw } else { '' }
    if ($current -notlike "*$Mark*") {
        New-Item -ItemType Directory -Force (Split-Path $ProfilePath) | Out-Null
        Add-Content -Path $ProfilePath -Encoding UTF8 -Value "`r`n$Mark`r`nif (Test-Path '$Wrapper') { . '$Wrapper' }"
    }
    Write-Host "shell       -> $ProfilePath dot-sources claude-channel.ps1 (open a new terminal)"

    # cmd.exe: a doskey macro set by AutoRun, added after any existing AutoRun command.
    $Key = 'HKCU:\Software\Microsoft\Command Processor'
    if (-not (Test-Path $Key)) { New-Item $Key -Force | Out-Null }
    $autorun = (Get-ItemProperty $Key -ErrorAction SilentlyContinue).AutoRun
    if ($autorun -notlike '*claude-channel.cmd*') {
        $macro = "doskey claude=`"$CmdWrapper`" `$*"
        $autorun = if ($autorun) { "$autorun & $macro" } else { $macro }
        Set-ItemProperty $Key -Name AutoRun -Value $autorun
    }
    Write-Host 'shell       -> cmd.exe AutoRun defines the claude macro (open a new terminal)'
}

Write-Host ''
Write-Host 'Done. Restart open Claude Code, agy and Codex sessions: until then they keep the old code and hooks.'
if (Test-Path (Join-Path $VibeHome 'plugins\diaulos')) {
    Write-Host "Restart open vibe TUIs. Open vibe with $BridgeHome\vibe-diaulos.cmd so messages wake it (not tried on Windows)."
} else {
    Write-Host 'If you install vibe later, run this installer again.'
}
if ($Shell) {
    Write-Host 'In a new terminal (PowerShell or cmd), plain `claude` now starts with the agent-bridge channel.'
} else {
    Write-Host 'Claude Code 2.1.234 or later: nothing to add, a plain `claude` receives messages.'
    Write-Host 'Older: claude --dangerously-load-development-channels=server:agent-bridge (or re-run with -Shell).'
}
