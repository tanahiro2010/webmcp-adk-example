const config = window.HANDSON_CONFIG ?? {};
const apiBase = `${stripTrailingSlash(config.boardUrl ?? "")}/api`;

const state = {
  seats: [],
  reservations: [],
};

const webMcpRegistrationState = {
  imperative: false,
  declarative: false,
};

function stripTrailingSlash(value) {
  return String(value).replace(/\/+$/, "");
}

function requireConfig() {
  if (!config.connpassId || !config.boardUrl) {
    throw new Error("public/config.js に connpassId と boardUrl を設定してください。");
  }
}

async function requestJson(path, options = {}) {
  requireConfig();
  const response = await fetch(`${apiBase}${path}`, {
    headers: {
      "content-type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  const text = await response.text();
  const data = text ? JSON.parse(text) : null;
  if (!response.ok) {
    const error = new Error(data?.message ?? data?.error ?? response.statusText);
    error.status = response.status;
    error.code = data?.code;
    error.body = data;
    throw error;
  }
  return data;
}

export async function fetchSeats() {
  const data = await requestJson("/seats");
  return Array.isArray(data) ? data : data.seats ?? [];
}

export async function fetchSeatDetail(seatId) {
  return requestJson(`/seats/${encodeURIComponent(seatId)}`);
}

export async function reserveSeat({ seatId, displayName, note = "" }) {
  return requestJson("/reservations", {
    method: "POST",
    body: JSON.stringify({
      seatId,
      connpassId: config.connpassId,
      displayName: displayName || config.connpassId,
      note,
    }),
  });
}

export async function fetchReservations() {
  const data = await requestJson("/reservations");
  return Array.isArray(data) ? data : data.reservations ?? [];
}

function seatIsAvailable(seat) {
  return seat.available !== false && seat.status !== "reserved" && !seat.reservedBy;
}

function seatTags(seat) {
  return Array.isArray(seat.tags) ? seat.tags : [];
}

function normalizeSeat(seat) {
  return {
    id: seat.id,
    label: seat.label ?? seat.name ?? seat.id,
    zone: seat.zone ?? seat.area ?? "会場",
    tags: seatTags(seat),
    available: seatIsAvailable(seat),
    raw: seat,
  };
}

function renderSeats(seats) {
  const grid = document.querySelector("#seatGrid");
  if (!grid) return;

  grid.innerHTML = "";
  for (const seat of seats) {
    const normalized = normalizeSeat(seat);
    const button = document.createElement("button");
    button.type = "button";
    button.className = `seat ${normalized.available ? "available" : "reserved"}`;
    button.disabled = !normalized.available;
    button.innerHTML = `
      <strong>${escapeHtml(normalized.label)}</strong>
      <span>${escapeHtml(normalized.zone)}</span>
      <span class="tags">${normalized.tags
        .map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`)
        .join("")}</span>
      <span>${normalized.available ? "予約できます" : "予約済み"}</span>
    `;
    button.addEventListener("click", () => {
      document.querySelector("#seatId").value = normalized.id;
      document.querySelector("#displayName").value ||= config.connpassId;
    });
    grid.append(button);
  }
}

function renderReservations(reservations) {
  const list = document.querySelector("#reservationList");
  if (!list) return;

  list.innerHTML = "";
  for (const reservation of reservations) {
    const item = document.createElement("li");
    item.textContent = `${reservation.seatId ?? reservation.seat?.id ?? "-"} / ${
      reservation.displayName ?? reservation.connpassId ?? "anonymous"
    }`;
    list.append(item);
  }
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function setStatus(message, className = "") {
  const status = document.querySelector("#status");
  if (!status) return;
  status.textContent = message;
  status.className = `status ${className}`;
}

function setResult(value) {
  const result = document.querySelector("#result");
  if (!result) return;
  result.textContent = typeof value === "string" ? value : JSON.stringify(value, null, 2);
}

async function loadSeats() {
  setStatus("空席を読み込んでいます...");
  state.seats = await fetchSeats();
  renderSeats(state.seats);
  setStatus(`${state.seats.length}件の席を読み込みました。`, "ok");
  return state.seats;
}

async function loadReservations() {
  state.reservations = await fetchReservations();
  renderReservations(state.reservations);
  return state.reservations;
}

export function modelContext() {
  return document.modelContext ?? window.modelContext ?? window.mcpb?.modelContext ?? null;
}

export function registerTool(definition, handler) {
  const context = modelContext();
  if (!context) return null;
  if (typeof context.registerTool === "function") {
    return context.registerTool(definition, handler);
  }
  if (typeof context.tools?.register === "function") {
    return context.tools.register(definition, handler);
  }
  if (typeof context.addTool === "function") {
    return context.addTool(definition, handler);
  }
  return null;
}

export function registerAction(definition, handler) {
  const context = modelContext();
  if (!context) return null;
  if (typeof context.registerAction === "function") {
    return context.registerAction(definition, handler);
  }
  if (typeof context.actions?.register === "function") {
    return context.actions.register(definition, handler);
  }
  return null;
}

export function webMcpStatus() {
  const context = modelContext();
  return {
    available: Boolean(context),
    hasRegisterTool: Boolean(
      context?.registerTool ?? context?.tools?.register ?? context?.addTool,
    ),
    hasRegisterAction: Boolean(context?.registerAction ?? context?.actions?.register),
  };
}

export function registerImperativeWebMcpTools() {
  const status = webMcpStatus();
  if (!status.available) {
    return { registered: false, reason: "document.modelContext is not available" };
  }
  if (webMcpRegistrationState.imperative) {
    return { registered: true, reason: "already registered" };
  }
  if (!status.hasRegisterTool) {
    return { registered: false, reason: "tool registration API is not available" };
  }

  registerTool(
    {
      name: "list_available_seats",
      description: "List available seats. Optionally filter by front, aisle, quiet, or pair.",
      inputSchema: {
        type: "object",
        properties: {
          tag: {
            type: "string",
            enum: ["front", "aisle", "quiet", "pair"],
          },
        },
      },
    },
    async ({ tag } = {}) => {
      const seats = await fetchSeats();
      return seats
        .filter((seat) => seatIsAvailable(seat) && (!tag || seatTags(seat).includes(tag)))
        .map(normalizeSeat);
    },
  );

  registerTool(
    {
      name: "get_seat_detail",
      description: "Get detailed information for a single seat ID.",
      inputSchema: {
        type: "object",
        required: ["seatId"],
        properties: {
          seatId: { type: "string" },
        },
      },
    },
    async ({ seatId }) => fetchSeatDetail(seatId),
  );

  registerTool(
    {
      name: "list_reservations",
      description: "List current reservations visible to this booking board.",
      inputSchema: {
        type: "object",
        properties: {},
      },
    },
    async () => fetchReservations(),
  );

  webMcpRegistrationState.imperative = true;
  return { registered: true, reason: "registered" };
}

export function registerDeclarativeWebMcpReservation() {
  const status = webMcpStatus();
  if (!status.available) {
    return { registered: false, reason: "document.modelContext is not available" };
  }
  if (webMcpRegistrationState.declarative) {
    return { registered: true, reason: "already registered" };
  }
  if (!status.hasRegisterAction) {
    return { registered: false, reason: "action registration API is not available" };
  }

  registerAction(
    {
      name: "reserve_seat",
      title: "Reserve one seat",
      description: "Reserve exactly one seat for the configured connpass ID.",
      inputSchema: {
        type: "object",
        required: ["seatId"],
        properties: {
          seatId: { type: "string" },
          displayName: { type: "string" },
          note: { type: "string" },
        },
      },
      form: {
        selector: "#reservationForm",
        fields: {
          seatId: "#seatId",
          displayName: "#displayName",
          note: "#note",
        },
      },
    },
    async ({ seatId, displayName, note } = {}) =>
      reserveSeat({
        seatId,
        displayName: displayName || config.connpassId,
        note,
      }),
  );

  webMcpRegistrationState.declarative = true;
  return { registered: true, reason: "registered" };
}

async function handleReservationSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const formData = new FormData(form);
  setResult("予約しています...");

  try {
    const result = await reserveSeat({
      seatId: String(formData.get("seatId") ?? "").trim(),
      displayName: String(formData.get("displayName") ?? "").trim(),
      note: String(formData.get("note") ?? "").trim(),
    });
    setResult(result);
    await Promise.all([loadSeats(), loadReservations()]);
  } catch (error) {
    setResult({
      status: "failure",
      code: error.code,
      message: error.message,
      detail: error.body,
    });
  }
}

async function boot() {
  const reservationForm = document.querySelector("#reservationForm");
  if (!reservationForm) return;

  document.querySelector("#displayName").value ||= config.connpassId ?? "";
  document.querySelector("#refreshSeats").addEventListener("click", () => {
    loadSeats().catch((error) => setStatus(error.message, "error"));
  });
  document.querySelector("#refreshReservations").addEventListener("click", () => {
    loadReservations().catch((error) => setResult(error.message));
  });
  reservationForm.addEventListener("submit", handleReservationSubmit);

  registerImperativeWebMcpTools();
  registerDeclarativeWebMcpReservation();

  try {
    await Promise.all([loadSeats(), loadReservations()]);
  } catch (error) {
    setStatus(error.message, "error");
  }
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", boot);
} else {
  boot();
}
