"use strict";

const capabilityForm = document.getElementById("capability-form");
if (capabilityForm) {
  const message = document.getElementById("capability-message");
  const fields = document.getElementById("capability-fields");
  const button = capabilityForm.querySelector('button[type="submit"]');
  capabilityForm.addEventListener("change", () => {
    const notice = document.getElementById("capability-saved-notice");
    if (notice) notice.hidden = true;
    message.textContent = "";
  });
  capabilityForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (button.disabled) return;
    const selected = capabilityForm.querySelector('input[name="answer"]:checked');
    if (!selected) {
      message.textContent = "Choose one answer before saving.";
      return;
    }
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    fields.disabled = true;
    button.disabled = true;
    capabilityForm.setAttribute("aria-busy", "true");
    message.textContent = "Saving your answer…";
    try {
      const response = await fetch(capabilityForm.action, {
        method: "PUT", credentials: "same-origin", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answer: selected.value }), signal: controller.signal,
      });
      const result = await response.json();
      if (!response.ok) {
        message.textContent = response.status === 401 ? "Your session expired. Sign in again before saving."
          : (typeof result.detail === "string" ? result.detail : "The answer could not be saved.");
        return;
      }
      window.location.assign("/assisted-pullup-capability?saved=1");
    } catch (error) {
      message.textContent = error.name === "AbortError" ? "The request timed out. Reload to check whether your answer was saved."
        : "Could not reach TrainAI. Reload to check whether your answer was saved.";
    } finally {
      clearTimeout(timeout);
      fields.disabled = false;
      button.disabled = false;
      capabilityForm.removeAttribute("aria-busy");
    }
  });
}
