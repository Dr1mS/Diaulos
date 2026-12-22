@echo off
rem Target of the cmd.exe macro `claude` that `install.ps1 -Shell` defines with
rem doskey in cmd's AutoRun (counterpart of claude-channel.sh). Starts interactive
rem sessions with the agent-bridge MCP channel; subcommands, print mode and
rem --help/--version run unchanged. Macros only apply to typed commands, so the
rem `claude` below is the real one. Bypass with `claude.cmd ...`, or
rem `set AGENT_BRIDGE_CHANNEL=0` to turn the wrapper off for a shell.
if "%AGENT_BRIDGE_CHANNEL%"=="0" goto plain
for %%s in (accept-program agents attach auth auto-mode daemon doctor gateway import install kill logs mcp plugin plugins project purge rc remote remote-control respawn rm sandbox setup-token stop ultrareview update upgrade) do if /i "%~1"=="%%s" goto plain
rem `for` also splits on "=", so --channels=x yields --channels.
for %%a in (%*) do (
  for %%f in (-p --print -v --version -h --help --channels --dangerously-load-development-channels) do (
    if /i "%%~a"=="%%f" goto plain
  )
)
rem Written with "=": the option takes a list, so after a space it would also swallow a prompt.
claude --dangerously-load-development-channels=server:agent-bridge %*
exit /b
:plain
claude %*
