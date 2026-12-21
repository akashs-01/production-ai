const CONFIG = {
  chatEndpoint: "/v1/chat",
  streamEndpoint: "/v1/chat/stream",
  maxLength: 2000,
};

const STORAGE_KEYS = {
  apiKey: "streaming_llm_api_key",
  temperature: "streaming_llm_temperature",
  mode: "streaming_llm_mode",
};

const els = {
  apiKeyInput: document.getElementById("apiKeyInput"),
  toggleKeyBtn: document.getElementById("toggleKeyBtn"),
  temperatureInput: document.getElementById("temperatureInput"),
  temperatureValue: document.getElementById("temperatureValue"),
  modeButtons: document.querySelectorAll(".seg-btn"),
  clearBtn: document.getElementById("clearBtn"),
  errorBanner: document.getElementById("errorBanner"),
  errorMessage: document.getElementById("errorMessage"),
  dismissErrorBtn: document.getElementById("dismissErrorBtn"),
  chatContainer: document.getElementById("chatContainer"),
  emptyState: document.getElementById("emptyState"),
  chatForm: document.getElementById("chatForm"),
  messageInput: document.getElementById("messageInput"),
  charCount: document.getElementById("charCount"),
  sendBtn: document.getElementById("sendBtn"),
  stopBtn: document.getElementById("stopBtn"),
  statusPill: document.getElementById("statusPill"),
  statusText: document.getElementById("statusText"),
};

let currentMode = localStorage.getItem(STORAGE_KEYS.mode) || "stream";
let activeController = null;

// Initialize persisted state
function init() {
  const savedKey = sessionStorage.getItem(STORAGE_KEYS.apiKey);
  if (savedKey) els.apiKeyInput.value = savedKey;

  const savedTemp = localStorage.getItem(STORAGE_KEYS.temperature);
  if (savedTemp !== null) {
    els.temperatureInput.value = savedTemp;
    els.temperatureValue.textContent = Number(savedTemp).toFixed(1);
  }

  setMode(currentMode);
  updateCharCount();
  bindEvents();
}

function bindEvents() {
  els.apiKeyInput.addEventListener("input", () => {
    sessionStorage.setItem(STORAGE_KEYS.apiKey, els.apiKeyInput.value.trim());
  });

  els.toggleKeyBtn.addEventListener("click", () => {
    const isPassword = els.apiKeyInput.type === "password";
    els.apiKeyInput.type = isPassword ? "text" : "password";
    els.toggleKeyBtn.textContent = isPassword ? "Hide" : "Show";
  });

  els.temperatureInput.addEventListener("input", () => {
    const val = Number(els.temperatureInput.value).toFixed(1);
    els.temperatureValue.textContent = val;
    localStorage.setItem(STORAGE_KEYS.temperature, val);
  });

  els.modeButtons.forEach((btn) => {
    btn.addEventListener("click", () => setMode(btn.dataset.mode));
  });

  els.clearBtn.addEventListener("click", clearChat);
  els.dismissErrorBtn.addEventListener("click", hideError);

  els.messageInput.addEventListener("input", () => {
    updateCharCount();
    autoResizeTextarea();
  });

  els.messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      if (!els.sendBtn.disabled) {
        els.chatForm.requestSubmit();
      }
    }
  });

  els.chatForm.addEventListener("submit", handleSubmit);
  els.stopBtn.addEventListener("click", stopActiveRequest);

  document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      els.messageInput.value = chip.dataset.prompt || "";
      updateCharCount();
      autoResizeTextarea();
      els.messageInput.focus();
    });
  });
}

function setMode(mode) {
  currentMode = mode === "standard" ? "standard" : "stream";
  localStorage.setItem(STORAGE_KEYS.mode, currentMode);

  els.modeButtons.forEach((btn) => {
    const isActive = btn.dataset.mode === currentMode;
    btn.classList.toggle("active", isActive);
    btn.setAttribute("aria-checked", String(isActive));
  });
}

function setStatus(state, label) {
  els.statusPill.dataset.state = state;
  els.statusText.textContent = label;
}

function showError(message) {
  els.errorMessage.textContent = message;
  els.errorBanner.hidden = false;
  setStatus("error", "Error");
}

function hideError() {
  els.errorBanner.hidden = true;
  els.errorMessage.textContent = "";
}

function updateCharCount() {
  const len = els.messageInput.value.length;
  els.charCount.textContent = `${len} / ${CONFIG.maxLength}`;
}

function autoResizeTextarea() {
  els.messageInput.style.height = "auto";
  els.messageInput.style.height = `${Math.min(els.messageInput.scrollHeight, 180)}px`;
}

function clearChat() {
  stopActiveRequest();
  hideError();
  els.chatContainer.querySelectorAll(".message").forEach((node) => node.remove());
  els.emptyState.hidden = false;
  setStatus("idle", "Ready");
}

function appendMessage(role, text = "") {
  els.emptyState.hidden = true;

  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}`;

  const roleEl = document.createElement("div");
  roleEl.className = "message-role";
  roleEl.textContent = role === "user" ? "You" : "Assistant";

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.textContent = text;

  const meta = document.createElement("div");
  meta.className = "message-meta";

  wrapper.append(roleEl, bubble, meta);
  els.chatContainer.appendChild(wrapper);
  scrollToBottom();

  return { wrapper, bubble, meta };
}

function addMetaTag(metaEl, text) {
  const tag = document.createElement("span");
  tag.className = "meta-tag";
  tag.textContent = text;
  metaEl.appendChild(tag);
}

function scrollToBottom() {
  els.chatContainer.scrollTop = els.chatContainer.scrollHeight;
}

function setBusy(isBusy) {
  els.sendBtn.disabled = isBusy;
  els.stopBtn.hidden = !isBusy;
  els.messageInput.disabled = isBusy;
}

function stopActiveRequest() {
  if (activeController) {
    activeController.abort();
    activeController = null;
  }
}

async function parseErrorResponse(response) {
  try {
    const data = await response.json();
    if (typeof data.detail === "string") {
      return `HTTP ${response.status}: ${data.detail}`;
    }
    if (Array.isArray(data.detail)) {
      const msg = data.detail.map((item) => item.msg).join(", ");
      return `HTTP ${response.status}: ${msg}`;
    }
  } catch {
    // Fallback to status text below
  }
  return `HTTP ${response.status}: ${response.statusText || "Request failed"}`;
}

async function handleSubmit(event) {
  event.preventDefault();
  hideError();

  const message = els.messageInput.value.trim();
  const apiKey = els.apiKeyInput.value.trim();
  const temperature = Number(els.temperatureInput.value);

  if (!message) return;

  if (!apiKey) {
    showError("Please enter your X-API-Key before sending a request.");
    els.apiKeyInput.focus();
    return;
  }

  appendMessage("user", message);
  els.messageInput.value = "";
  updateCharCount();
  autoResizeTextarea();

  const assistantMsg = appendMessage("assistant", "");
  activeController = new AbortController();
  setBusy(true);

  const startedAt = performance.now();

  try {
    if (currentMode === "stream") {
      await sendStreamingRequest(
        { message, temperature },
        apiKey,
        assistantMsg,
        activeController.signal,
        startedAt
      );
    } else {
      await sendStandardRequest(
        { message, temperature },
        apiKey,
        assistantMsg,
        activeController.signal,
        startedAt
      );
    }
  } catch (err) {
    if (err.name === "AbortError") {
      addMetaTag(assistantMsg.meta, "stopped");
      setStatus("idle", "Stopped");
    } else {
      showError(err.message || "Network error while contacting API.");
      if (!assistantMsg.bubble.textContent) {
        assistantMsg.bubble.textContent = "Request failed.";
      }
      addMetaTag(assistantMsg.meta, "error");
    }
  } finally {
    assistantMsg.bubble.classList.remove("is-streaming");
    activeController = null;
    setBusy(false);
    els.messageInput.focus();
  }
}

async function sendStandardRequest(payload, apiKey, assistantMsg, signal, startedAt) {
  setStatus("loading", "Waiting...");

  const response = await fetch(CONFIG.chatEndpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": apiKey,
    },
    body: JSON.stringify(payload),
    signal,
  });

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response));
  }

  const data = await response.json();
  const elapsed = ((performance.now() - startedAt) / 1000).toFixed(2);

  assistantMsg.bubble.textContent = data.answer ?? "";
  if (data.model) addMetaTag(assistantMsg.meta, `model: ${data.model}`);
  if (typeof data.cached === "boolean") {
    addMetaTag(assistantMsg.meta, data.cached ? "cached" : "live");
  }
  addMetaTag(assistantMsg.meta, `${elapsed}s`);

  setStatus("idle", "Ready");
  scrollToBottom();
}

async function sendStreamingRequest(payload, apiKey, assistantMsg, signal, startedAt) {
  setStatus("streaming", "Streaming...");
  assistantMsg.bubble.classList.add("is-streaming");

  const response = await fetch(CONFIG.streamEndpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "text/event-stream",
      "X-API-Key": apiKey,
    },
    body: JSON.stringify(payload),
    signal,
  });

  if (!response.ok) {
    throw new Error(await parseErrorResponse(response));
  }

  if (!response.body) {
    throw new Error("Streaming is not supported by this browser.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";
  let doneEventReceived = false;

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });

    // Process complete SSE events separated by a blank line
    const events = buffer.split(/\r?\n\r?\n/);
    buffer = events.pop() ?? "";

    for (const rawEvent of events) {
      const lines = rawEvent.split(/\r?\n/);
      let eventType = "message";
      const dataParts = [];

      for (const line of lines) {
        if (line.startsWith("event:")) {
          eventType = line.slice(6).trim();
        } else if (line.startsWith("data:")) {
          dataParts.push(line.slice(5).trimStart());
        }
      }

      if (eventType === "done") {
        doneEventReceived = true;
        break;
      }

      if (dataParts.length > 0) {
        assistantMsg.bubble.textContent += dataParts.join("\n");
        scrollToBottom();
      }
    }

    if (doneEventReceived) break;
  }

  const elapsed = ((performance.now() - startedAt) / 1000).toFixed(2);
  addMetaTag(assistantMsg.meta, "SSE stream");
  addMetaTag(assistantMsg.meta, `${elapsed}s`);
  setStatus("idle", "Ready");
}

init();
