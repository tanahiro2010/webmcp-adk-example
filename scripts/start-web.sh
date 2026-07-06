#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [ ! -f public/config.js ]; then
  cp public/config.example.js public/config.js
fi

PORT="${PORT:-5173}"

if bunx @mcp-b/webmcp-local-relay --help >/dev/null 2>&1; then
  exec bunx @mcp-b/webmcp-local-relay --dir public --port "$PORT"
fi

echo "@mcp-b/webmcp-local-relay を起動できないため、静的サーバーだけを起動します。"
echo "WebMCP 連携は無効ですが、通常 UI は確認できます。"
exec bunx serve public -l "$PORT"
