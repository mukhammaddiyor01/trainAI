"use strict";

const workoutForm = document.getElementById("workout-form");
if (workoutForm) {
  const dateInput = document.getElementById("local-date");
  const exerciseInput = document.getElementById("exercise-id");
  const setList = document.getElementById("set-list");
  const instruction = document.getElementById("set-instruction");
  const addButton = document.getElementById("add-set");
  const removeButton = document.getElementById("remove-set");
  const message = document.getElementById("workout-message");
  const fields = document.getElementById("workout-fields");
  const maxSets = 20;

  const mode = () => exerciseInput.selectedOptions[0]?.dataset.mode || "";
  const updateButtons = () => {
    const count = setList.children.length;
    addButton.disabled = !mode() || count >= maxSets || fields.disabled;
    removeButton.disabled = count <= 1 || fields.disabled;
  };
  const appendSet = (value = "") => {
    const currentMode = mode();
    if (!currentMode || setList.children.length >= maxSets) return;
    const index = setList.children.length + 1;
    const item = document.createElement("li");
    const label = document.createElement("label");
    const input = document.createElement("input");
    label.textContent = `Set ${index} ${currentMode === "hold" ? "hold (seconds)" : "repetitions"}`;
    input.type = "number";
    input.min = "1";
    input.max = currentMode === "hold" ? "600" : "100";
    input.step = "1";
    input.inputMode = "numeric";
    input.required = true;
    input.value = value;
    input.dataset.setValue = "true";
    label.append(input);
    item.append(label);
    setList.append(item);
    updateButtons();
  };

  exerciseInput.addEventListener("change", () => {
    setList.replaceChildren();
    message.textContent = "";
    if (mode() === "hold") instruction.textContent = "Enter the duration you reported for each completed hold, in seconds.";
    else if (mode()) instruction.textContent = "Enter the repetitions you reported for each completed set.";
    else instruction.textContent = "Choose an exercise to enter completed sets.";
    appendSet();
    updateButtons();
  });
  addButton.addEventListener("click", () => appendSet());
  removeButton.addEventListener("click", () => {
    if (setList.children.length > 1) setList.lastElementChild.remove();
    updateButtons();
  });
  workoutForm.addEventListener("input", () => { message.textContent = ""; });
  document.querySelectorAll(".edit-workout").forEach((button) => {
    button.addEventListener("click", () => {
      let record;
      try {
        record = JSON.parse(button.dataset.record);
      } catch {
        message.textContent = "This saved log could not be opened for editing.";
        return;
      }
      dateInput.value = record.local_date;
      exerciseInput.value = record.exercise_id;
      exerciseInput.dispatchEvent(new Event("change"));
      setList.replaceChildren();
      record.sets.forEach((entry) => appendSet(entry.repetitions ?? entry.hold_seconds));
      message.textContent = `Correcting ${record.exercise_id} on ${record.local_date}.`;
      setList.querySelector("input")?.focus();
    });
  });

  workoutForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!workoutForm.reportValidity() || fields.disabled) return;
    const currentMode = mode();
    const values = [...setList.querySelectorAll("[data-set-value]")].map((input) => Number(input.value));
    const maximum = currentMode === "hold" ? 600 : 100;
    if (!currentMode || values.length < 1 || values.length > maxSets ||
        values.some((value) => !Number.isInteger(value) || value < 1 || value > maximum)) {
      message.textContent = "Check the exercise and completed set values.";
      return;
    }
    const sets = values.map((value) => currentMode === "hold"
      ? { repetitions: null, hold_seconds: value }
      : { repetitions: value, hold_seconds: null });
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    fields.disabled = true;
    workoutForm.setAttribute("aria-busy", "true");
    message.textContent = "Saving workout log…";
    try {
      const response = await fetch(workoutForm.action, {
        method: "PUT", credentials: "same-origin", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ local_date: dateInput.value, exercise_id: exerciseInput.value, sets }),
        signal: controller.signal,
      });
      const result = await response.json();
      if (!response.ok) {
        message.textContent = response.status === 401 ? "Your session expired. Sign in again before saving."
          : (typeof result.detail === "string" ? result.detail : "The workout log could not be saved.");
        return;
      }
      window.location.assign("/workout-log?saved=1");
    } catch (error) {
      message.textContent = error.name === "AbortError" ? "The request timed out. Try again."
        : "Could not reach TrainAI. Check the connection and try again.";
    } finally {
      clearTimeout(timeout);
      fields.disabled = false;
      workoutForm.removeAttribute("aria-busy");
      updateButtons();
    }
  });
}
