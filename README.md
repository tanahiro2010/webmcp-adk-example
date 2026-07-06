# WebMCP x ADK 座席予約ハンズオン 完成例

90分ハンズオン用の参加者側完成例です。Bun で素の HTML/CSS/JavaScript の予約 UI を起動し、uv で Google ADK のローカル multi-agent を起動します。

Discord では `#260718_webmcp_agent` を使います。

## セットアップ

```bash
./scripts/setup.sh
```

Windows:

```bat
scripts\setup.bat
```

聞かれる値:

- `CONNPASS_ID`: 参加者識別子
- `BOARD_URL`: 予約ボードの URL

生成されるファイル:

- `.env`: ADK と起動スクリプト用。`GOOGLE_API_KEY=YOUR_GEMINI_API_KEY` を自分の Gemini API キーに変更してください。
- `public/config.js`: ブラウザ用。`HANDSON_CONFIG={connpassId, boardUrl}` だけを公開します。

## 起動

ターミナルを2つ開きます。

```bash
./scripts/start-web.sh
```

```bash
./scripts/start-agent.sh
```

Windows:

```bat
scripts\start-web.bat
scripts\start-agent.bat
```

ブラウザ:

- アプリ: http://localhost:5173
- デバッグ: http://localhost:5173/debug.html
- ADK Web: http://localhost:8000

ADK Web では `coordinator` を選びます。

## 座席ドメイン

予約は1席ずつです。タグは `front`, `aisle`, `quiet`, `pair` を使います。`pair` は「ペア参加者に向いている席」という意味で、2席同時予約ではありません。

## WebMCP

ブラウザ側は [public/script.js](public/script.js) に WebMCP 登録をまとめています。

- `modelContext()`
- `registerTool()`
- `registerAction()`
- `webMcpStatus()`
- `registerImperativeWebMcpTools()`
- `registerDeclarativeWebMcpReservation()`

命令型ツール:

- `list_available_seats`
- `get_seat_detail`
- `list_reservations`

宣言型アクション:

- `reserve_seat`

通常 UI は `document.modelContext` がないブラウザでも動きます。WebMCP が使える環境では `@mcp-b/global` と `@mcp-b/webmcp-local-relay` が `document.modelContext` 経由の登録を提供する想定です。

### API についての前提

WebMCP のブラウザ API は実装差分が出やすいため、この完成例では以下を想定しています。

- `document.modelContext.registerTool()` または `document.modelContext.tools.register()` で命令型ツールを登録できる
- `document.modelContext.registerAction()` または `document.modelContext.actions.register()` で宣言型アクションを登録できる
- ローカル中継は `bunx @mcp-b/webmcp-local-relay --url http://localhost:5173` で ADK 側から接続できる

実際の WebMCP ランタイムが別名の API を提供する場合は、`public/script.js` の登録ヘルパーだけを調整してください。

## ADK multi-agent

構成:

- `coordinator`: ルート Workflow。Python の workflow node で希望解析、候補探し、ランキング、予約、`seat_already_reserved` 時の最大2回リトライを制御します。
- `preference_parser_agent`: 自然文の希望を `front`, `aisle`, `quiet`, `pair` などの構造化 preference に変換します。
- `seat_finder_agent`: `list_available_seats`, `get_seat_detail`, `list_reservations` だけを使い、最大3件の候補と理由を返します。
- `seat_ranker_agent`: preference と候補を比較し、スコア、理由、懸念つきで最大3件を順位付けします。
- `reservation_agent`: `reserve_seat` だけを使い、指定された1席を1回だけ予約します。

MCP 接続は [tools/webmcp_tools.py](tools/webmcp_tools.py) にあります。ADK の tool filtering API はバージョン差分がありうるため、関数を分けたうえでエージェント指示でも利用可能ツールを制約しています。

`coordinator` の希望解析→検索→ランキング→予約→retry の順番は prompt ではなく [agents/coordinator/agent.py](agents/coordinator/agent.py) の `Workflow` と `reserve_best_matching_seat` node で制御しています。

## 開発用コマンド

```bash
make setup
make web
make agent
make check
make format
```

`bun.lock` と `uv.lock` は講師側で確認しやすいように含めています。
