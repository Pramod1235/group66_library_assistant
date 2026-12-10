"use strict";

const $ = (selector) => document.querySelector(selector);
const conversation = $("#conversation");
const messageInput = $("#message");
const sendButton = $("#send");
const newChatButton = $("#new-chat");
const welcomeTemplate = $("#welcome").cloneNode(true);
let sessionId = makeSessionId();
let busy = false;
let inventory = {};
let inventoryLoaded = false;
let inventoryRequest = 0;
let appliedDates = {};

function makeSessionId() {
  return globalThis.crypto?.randomUUID?.() || `web-${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

function icon(name, className = "") {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("aria-hidden", "true");
  if (className) svg.setAttribute("class", className);
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
  use.setAttribute("href", `#i-${name}`);
  svg.append(use);
  return svg;
}

$("#today").textContent = new Intl.DateTimeFormat(undefined, {month: "short", day: "numeric", year: "numeric"}).format(new Date());

async function request(url, options = {}) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 20000);
  try {
    const response = await fetch(url, {...options, signal: controller.signal});
    if (!response.ok) throw new Error(`Server returned ${response.status}`);
    return await response.json();
  } finally {
    clearTimeout(timeout);
  }
}

function updateComposer() {
  sendButton.disabled = busy || !messageInput.value.trim();
  $("#character-count").textContent = `${messageInput.value.length.toLocaleString()} / 1,000`;
  messageInput.style.height = "auto";
  messageInput.style.height = `${Math.min(messageInput.scrollHeight, 130)}px`;
}

function addMessage(text, role, pending = false) {
  const message = document.createElement("div");
  message.className = `message ${role}${pending ? " pending" : ""}`;
  const label = document.createElement("span");
  label.className = "message-label";
  label.textContent = role === "user" ? "You" : "Library assistant";
  const body = document.createElement("div");
  body.className = "message-body";
  body.textContent = text;
  message.append(label, body);
  conversation.append(message);
  conversation.scrollTop = conversation.scrollHeight;
  return message;
}

async function sendMessage(text) {
  text = text.trim();
  if (!text || busy) return;
  busy = true;
  newChatButton.disabled = true;
  messageInput.readOnly = true;
  document.querySelectorAll(".equipment-card").forEach((card) => { card.disabled = true; });
  $("#chat-error").hidden = true;
  $("#welcome")?.remove();
  const userMessage = addMessage(text, "user");
  messageInput.value = "";
  updateComposer();
  const pending = addMessage("Working on your request…", "assistant", true);
  try {
    const data = await request("/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({session_id: sessionId, message: text}),
    });
    if (typeof data.reply !== "string") throw new Error("Invalid reply");
    pending.remove();
    addMessage(data.reply, "assistant");
    await loadInventory(false);
  } catch (error) {
    pending.remove();
    userMessage.remove();
    // Keep the draft so a failed request can be reviewed and retried.
    if (!messageInput.value.trim()) messageInput.value = text;
    const errorBox = $("#chat-error");
    errorBox.textContent = "We couldn’t confirm your request. Your message is ready to retry. If it was a loan, return, or reservation, check its status before sending again.";
    errorBox.hidden = false;
  } finally {
    busy = false;
    newChatButton.disabled = false;
    messageInput.readOnly = false;
    document.querySelectorAll(".equipment-card").forEach((card) => { card.disabled = false; });
    updateComposer();
    messageInput.focus({preventScroll: true});
  }
}

$("#chat-form").addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(messageInput.value);
});
messageInput.addEventListener("input", updateComposer);
messageInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    sendMessage(messageInput.value);
  }
});
conversation.addEventListener("click", (event) => {
  const action = event.target.closest("[data-prompt]");
  if (action) sendMessage(action.dataset.prompt);
});

newChatButton.addEventListener("click", () => {
  if (busy) return;
  if (conversation.querySelector(".message") && !window.confirm("Start a new conversation? This clears the messages shown here. Existing loans and reservations are kept.")) return;
  sessionId = makeSessionId();
  conversation.replaceChildren(welcomeTemplate.cloneNode(true));
  messageInput.value = "";
  $("#chat-error").hidden = true;
  updateComposer();
  messageInput.focus();
});

const equipmentIcons = {Projector: "projector", Camera: "camera", "Cleaning robot": "robot", Drone: "drone", Speakers: "speaker"};

function renderInventory() {
  const list = $("#inventory-list");
  list.replaceChildren();
  const query = $("#search").value.trim().toLowerCase();
  const entries = Object.entries(inventory).filter(([name]) => name.toLowerCase().includes(query));
  if (!entries.length) {
    const empty = document.createElement("p");
    empty.className = "empty-state";
    empty.textContent = query ? "No equipment matches your search. Try a different name." : "No equipment is listed yet.";
    list.append(empty);
  }
  for (const [name, counts] of entries) {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "equipment-card";
    const art = document.createElement("span");
    art.className = "equipment-art";
    art.append(icon(equipmentIcons[name] || "book"));
    const details = document.createElement("span");
    const title = document.createElement("span");
    title.className = "equipment-name";
    title.textContent = name;
    const count = document.createElement("span");
    count.className = `availability${counts.available === 0 ? " unavailable" : ""}`;
    count.textContent = `${counts.available} of ${counts.total} available`;
    details.append(title, count);
    card.append(art, details, icon("arrow", "card-arrow"));
    card.setAttribute("aria-label", `${name}: ${count.textContent}. Ask about availability.`);
    card.disabled = busy;
    card.addEventListener("click", () => {
      let prompt = `How many ${name.toLowerCase()} are available?`;
      if (appliedDates.start) prompt = `How many ${name.toLowerCase()} are available from ${appliedDates.start} to ${appliedDates.end || appliedDates.start}?`;
      sendMessage(prompt);
    });
    list.append(card);
  }
  const total = Object.values(inventory).reduce((sum, counts) => sum + counts.available, 0);
  $("#inventory-summary").textContent = query ? `${entries.length} matching equipment types` : `${total} copies available · ${appliedDates.start ? "selected dates" : "today"}`;
}

async function loadInventory(showLoading = true) {
  const requestId = ++inventoryRequest;
  const list = $("#inventory-list");
  const errorBox = $("#inventory-error");
  errorBox.hidden = true;
  list.setAttribute("aria-busy", "true");
  if (showLoading && !inventoryLoaded) {
    list.replaceChildren();
    for (let i = 0; i < 5; i++) {
      const skeleton = document.createElement("div");
      skeleton.className = "skeleton";
      skeleton.setAttribute("aria-hidden", "true");
      list.append(skeleton);
    }
  }
  try {
    const params = new URLSearchParams(appliedDates);
    const data = await request(`/inventory?${params}`);
    if (requestId !== inventoryRequest) return;
    if (data.error) throw new Error(data.error);
    inventory = data;
    inventoryLoaded = true;
    renderInventory();
  } catch (error) {
    if (requestId !== inventoryRequest) return;
    errorBox.textContent = "Equipment availability couldn’t be refreshed. Select Refresh to try again.";
    errorBox.hidden = false;
    $("#inventory-summary").textContent = inventoryLoaded ? "Last loaded availability · may be out of date" : "Availability unavailable";
    if (!inventoryLoaded) list.replaceChildren();
  } finally {
    if (requestId === inventoryRequest) list.setAttribute("aria-busy", "false");
  }
}

$("#search").addEventListener("input", () => { if (inventoryLoaded) renderInventory(); });
$("#refresh").addEventListener("click", () => loadInventory());
$("#start-date").addEventListener("input", () => {
  $("#end-date").min = $("#start-date").value;
});
$("#filter-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const start = $("#start-date").value;
  const end = $("#end-date").value;
  const startInput = $("#start-date");
  startInput.setCustomValidity(end && !start ? "Choose a start date first." : "");
  if (!event.target.reportValidity()) return;
  appliedDates = start ? {start, end: end || start} : {};
  loadInventory();
});
$("#start-date").addEventListener("input", () => $("#start-date").setCustomValidity(""));
$("#clear-dates").addEventListener("click", () => {
  $("#start-date").value = "";
  $("#end-date").value = "";
  $("#end-date").removeAttribute("min");
  $("#start-date").setCustomValidity("");
  appliedDates = {};
  loadInventory();
});

updateComposer();
loadInventory();
