"use strict";

class ApiError extends Error {
  constructor(code, detail, status) {
    super(detail);
    this.code = code;
    this.status = status;
  }
}

const API = (() => {
  async function generateHaiku(keywords, language, sharpness) {
    let response;
    try {
      response = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ keywords, language, sharpness }),
      });
    } catch (_) {
      throw new ApiError(
        "network_error",
        "Сервер временно недоступен. Проверьте подключение к интернету",
        0,
      );
    }

    if (!response.ok) {
      let detail = "Что-то пошло не так. Попробуйте ещё раз";
      let code = "unknown";
      try {
        const body = await response.json();
        if (body.detail) detail = body.detail;
        if (body.code) code = body.code;
      } catch (_) {}
      throw new ApiError(code, detail, response.status);
    }

    const data = await response.json();
    return data;
  }

  return { generateHaiku };
})();
