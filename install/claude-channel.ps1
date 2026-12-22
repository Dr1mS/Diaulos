# Dot-sourced from the PowerShell profile by `install.ps1 -Shell` (Windows
# counterpart of claude-channel.sh). Makes a plain `claude` start interactive
# sessions with the agent-bridge MCP channel, so other agents can wake the
# session. Subcommands, print mode and --help/--version run unchanged. Bypass
# with `claude.cmd ...`, or set $env:AGENT_BRIDGE_CHANNEL = '0' to turn the
# wrapper off for a shell.
function claude {
    # The real claude: the npm script or the executable, never this function.
    $real = Get-Command claude -CommandType ExternalScript, Application -ErrorAction Stop | Select-Object -First 1
    if ($env:AGENT_BRIDGE_CHANNEL -eq '0') { & $real @args; return }
    $subcommands = 'accept-program', 'agents', 'attach', 'auth', 'auto-mode', 'daemon', 'doctor', 'gateway', 'import',
        'install', 'kill', 'logs', 'mcp', 'plugin', 'plugins', 'project', 'purge', 'rc',
        'remote', 'remote-control', 'respawn', 'rm', 'sandbox', 'setup-token', 'stop', 'ultrareview', 'update', 'upgrade'
    if ($args.Count -gt 0 -and $subcommands -contains $args[0]) { & $real @args; return }
    foreach ($arg in $args) {
        if ($arg -in '-p', '--print', '-v', '--version', '-h', '--help' -or
            $arg -like '--channels*' -or $arg -like '--dangerously-load-development-channels*') {
            & $real @args
            return
        }
    }
    # Written with "=": the option takes a list, so after a space it would also swallow a prompt.
    & $real --dangerously-load-development-channels=server:agent-bridge @args
}

# Makes a plain `vibe` (Mistral Vibe 3) open its TUI behind the Diaulos relay (docs/VIBE-DESIGN.md
# §8.9.3); vibe-diaulos sends the uses that never open the TUI to the real vibe unchanged. Bypass
# with `vibe.exe ...`, or set $env:AGENT_BRIDGE_VIBE_RELAY = '0'. Not tried on Windows (§8.9.9).
$AgentBridgeVibeDiaulos = Join-Path $PSScriptRoot 'vibe_diaulos.py'
if (Test-Path $AgentBridgeVibeDiaulos) {
    function vibe {
        $real = Get-Command vibe -CommandType ExternalScript, Application -ErrorAction Stop | Select-Object -First 1
        if ($env:AGENT_BRIDGE_VIBE_RELAY -eq '0') { & $real @args; return }
        $python = Get-Command python3, python -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $python) { & $real @args; return }
        & $python $AgentBridgeVibeDiaulos @args
    }
}
