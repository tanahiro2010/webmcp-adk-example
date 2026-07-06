@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0\.."

where bun >nul 2>nul
if errorlevel 1 (
  echo Bun が見つかりません。PowerShell で公式インストーラを実行します。
  powershell -NoProfile -ExecutionPolicy Bypass -Command "irm bun.sh/install.ps1 | iex"
)

where uv >nul 2>nul
if errorlevel 1 (
  echo uv が見つかりません。PowerShell で公式インストーラを実行します。
  powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
)

bun install
uv sync

set /p CONNPASS_ID=CONNPASS_ID [YOUR_CONNpass_ID]: 
if "%CONNPASS_ID%"=="" set CONNPASS_ID=YOUR_CONNpass_ID

set /p BOARD_URL=BOARD_URL [http://localhost:8787]: 
if "%BOARD_URL%"=="" set BOARD_URL=http://localhost:8787

if "%WEB_URL%"=="" set WEB_URL=http://localhost:5173

(
  echo GOOGLE_API_KEY=YOUR_GEMINI_API_KEY
  echo CONNPASS_ID=%CONNPASS_ID%
  echo BOARD_URL=%BOARD_URL%
  echo WEB_URL=%WEB_URL%
  echo WEBMCP_RELAY_COMMAND=bunx
  echo WEBMCP_RELAY_ARGS=@mcp-b/webmcp-local-relay --url %WEB_URL%
  echo SEAT_FINDER_A2A_URL=http://localhost:8101
  echo RESERVATION_A2A_URL=http://localhost:8102
  echo EXPLANATION_A2A_URL=http://localhost:8103
) > .env

(
  echo window.HANDSON_CONFIG = {
  echo   connpassId: "%CONNPASS_ID%",
  echo   boardUrl: "%BOARD_URL%",
  echo };
) > public\config.js

echo セットアップが完了しました。.env の GOOGLE_API_KEY を変更してください。
