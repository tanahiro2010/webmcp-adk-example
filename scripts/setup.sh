#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

need_command() {
  command -v "$1" >/dev/null 2>&1
}

install_bun() {
  if need_command bun; then
    return
  fi
  echo "Bun が見つかりません。公式インストーラで導入します。"
  curl -fsSL https://bun.sh/install | bash
  export PATH="$HOME/.bun/bin:$PATH"
}

install_uv() {
  if need_command uv; then
    return
  fi
  echo "uv が見つかりません。公式インストーラで導入します。"
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
}

prompt_default() {
  local name="$1"
  local default="$2"
  local value
  read -r -p "$name [$default]: " value
  printf "%s" "${value:-$default}"
}

install_bun
install_uv

bun install
uv sync

CONNPASS_ID="$(prompt_default CONNPASS_ID "${CONNPASS_ID:-YOUR_CONNpass_ID}")"
BOARD_URL="$(prompt_default BOARD_URL "${BOARD_URL:-http://localhost:8787}")"
WEB_URL="${WEB_URL:-http://localhost:5173}"

{
  printf "GOOGLE_API_KEY=YOUR_GEMINI_API_KEY\n"
  printf "CONNPASS_ID=%s\n" "$CONNPASS_ID"
  printf "BOARD_URL=%s\n" "$BOARD_URL"
  printf "WEB_URL=%s\n" "$WEB_URL"
  printf "WEBMCP_RELAY_COMMAND=bunx\n"
  printf "WEBMCP_RELAY_ARGS=@mcp-b/webmcp-local-relay --url %s\n" "$WEB_URL"
  printf "SEAT_FINDER_A2A_URL=http://localhost:8101\n"
  printf "RESERVATION_A2A_URL=http://localhost:8102\n"
  printf "EXPLANATION_A2A_URL=http://localhost:8103\n"
} > .env

{
  printf "window.HANDSON_CONFIG = {\n"
  printf "  connpassId: %s,\n" "$(bun -e 'process.stdout.write(JSON.stringify(process.argv[1]))' "$CONNPASS_ID")"
  printf "  boardUrl: %s,\n" "$(bun -e 'process.stdout.write(JSON.stringify(process.argv[1]))' "$BOARD_URL")"
  printf "};\n"
} > public/config.js

echo "セットアップが完了しました。"
echo ".env の GOOGLE_API_KEY を自分の Gemini API キーに変更してください。"
