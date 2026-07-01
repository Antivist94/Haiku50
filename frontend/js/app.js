"use strict";

const LANGS = [
  { code: "ru", label: "Русский" },
  { code: "en", label: "English" },
  { code: "zh", label: "中文" },
  { code: "ja", label: "日本語" },
  { code: "tr", label: "Türkçe" },
];

const SHARPNESS_LABELS = ["Classic", "Modern", "Ironic", "Absurd", "Chaos"];

const state = {
  keywords: "",
  lang: "",
  sharpness: 0,
  langOpen: false,
  resultState: "empty",
  errorMsg: "",
  lines: [],
  history: [],
};

const els = {};

function labelOf(code) {
  const lang = LANGS.find((item) => item.code === code);
  return lang ? lang.label : "";
}

function countSignificantWords(text) {
  const words = text.replace(/\n/g, " ").split(" ");
  return words.filter((w) => w.length >= 2).length;
}

function renderEmpty() {
  els.resultStage.innerHTML = `
    <div class="empty-state">
      <div class="empty-ring"></div>
      <div class="empty-title">No haiku yet</div>
      <div class="empty-copy">Enter your words and press "Generate"</div>
    </div>
  `;
  els.doneMeta.classList.add("is-hidden");
}

function renderLoading() {
  els.resultStage.innerHTML = `
    <div class="loader">
      <div class="loader-ring"></div>
      <div class="loader-text">Composing the lines…</div>
    </div>
  `;
  els.doneMeta.classList.add("is-hidden");
}

function renderError() {
  els.resultStage.innerHTML = `
    <div class="error-state">
      <div class="error-icon">!</div>
      <div class="error-text"></div>
    </div>
  `;
  els.resultStage.querySelector(".error-text").textContent = state.errorMsg;
  els.doneMeta.classList.add("is-hidden");
}

function renderDone() {
  els.resultStage.innerHTML = '<div class="done-state"></div>';
  const wrap = els.resultStage.querySelector(".done-state");

  state.lines.forEach((line) => {
    const item = document.createElement("div");
    item.className = "haiku-line";
    item.textContent = line;
    wrap.append(item);
  });

  els.doneMeta.innerHTML = "";
  const lang = document.createElement("span");
  lang.textContent = labelOf(state.lang) || state.lang;
  const sharp = document.createElement("span");
  sharp.textContent = SHARPNESS_LABELS[state.sharpness] || "Classic";
  els.doneMeta.append(lang, sharp);
  els.doneMeta.classList.remove("is-hidden");
}

function renderResult() {
  if (state.resultState === "loading") renderLoading();
  else if (state.resultState === "error") renderError();
  else if (state.resultState === "done") renderDone();
  else renderEmpty();
}

function renderKeywords() {
  if (els.keywords.value !== state.keywords) {
    els.keywords.value = state.keywords;
  }

  const count = countSignificantWords(state.keywords);
  els.countLabel.textContent = count === 0
    ? "3–7 needed"
    : count + (count >= 3 && count <= 7 ? " of 3–7" : " of 3–7");

  const hasText = state.keywords.trim().length > 0;
  els.clearKeywords.disabled = !hasText;
  els.clearKeywords.setAttribute("aria-disabled", String(!hasText));
}

function renderLanguage() {
  els.languageLabel.textContent = state.lang ? labelOf(state.lang) : "Choose language";
  els.languageButton.classList.toggle("has-value", Boolean(state.lang));
  els.languageButton.setAttribute("aria-expanded", String(state.langOpen));
  els.languageMenu.classList.toggle("is-hidden", !state.langOpen);
  els.languageMenu.innerHTML = "";

  LANGS.forEach((lang) => {
    const option = document.createElement("button");
    option.type = "button";
    option.className = "language-option";
    option.setAttribute("role", "option");
    option.setAttribute("aria-selected", String(state.lang === lang.code));
    option.classList.toggle("is-selected", state.lang === lang.code);
    option.textContent = lang.label;
    option.addEventListener("click", () => {
      state.lang = lang.code;
      state.langOpen = false;
      render();
    });
    els.languageMenu.append(option);
  });
}

function renderSharpness() {
  if (String(els.sharpnessSlider.value) !== String(state.sharpness)) {
    els.sharpnessSlider.value = state.sharpness;
  }
  const label = SHARPNESS_LABELS[state.sharpness] || "Classic";
  els.spiceLabel.textContent = "Sharpness: " + state.sharpness + " — " + label;
  els.spiceLabel.classList.toggle("is-active", state.sharpness > 0);
}

function renderHistory() {
  els.historyCount.textContent = state.history.length > 0 ? state.history.length + " saved" : "";
  els.historyEmpty.classList.toggle("is-hidden", state.history.length > 0);
  els.historyList.classList.toggle("is-hidden", state.history.length === 0);
  els.historyList.innerHTML = "";

  state.history.forEach((item) => {
    const card = document.createElement("div");
    card.className = "history-item";

    const lines = document.createElement("div");
    lines.className = "history-lines";
    (item.haiku || "").split("\n").forEach((line) => {
      const row = document.createElement("div");
      row.textContent = line;
      lines.append(row);
    });

    const tags = document.createElement("div");
    tags.className = "history-tags";
    const lang = document.createElement("span");
    const langObj = LANGS.find((l) => l.code === item.language);
    lang.textContent = langObj ? langObj.label : item.language;
    const sharp = document.createElement("span");
    sharp.textContent = SHARPNESS_LABELS[item.sharpness] || "Classic";
    const time = document.createElement("span");
    const d = new Date(item.timestamp);
    time.textContent = String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
    tags.append(lang, sharp, time);

    card.append(lines, tags);
    els.historyList.append(card);
  });
}

function renderGenerateButton() {
  const loading = state.resultState === "loading";
  els.generateButton.textContent = loading ? "Generating…" : "Generate haiku";
  els.generateButton.disabled = loading;
}

function render() {
  renderResult();
  renderKeywords();
  renderLanguage();
  renderSharpness();
  renderHistory();
  renderGenerateButton();
}

async function generate() {
  if (state.resultState === "loading") return;

  const count = countSignificantWords(state.keywords);
  if (count < 3) {
    state.resultState = "error";
    state.errorMsg = "Введите минимум 3 слова";
    render();
    return;
  }
  if (count > 7) {
    state.resultState = "error";
    state.errorMsg = "Максимум 7 слов";
    render();
    return;
  }
  if (!state.lang) {
    state.resultState = "error";
    state.errorMsg = "Выберите язык генерации";
    render();
    return;
  }

  state.resultState = "loading";
  state.errorMsg = "";
  render();

  try {
    const data = await API.generateHaiku(state.keywords.trim(), state.lang, state.sharpness);

    const lines = (data.haiku || "")
      .trim()
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean);

    if (lines.length === 0) {
      throw new Error("empty response");
    }

    const entry = {
      haiku: data.haiku,
      keywords: state.keywords.trim(),
      language: state.lang,
      sharpness: state.sharpness,
      timestamp: Date.now(),
    };

    state.history = STORAGE.save(entry);
    state.resultState = "done";
    state.lines = lines;
    render();
  } catch (err) {
    if (err instanceof ApiError) {
      state.errorMsg = err.message;
    } else {
      state.errorMsg = "Что-то пошло не так. Попробуйте ещё раз";
    }
    state.resultState = "error";
    render();
  }
}

function bindElements() {
  els.resultStage = document.getElementById("result-stage");
  els.doneMeta = document.getElementById("done-meta");
  els.keywords = document.getElementById("keywords");
  els.countLabel = document.getElementById("count-label");
  els.clearKeywords = document.getElementById("clear-keywords");
  els.languageButton = document.getElementById("language-button");
  els.languageLabel = document.getElementById("language-label");
  els.languageMenu = document.getElementById("language-menu");
  els.languageCard = document.getElementById("language-card");
  els.sharpnessSlider = document.getElementById("sharpness-slider");
  els.spiceLabel = document.getElementById("spice-label");
  els.historyCount = document.getElementById("history-count");
  els.historyEmpty = document.getElementById("history-empty");
  els.historyList = document.getElementById("history-list");
  els.generateButton = document.getElementById("generate-button");
}

function bindEvents() {
  els.keywords.addEventListener("input", (event) => {
    state.keywords = event.target.value;
    renderKeywords();
  });

  els.clearKeywords.addEventListener("click", () => {
    state.keywords = "";
    renderKeywords();
  });

  els.languageButton.addEventListener("click", () => {
    state.langOpen = !state.langOpen;
    renderLanguage();
  });

  document.addEventListener("click", (event) => {
    if (!els.languageCard.contains(event.target) && state.langOpen) {
      state.langOpen = false;
      renderLanguage();
    }
  });

  els.sharpnessSlider.addEventListener("input", (event) => {
    state.sharpness = Number(event.target.value);
    renderSharpness();
  });

  els.generateButton.addEventListener("click", generate);
}

document.addEventListener("DOMContentLoaded", () => {
  bindElements();
  state.history = STORAGE.load();
  bindEvents();
  render();
});
