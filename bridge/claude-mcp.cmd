@echo off
rem Starts the plugin's MCP server with the first Python 3.8+ found. On Linux and macOS, claude-mcp runs instead.
for %%P in (python python3 py) do (
  %%P -c "import sys; sys.exit(sys.version_info < (3, 8))" <nul >nul 2>nul && (
    %%P "%~dp0mcp_channel.py"
    exit /b
  )
)
echo Diaulos needs Python 3.8 or later ^(python, python3 or py on PATH^) >&2
exit /b 1
