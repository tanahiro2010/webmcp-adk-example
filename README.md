# WebMCP x ADK 座席予約ハンズオン 完成例

90分ハンズオン用の参加者側完成例です。Bun で素の HTML/CSS/JavaScript の予約 UI を起動し、uv で Google ADK の A2A multi-agent を起動します。

Discord では `#260718_webmcp_agent` を使います。

## セットアップ

```bash
./scripts/setup.sh
```

Windows:

```bat
scripts\setup.bat
```

`.env` が生成されたら、`GOOGLE_API_KEY=YOUR_GEMINI_API_KEY` を Discord の値へ変更してください。

## 起動

基本はまとめて起動します。

```bash
make run
```

ブラウザ:

- アプリ: http://localhost:5173
- デバッグ: http://localhost:5173/debug.html
- coordinator A2A: http://localhost:8100/.well-known/agent-card.json
- seat finder A2A: http://localhost:8101/.well-known/agent-card.json
- reservation A2A: http://localhost:8102/.well-known/agent-card.json
- explanation A2A: http://localhost:8103/.well-known/agent-card.json
- ADK Web: http://localhost:8000

ADK Web では `coordinator` を選びます。

## WebMCP

ブラウザ側は [public/script.js](public/script.js) と [public/index.html](public/index.html) に WebMCP 公開部分をまとめています。

- 命令型 tools: `list_available_seats`, `get_seat_detail`, `list_reservations`
- 宣言型 form tool: `reserve_seat`

通常 UI は `document.modelContext` がないブラウザでも動きます。WebMCP が使える環境では、命令型 tool は `document.modelContext` 経由で登録し、予約は HTML form の宣言型属性から `reserve_seat` として公開される想定です。

## ADK A2A multi-agent

構成:

- `coordinator`: port 8100。ルート Workflow。希望解析、候補探し、ランキング、予約、`seat_already_reserved` 時の最大2回リトライを Python code で制御します。
- `seat_finder_agent`: port 8101。A2A specialist service。命令型 WebMCP tools だけを使います。
- `reservation_agent`: port 8102。A2A specialist service。宣言型 WebMCP form tool `reserve_seat` だけを使います。
- `explanation_agent`: port 8103。A2A specialist service。Python が決めた順位を説明する補助役です。
- `preference_parser_agent`: coordinator 内の local agent。自然文の希望を構造化 preference に変換します。

`coordinator` は [agents/coordinator/specialists.py](agents/coordinator/specialists.py) で `RemoteA2aAgent` を作り、`RemoteA2aAgent` として specialist services を呼びます。`create-multi-agent` と同じローカル A2A 構成です。

MCP 接続は [tools/webmcp_tools.py](tools/webmcp_tools.py) にあります。順位決定、retry、最終 message は `agents/shared/` と [agents/coordinator/agent.py](agents/coordinator/agent.py) の Python code が担当します。

## 開発用コマンド

```bash
make setup
make run
make run-specialists
make run-coordinator
make agent-web
make check
make format
```

`bun.lock` と `uv.lock` は講師側で確認しやすいように含めています。
