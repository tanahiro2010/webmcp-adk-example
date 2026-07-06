@echo off
setlocal

cd /d "%~dp0\.."

if not exist public\config.js copy public\config.example.js public\config.js >nul

if "%PORT%"=="" set PORT=5173

bunx @mcp-b/webmcp-local-relay --dir public --port %PORT%
if errorlevel 1 (
  echo @mcp-b/webmcp-local-relay を起動できないため、静的サーバーだけを起動します。
  bunx serve public -l %PORT%
)
