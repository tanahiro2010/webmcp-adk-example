import {
  fetchReservations,
  fetchSeats,
  registerDeclarativeWebMcpReservation,
  registerImperativeWebMcpTools,
  webMcpStatus,
} from "./script.js";

const config = window.HANDSON_CONFIG ?? {};

function item(label, ok, detail = "") {
  const li = document.createElement("li");
  li.className = ok ? "ok" : "error";
  li.textContent = `${ok ? "OK" : "NG"} ${label}${detail ? `: ${detail}` : ""}`;
  return li;
}

function renderConfigChecks() {
  const list = document.querySelector("#configChecks");
  list.innerHTML = "";
  list.append(
    item("connpassId", Boolean(config.connpassId), config.connpassId || "未設定"),
    item("boardUrl", Boolean(config.boardUrl), config.boardUrl || "未設定"),
  );
}

async function runApiChecks() {
  const list = document.querySelector("#apiChecks");
  list.innerHTML = "";

  try {
    const seats = await fetchSeats();
    list.append(item("fetchSeats", true, `${seats.length}件`));
  } catch (error) {
    list.append(item("fetchSeats", false, error.message));
  }

  try {
    const reservations = await fetchReservations();
    list.append(item("fetchReservations", true, `${reservations.length}件`));
  } catch (error) {
    list.append(item("fetchReservations", false, error.message));
  }
}

function runWebMcpChecks() {
  const list = document.querySelector("#webMcpChecks");
  const status = webMcpStatus();
  list.innerHTML = "";
  list.append(
    item("modelContext", status.available, status.available ? "利用可能" : "未検出"),
    item("tool registration", status.hasRegisterTool, "命令型ツール"),
    item("action registration", status.hasRegisterAction, "宣言型アクション"),
  );

  const tools = registerImperativeWebMcpTools();
  const action = registerDeclarativeWebMcpReservation();
  list.append(
    item("registerImperativeWebMcpTools", tools.registered, tools.reason),
    item("registerDeclarativeWebMcpReservation", action.registered, action.reason),
  );
}

renderConfigChecks();
document.querySelector("#runApiChecks").addEventListener("click", runApiChecks);
document.querySelector("#runWebMcpChecks").addEventListener("click", runWebMcpChecks);
