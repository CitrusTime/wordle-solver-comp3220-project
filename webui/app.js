// webui/app.js
/*
    Wordle Solver GUI Frontend
    Talks to the Python backend via pywebview.api (window.pywebview.api).
    Modes: manual / assisted human game, plus an always-available autonomous solver.
*/

let API = null;
window.addEventListener("pywebviewready", () => {
  API = window.pywebview.api;
  fetchState();
});

const LENGTHS = [5, 6, 7, 8, 9, 10];

// DOM references
const els = {
  mode: document.getElementById("mode"),
  agent: document.getElementById("agent"),
  length: document.getElementById("length"),
  secretSource: document.getElementById("secret-source"),
  customSecret: document.getElementById("custom-secret"),
  newGame: document.getElementById("new-game"),

  guessInput: document.getElementById("guess-input"),
  guessSubmit: document.getElementById("guess-submit"),
  board: document.getElementById("board"),
  keyboard: document.getElementById("keyboard"),
  guessStatus: document.getElementById("guess-status"),
  candidatesInfo: document.getElementById("candidates-info"),

  assistedCard: document.getElementById("assisted-card"),
  agentChip: document.getElementById("agent-chip"),
  suggestionWord: document.getElementById("suggestion-word"),
  suggestionCandidates: document.getElementById("suggestion-candidates"),
  useSuggestion: document.getElementById("use-suggestion"),

  topStatus: document.getElementById("top-status"),

  solverCard: document.getElementById("solver-card"),
  solverAgent: document.getElementById("solver-agent"),
  solverSecretSource: document.getElementById("solver-secret-source"),
  solverCustomSecret: document.getElementById("solver-custom-secret"),
  seedFromCurrent: document.getElementById("seed-from-current"),
  solverStart: document.getElementById("solver-start"),
  solverStop: document.getElementById("solver-stop"),
  solverStep: document.getElementById("solver-step"),
  solverStatusText: document.getElementById("solver-status-text"),
  solverTurnText: document.getElementById("solver-turn-text"),
  solverCandText: document.getElementById("solver-cand-text"),
  solverLog: document.getElementById("solver-log"),
  solverPill: document.getElementById("solver-pill"),

  toast: document.getElementById("toast"),
};

let state = {};
let previewLength = null; // length picked in the toolbar, before New Game
let pollTimer = null;
let guessInputFocused = false;

// Solver replay: show the agent's guesses as if typed by a player
let replay = { active: false, shown: 0, busy: false, run: 0 };
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));

function resetReplay(active, shown = 0) {
  replay = { active, shown, busy: false, run: replay.run + 1 };
  els.guessInput.value = "";
}

async function playReplay() {
  if (!replay.active || replay.busy) return;
  const run = replay.run;
  replay.busy = true;
  while (run === replay.run && replay.shown < (state.solver_guesses || []).length) {
    const word = state.solver_guesses[replay.shown].word;
    for (const ch of word) {
      await sleep(150);
      if (run !== replay.run) return;
      els.guessInput.value += ch;
    }
    const enter = els.keyboard.querySelector('[data-key="ENTER"]');
    await sleep(250);
    if (run !== replay.run) return;
    enter.style.filter = "brightness(0.7)";
    await sleep(200);
    enter.style.filter = "";
    if (run !== replay.run) return;
    els.guessInput.value = "";
    replay.shown++;
    render(state);
    await sleep(600);
  }
  if (run === replay.run) replay.busy = false;
}

// Log lines up to (not including) the first guess not yet on the board
function visibleLog(s) {
  const log = s.solver_log || [];
  if (!replay.active) return log;
  const next = log.findIndex((t) => t.startsWith(`Guess ${replay.shown + 1}:`));
  return next === -1 ? log : log.slice(0, next);
}

function solverView(s) {
  const guesses = (s.solver_guesses || []).slice(0, replay.shown);
  const line = visibleLog(s).filter((t) => /^(Guess|Seeded)/.test(t)).pop();
  const left = line && line.match(/candidates: (\d+)/);
  const caughtUp = replay.shown === (s.solver_guesses || []).length;
  const over = caughtUp && ["solved", "failed"].includes(s.solver_status);
  return {
    length: s.solver_length,
    guesses,
    status: "solver",
    message: over ? visibleLog(s).slice(-1)[0] : `Guess ${guesses.length}/6`,
    candidatesText: left ? `Candidates remaining: ${left[1]}` : "",
    topText: over ? fmtStatus(s.solver_status) : "Agent is playing…",
  };
}

// Helpers
function fbClass(c) {
  if (c === "G") return "green";
  if (c === "Y") return "yellow";
  return "gray";
}

function toast(msg, ms = 2500) {
  els.toast.textContent = msg;
  els.toast.classList.add("show");
  setTimeout(() => els.toast.classList.remove("show"), ms);
}

function fmtStatus(s) {
  const map = {
    idle: "Idle",
    running: "Running…",
    solved: "Solved!",
    failed: "Failed",
    stopped: "Stopped",
  };
  return map[s] || s;
}

function setEnabled(el, bool) {
  if (!el) return;
  el.disabled = !bool;
}

// Build board / keyboard
function buildBoard(length = 5) {
  els.board.innerHTML = "";
  els.board.style.setProperty("--cols", length);
  for (let r = 0; r < 6; r++) {
    const row = document.createElement("div");
    row.className = "board-row";
    for (let c = 0; c < length; c++) {
      const tile = document.createElement("div");
      tile.className = "tile";
      tile.dataset.r = r;
      tile.dataset.c = c;
      row.appendChild(tile);
    }
    els.board.appendChild(row);
  }
}

function buildKeyboard() {
  const rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"];
  els.keyboard.innerHTML = "";
  rows.forEach((letters, i) => {
    const row = document.createElement("div");
    row.className = "row";
    letters.split("").forEach((ch) => {
      const k = document.createElement("button");
      k.type = "button";
      k.className = "key";
      k.textContent = ch;
      k.dataset.key = ch.toLowerCase();
      row.appendChild(k);
    });
    if (i === 2) {
      const bs = document.createElement("button");
      bs.type = "button";
      bs.className = "key wide";
      bs.textContent = "⌫";
      bs.dataset.key = "BACKSPACE";
      row.appendChild(bs);
      const enter = document.createElement("button");
      enter.type = "button";
      enter.className = "key wide";
      enter.textContent = "Enter";
      enter.dataset.key = "ENTER";
      row.appendChild(enter);
    }
    els.keyboard.appendChild(row);
  });
}

// Rendering
function renderBoard(state) {
  const length = state.length || 5;
  if (els.board.querySelectorAll(".tile").length !== 6 * length) buildBoard(length);
  els.guessInput.maxLength = length;
  els.guessInput.placeholder = `Type a ${length}-letter word and press Enter`;
  const tiles = els.board.querySelectorAll(".tile");
  for (let r = 0; r < 6; r++) {
    for (let c = 0; c < length; c++) {
      const t = tiles[r * length + c];
      const g = state.guesses && state.guesses[r];
      if (g && c < g.word.length) {
        t.textContent = g.word[c].toUpperCase();
        t.className = "tile reveal " + fbClass(g.feedback[c]);
      } else {
        t.textContent = "";
        t.className = "tile";
      }
    }
  }
}

function renderKeyboard(state) {
  const best = {};
  const pri = { G: 3, Y: 2, B: 1 };
  (state.guesses || []).forEach((g) => {
    for (let i = 0; i < g.word.length; i++) {
      const ch = g.word[i];
      const fb = g.feedback[i];
      if (!best[ch] || pri[fb] > pri[best[ch]]) best[ch] = fb;
    }
  });

  els.keyboard.querySelectorAll(".key").forEach((k) => {
    const ch = k.dataset.key;
    if (ch === "BACKSPACE" || ch === "ENTER") return;
    k.className = "key" + (best[ch] ? " " + fbClass(best[ch]) : "");
  });
}

function renderTopStatus(state) {
  if (state.status === "playing") {
    els.topStatus.textContent = `Turn ${state.turn}/${state.max_guesses}  •  ${state.candidates} candidates`;
  } else if (state.status === "won") {
    els.topStatus.textContent = `Solved! ${state.secret ? state.secret.toUpperCase() : ""}`;
  } else if (state.status === "lost") {
    els.topStatus.textContent = `Game over. Word was ${state.secret ? state.secret.toUpperCase() : ""}`;
  } else {
    els.topStatus.textContent = "Start a new game";
  }
}

function renderGuessStatus(state) {
  els.guessStatus.textContent = state.message || "";
  const canGuess = state.status === "playing";
  setEnabled(els.guessInput, canGuess);
  setEnabled(els.guessSubmit, canGuess);
  els.candidatesInfo.textContent = canGuess
    ? `Candidates remaining: ${state.candidates}`
    : "";
}

function renderAssisted(state) {
  const assisted = state.mode === "assisted" && state.status === "playing";
  els.assistedCard.classList.toggle("hidden", !assisted);
  if (!assisted) return;
  els.agentChip.textContent = state.agent_name ? `(${state.agent_name})` : "";
  els.suggestionWord.textContent = state.suggestion ? state.suggestion.toUpperCase() : "-----";
  els.suggestionCandidates.textContent = state.candidates !== undefined
    ? `Candidates: ${state.candidates}`
    : "";
}

function renderSolver(s) {
  const st = s.solver_status || "idle";
  els.solverPill.textContent = fmtStatus(st);
  els.solverPill.className = "pill " + st;
  els.solverStatusText.textContent = fmtStatus(st);
  els.solverTurnText.textContent = `${s.solver_turn || 0} / 6`;
  els.solverCandText.textContent = s.solver_candidates !== undefined ? s.solver_candidates : "--";

  const running = st === "running";
  setEnabled(els.solverStart, !running);
  setEnabled(els.solverStop, running);
  setEnabled(els.solverStep, running && st !== "solved" && st !== "failed");

  const log = els.solverLog;
  const lines = visibleLog(s).map((t) => {
    let cls = "";
    if (t.startsWith("Seeded")) cls = "seed";
    else if (t.startsWith("Solved")) cls = "ok";
    else if (t.startsWith("Failed") || t.startsWith("Error")) cls = "err";
    return `<div class="line ${cls}">${escapeHtml(t)}</div>`;
  }).join("");
  log.innerHTML = lines;
  log.scrollTop = log.scrollHeight;
}

// The agent is only used in assisted mode
function toggleAgentSelect() {
  setEnabled(els.agent, els.mode.value === "assisted");
}

// State fetching
async function fetchState() {
  if (!API) return;
  try {
    state = await API.get_state();
    render(state);
    if (state.solver_status !== "running") stopPolling();
  } catch (e) {
    console.error("fetch_state error", e);
  }
}

function startPolling() {
  stopPolling();
  pollTimer = setInterval(fetchState, 400);
}

function stopPolling() {
  if (pollTimer) {
    clearInterval(pollTimer);
    pollTimer = null;
  }
}

function render(state) {
  // While previewing a new length, show an empty board instead of the old game
  const view = replay.active
    ? solverView(state)
    : previewLength
    ? { ...state, length: previewLength, guesses: [], status: "idle", message: "Click New Game to start" }
    : state;
  renderBoard(view);
  renderKeyboard(view);
  renderTopStatus(view);
  renderGuessStatus(view);
  renderAssisted(view);
  renderSolver(state);
  if (replay.active) {
    els.topStatus.textContent = view.topText;
    els.candidatesInfo.textContent = view.candidatesText;
    playReplay();
  }
}

function changeLength() {
  const length = parseInt(els.length.value, 10);
  resetReplay(false);
  previewLength = length === (state.length || 5) ? null : length;
  els.guessInput.value = "";
  render(state);
}

// Actions
async function newGame() {
  const mode = els.mode.value;
  const agent = els.agent.value;
  const length = parseInt(els.length.value, 10) || 5;
  const secretSource = els.secretSource.value;
  const customSecret = els.customSecret.value;

  try {
    state = await API.new_game(mode, agent, length, secretSource, customSecret);
    previewLength = null;
    resetReplay(false);
    render(state);
    els.guessInput.value = "";
    els.guessInput.focus();
  } catch (e) {
    toast("Error: " + (e.message || e));
    console.error(e);
  }
}

async function submitGuess() {
  if (els.guessInput.disabled) return;
  const word = els.guessInput.value;
  try {
    state = await API.submit_guess(word);
    render(state);
    els.guessInput.value = "";
    if (state.status === "playing") {
      els.guessInput.focus();
    }
    if (state.status === "won" || state.status === "lost") {
      toast(state.message);
    }
  } catch (e) {
    toast("Error: " + (e.message || e));
  }
}

async function getSuggestion() {
  try {
    const res = await API.agent_suggest();
    state.suggestion = res.suggestion;
    state.candidates = res.candidates;
    render(state);
  } catch (e) {
    toast("Error getting suggestion: " + (e.message || e));
  }
}

function useSuggestion() {
  const w = els.suggestionWord.textContent.trim();
  if (w && w !== "-----") {
    els.guessInput.value = w.toLowerCase();
    els.guessInput.focus();
  }
}

async function solverStart() {
  const agent = els.solverAgent.value;
  const secretSource = els.solverSecretSource.value;
  const customSecret = els.solverCustomSecret.value;
  const length = parseInt(els.length.value, 10) || 5;
  const seed = els.seedFromCurrent.checked;
  const currentGameState = state && state.guesses ? state : {};

  try {
    stopPolling();
    resetReplay(false);
    const res = await API.solver_start(agent, secretSource, customSecret, length, seed, currentGameState);
    state = { ...state, ...res };
    previewLength = null;
    // Seeded guesses are already on the board, so only type the new ones
    resetReplay(true, (res.solver_log || []).filter((t) => t.startsWith("Seeded")).length);
    render(state);
    startPolling();
    toast("Autonomous solver started.");
  } catch (e) {
    toast("Solver error: " + (e.message || e));
    console.error(e);
  }
}

async function solverStop() {
  try {
    const res = await API.solver_stop();
    state = { ...state, ...res };
    render(state);
    stopPolling();
  } catch (e) {
    toast("Error: " + (e.message || e));
  }
}

async function solverStep() {
  try {
    const res = await API.solver_step();
    state = { ...state, ...res };
    render(state);
  } catch (e) {
    toast("Error: " + (e.message || e));
  }
}

function escapeHtml(t) {
  return String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function toggleCustomInputs() {
  const showMain = els.secretSource.value === "custom";
  els.customSecret.style.display = showMain ? "block" : "none";
  const showSolver = els.solverSecretSource.value === "custom";
  els.solverCustomSecret.style.display = showSolver ? "block" : "none";
}

// Keyboard interaction
function handleKeyCh(ch) {
  if (els.guessInput.disabled) return;
  const input = els.guessInput;
  const len = input.maxLength || 5;
  if (/^[a-z]$/i.test(ch)) {
    if (input.value.length < len) input.value += ch.toLowerCase();
  }
}

function handleKeyboardBtn(key) {
  if (key === "BACKSPACE") {
    els.guessInput.value = els.guessInput.value.slice(0, -1);
  } else if (key === "ENTER") {
    submitGuess();
  } else {
    handleKeyCh(key);
  }
  els.guessInput.focus();
}

// Init
function init() {
  LENGTHS.forEach((n) => {
    const o = document.createElement("option");
    o.value = n;
    o.textContent = n + "-letter";
    els.length.appendChild(o);
  });
  els.length.value = 5;

  buildBoard();
  buildKeyboard();
  toggleCustomInputs();
  toggleAgentSelect();

  els.mode.addEventListener("change", toggleAgentSelect);
  els.length.addEventListener("change", changeLength);
  els.newGame.addEventListener("click", newGame);
  els.secretSource.addEventListener("change", toggleCustomInputs);
  els.solverSecretSource.addEventListener("change", toggleCustomInputs);

  els.guessSubmit.addEventListener("click", submitGuess);
  els.guessInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      submitGuess();
    }
  });
  els.guessInput.addEventListener("focus", () => { guessInputFocused = true; });
  els.guessInput.addEventListener("blur", () => { guessInputFocused = false; });
  els.guessInput.addEventListener("input", (e) => {
    e.target.value = e.target.value.replace(/[^a-z]/gi, "").toLowerCase();
  });

  els.keyboard.addEventListener("click", (e) => {
    const btn = e.target.closest(".key");
    if (!btn) return;
    handleKeyboardBtn(btn.dataset.key);
  });

  els.useSuggestion.addEventListener("click", useSuggestion);
  els.solverStart.addEventListener("click", solverStart);
  els.solverStop.addEventListener("click", solverStop);
  els.solverStep.addEventListener("click", solverStep);

  fetchState().then(() => render(state));
}

init();
