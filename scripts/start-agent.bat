@echo off
setlocal

cd /d "%~dp0\.."

if not exist .env (
  copy .env.example .env >nul
  echo .env を作成しました。GOOGLE_API_KEY と参加者情報を設定してください。
)

set PYTHONPATH=%cd%;%PYTHONPATH%
if "%ADK_PORT%"=="" set ADK_PORT=8000

uv run adk web agents --port %ADK_PORT%
