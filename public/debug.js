import {
  fetchReservations,
  fetchSeats,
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

async function readReservationFormStatus() {
  const response = await fetch("./index.html", { cache: "no-store" });
  const html = await response.text();
  const documentFromIndex = new DOMParser().parseFromString(html, "text/html");
  const form = documentFromIndex.querySelector("#reservationForm");

  return {
    exists: Boolean(form),
    toolname: form?.getAttribute("toolname") ?? "",
    hasDescription: Boolean(form?.getAttribute("tooldescription")),
    autoSubmit: Boolean(form?.hasAttribute("toolautosubmit")),
    seatIdName: form?.querySelector("#seatId")?.getAttribute("name") ?? "",
  };
}

async function runWebMcpChecks() {
  const list = document.querySelector("#webMcpChecks");
  const status = webMcpStatus();
  list.innerHTML = "";
  list.append(
    item("modelContext", status.available, status.available ? "利用可能" : "未検出"),
    item("tool registration", status.hasRegisterTool, "命令型ツール"),
  );

  const tools = registerImperativeWebMcpTools();
  list.append(item("registerImperativeWebMcpTools", tools.registered, tools.reason));

  try {
    const form = await readReservationFormStatus();
    list.append(
      item("reservation form", form.exists, "宣言型 WebMCP form"),
      item("toolname", form.toolname === "reserve_seat", form.toolname || "未設定"),
      item("tooldescription", form.hasDescription, form.hasDescription ? "設定済み" : "未設定"),
      item("toolautosubmit", form.autoSubmit, form.autoSubmit ? "設定済み" : "未設定"),
      item("seatId field name", form.seatIdName === "seatId", form.seatIdName || "未設定"),
    );
  } catch (error) {
    list.append(item("declarative form check", false, error.message));
  }
}

renderConfigChecks();
document.querySelector("#runApiChecks").addEventListener("click", runApiChecks);
document.querySelector("#runWebMcpChecks").addEventListener("click", runWebMcpChecks);
