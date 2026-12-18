"use strict";
const mealForm = document.getElementById("meal-form");
if (mealForm) {
  const rows = document.getElementById("portions");
  const template = document.getElementById("portion-template");
  const message = document.getElementById("meal-message");
  const cancel = document.getElementById("cancel-edit");
  const fields = mealForm.querySelector("fieldset");
  const day = document.getElementById("meal-date");
  const clock = document.getElementById("meal-time");
  let editing = null;
  function addPortion(food = "", grams = "") {
    if (rows.children.length >= 50) return;
    const row = template.content.firstElementChild.cloneNode(true);
    row.querySelector(".food").value = food;
    row.querySelector(".grams").value = grams;
    row.querySelector(".remove-portion").addEventListener("click", () => {
      if (rows.children.length > 1) row.remove();
    });
    rows.append(row);
  }
  addPortion();
  document.getElementById("add-portion").addEventListener("click", () => addPortion());
  mealForm.addEventListener("input", () => { message.textContent = ""; });
  document.querySelectorAll(".edit-meal").forEach((button) => button.addEventListener("click", () => {
    const record = JSON.parse(button.dataset.record);
    editing = button.dataset.id;
    day.value = record.local_date;
    clock.value = record.local_time;
    rows.replaceChildren();
    record.portions.forEach((p) => addPortion(p.food_id, p.grams));
    cancel.hidden = false;
    message.textContent = "Editing the selected meal.";
    day.focus();
  }));
  cancel.addEventListener("click", () => {
    editing = null;
    cancel.hidden = true;
    mealForm.reset();
    rows.replaceChildren();
    addPortion();
    message.textContent = "Editing cancelled.";
  });
  mealForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (fields.disabled || !mealForm.reportValidity()) return;
    const portions = Array.from(rows.children, (row) => ({
      food_id: row.querySelector(".food").value, grams: Number(row.querySelector(".grams").value),
    }));
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    fields.disabled = true;
    message.textContent = "Saving meal…";
    try {
      const response = await fetch(mealForm.action + (editing ? "/" + editing : ""), {
        method: editing ? "PUT" : "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ local_date: day.value, local_time: clock.value, portions }), signal: controller.signal,
      });
      const result = await response.json();
      if (!response.ok) {
        message.textContent = response.status === 401 ? "Sign in again before saving."
          : (typeof result.detail === "string" ? result.detail : "Meal could not be saved.");
        return;
      }
      window.location.assign("/meal-log?saved=1");
    } catch (error) {
      message.textContent = error.name === "AbortError" ? "Request timed out. Try again." : "Could not reach TrainAI.";
    } finally {
      clearTimeout(timeout);
      fields.disabled = false;
    }
  });
}
