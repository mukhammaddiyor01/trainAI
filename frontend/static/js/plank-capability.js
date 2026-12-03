"use strict";

const plankForm = document.getElementById("plank-form");
if (plankForm) {
  const message = document.getElementById("plank-message");
  const fields = document.getElementById("plank-fields");
  const button = plankForm.querySelector('button[type="submit"]');
  plankForm.addEventListener("change", () => {
    const notice = document.getElementById("plank-saved-notice");
    if (notice) notice.hidden = true;
    message.textContent = "";
  });
  plankForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (button.disabled) return;
    const selected = plankForm.querySelector('input[name="answer"]:checked');
    if (!selected) {
      message.textContent = "Choose one answer before saving.";
      return;
    }
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    fields.disabled = true;
    button.disabled = true;
    plankForm.setAttribute("aria-busy", "true");
    message.textContent = "Saving your answer…";
    try {
      const response = await fetch(plankForm.action, {
        method: "PUT", credentials: "same-origin", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answer: selected.value }), signal: controller.signal,
      });
      const result = await response.json();
      if (!response.ok) {
        message.textContent = response.status === 401 ? "Your session expired. Sign in again before saving."
          : (typeof result.detail === "string" ? result.detail : "The answer could not be saved.");
        return;
      }
      window.location.assign("/plank-capability?saved=1");
    } catch (error) {
      message.textContent = error.name === "AbortError" ? "The request timed out. Reload to check whether your answer was saved."
        : "Could not reach TrainAI. Reload to check whether your answer was saved.";
    } finally {
      clearTimeout(timeout);
      fields.disabled = false;
      button.disabled = false;
      plankForm.removeAttribute("aria-busy");
    }
  });
}
