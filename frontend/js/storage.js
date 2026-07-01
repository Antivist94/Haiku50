"use strict";

const STORAGE = (() => {
  const KEY = "haiku_history";
  const MAX = 100;

  function load() {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) return JSON.parse(raw);
    } catch (_) {}
    return [];
  }

  function save(entry) {
    try {
      const history = [entry, ...load()].slice(0, MAX);
      localStorage.setItem(KEY, JSON.stringify(history));
      return history;
    } catch (_) {
      return [];
    }
  }

  return { load, save };
})();
