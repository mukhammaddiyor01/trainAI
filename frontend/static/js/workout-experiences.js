"use strict";

const form = document.getElementById("experience-form");
if (form) {
  const fields = form.querySelector("fieldset");
  const message = document.getElementById("experience-message");
  const { local_date: date, difficulty, fatigue } = form.elements;
  form.addEventListener("input", () => { message.textContent = ""; });
  document.querySelectorAll(".edit-experience").forEach((button) => {
    button.addEventListener("click", () => {
      date.value = button.dataset.date;
      difficulty.value = button.dataset.difficulty;
      fatigue.value = button.dataset.fatigue;
      message.textContent = "Editing the report for " + date.value + ".";
      difficulty.focus();
    });
  });
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (fields.disabled || !form.reportValidity()) return;
    if (!difficulty.value && !fatigue.value) {
      message.textContent = "Choose at least one answer.";
      return;
    }
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    fields.disabled = true;
    form.setAttribute("aria-busy", "true");
    message.textContent = "Saving report…";
    try {
      const response = await fetch(form.action, {
        method: "PUT", credentials: "same-origin", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ local_date: date.value, difficulty: difficulty.value || null, fatigue: fatigue.value || null }),
        signal: controller.signal,
      });
      const result = await response.json();
      if (!response.ok) {
        message.textContent = response.status === 401 ? "Sign in again before saving."
          : (typeof result.detail === "string" ? result.detail : "The report could not be saved.");
        return;
      }
      window.location.assign("/workout-experiences?saved=1");
    } catch (error) {
      message.textContent = error.name === "AbortError" ? "The request timed out. Try again."
        : "Could not reach TrainAI. Try again.";
    } finally {
      clearTimeout(timeout);
      fields.disabled = false;
      form.removeAttribute("aria-busy");
    }
  });
}
