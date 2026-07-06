#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ ! -f .env ]; then
  cp .env.example .env
  echo ".env を作成しました。GOOGLE_API_KEY と参加者情報を設定してください。"
fi

export PYTHONPATH="$ROOT_DIR:${PYTHONPATH:-}"
exec uv run adk web agents --port "${ADK_PORT:-8000}"
