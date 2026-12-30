"use strict";

const form = document.getElementById("weekly-draft-form");
if (form) {
  const result = document.getElementById("draft-result");
  const message = document.getElementById("draft-message");
  const revisionForm = document.getElementById("revision-form");
  const saveProposal = document.getElementById("save-draft-proposal");
  const proposalMessage = document.getElementById("proposal-message");
  let reviewedDraft = null;
  let saving = false;
  const field = (node, name) => node.querySelector(`[data-field="${name}"]`);
  const add = (parent, template) => {
    const fragment = document.getElementById(`${template}-template`).content.cloneNode(true);
    const node = fragment.firstElementChild;
    parent.append(fragment);
    return node;
  };
  const addMeal = (day) => {
    const meal = add(day.querySelector(".meal-list"), "meal");
    add(meal.querySelector(".portion-list"), "portion");
  };
  const invalidate = () => {
    result.hidden = true;
    reviewedDraft = null;
    saveProposal.disabled = true;
    proposalMessage.textContent = "";
    message.textContent = "";
  };
  const updateMode = (select) => {
    const entry = select.closest("fieldset");
    const isStatic = select.selectedOptions[0]?.dataset.static === "true";
    const reps = field(entry, "repetitions");
    const hold = field(entry, "hold");
    reps.disabled = isStatic;
    reps.required = !isStatic;
    hold.disabled = !isStatic;
    hold.required = isStatic;
  };
  form.querySelectorAll(".draft-day").forEach(addMeal);
  const loadActive = document.getElementById("load-active-plan");
  loadActive.addEventListener("click", async () => {
    if (form.dataset.busy === "true") return;
    form.dataset.busy = "true";
    form.inert = true;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    const get = (path) => fetch(path, { credentials: "same-origin", signal: controller.signal });
    message.textContent = "Loading your active plan…";
    try {
      const response = await get("/api/weekly-plans/versions/active");
      if (response.status === 404) {
        message.textContent = "There is no active plan to load.";
        return;
      }
      if (!response.ok) throw new Error("Active plan unavailable");
      const version = await response.json();
      const days = await Promise.all(Array.from({ length: 7 }, async (_, index) => {
        const dayResponse = await get(`/api/weekly-plans/versions/${encodeURIComponent(version.version_id)}/days/${index + 1}`);
        if (!dayResponse.ok) throw new Error("Plan day unavailable");
        return (await dayResponse.json()).day;
      }));
      const sections = Array.from(form.querySelectorAll(".draft-day"));
      days.forEach((day, index) => {
        const section = sections[index];
        const exercises = section.querySelector(".exercise-list");
        const meals = section.querySelector(".meal-list");
        exercises.replaceChildren();
        meals.replaceChildren();
        day.exercises.forEach((exercise) => {
          const entry = add(exercises, "exercise");
          field(entry, "exercise").value = exercise.exercise_id;
          updateMode(field(entry, "exercise"));
          field(entry, "sets").value = exercise.sets;
          field(entry, "repetitions").value = exercise.repetitions ?? "";
          field(entry, "hold").value = exercise.hold_seconds ?? "";
          field(entry, "rest").value = exercise.rest_seconds;
        });
        day.meals.forEach((meal) => {
          const entry = add(meals, "meal");
          field(entry, "time").value = meal.local_time;
          meal.portions.forEach((portion) => {
            const row = add(entry.querySelector(".portion-list"), "portion");
            field(row, "food").value = portion.food_id;
            field(row, "grams").value = portion.grams;
          });
        });
      });
      invalidate();
      message.textContent = `Version ${version.version} loaded for editing.`;
    } catch (error) {
      message.textContent = "The active plan could not be loaded. Try again.";
    } finally {
      clearTimeout(timeout);
      form.inert = false;
      form.dataset.busy = "false";
    }
  });
  form.addEventListener("click", (event) => {
    const button = event.target.closest("[data-action]");
    if (!button) return;
    const day = button.closest(".draft-day");
    if (!day) return;
    const action = button.dataset.action;
    if (action === "add-exercise") {
      const list = day.querySelector(".exercise-list");
      if (list.children.length < 20) add(list, "exercise");
    }
    if (action === "add-meal" && day.querySelector(".meal-list").children.length < 8) addMeal(day);
    if (action === "add-portion") {
      const list = button.closest("fieldset").querySelector(".portion-list");
      if (list.children.length < 50) add(list, "portion");
    }
    if (action === "remove") button.closest("fieldset").remove();
    invalidate();
  });
  form.addEventListener("change", (event) => {
    if (event.target.matches('[data-field="exercise"]')) updateMode(event.target);
    invalidate();
  });
  form.addEventListener("input", invalidate);
  form.addEventListener("invalid", (event) => {
    const day = event.target.closest("details");
    if (day) day.open = true;
  }, true);
  const collect = () => Array.from(form.querySelectorAll(".draft-day"), (day) => ({
    weekday: Number(day.dataset.weekday),
    exercises: Array.from(day.querySelectorAll(".exercise-list > fieldset"), (entry) => {
      const isStatic = field(entry, "exercise").selectedOptions[0]?.dataset.static === "true";
      return {
        exercise_id: field(entry, "exercise").value,
        sets: Number(field(entry, "sets").value),
        repetitions: isStatic ? null : Number(field(entry, "repetitions").value),
        hold_seconds: isStatic ? Number(field(entry, "hold").value) : null,
        rest_seconds: Number(field(entry, "rest").value),
        recovery: "non_consecutive_days",
      };
    }),
    meals: Array.from(day.querySelectorAll(".meal-list > fieldset"), (meal) => ({
      local_time: field(meal, "time").value,
      portions: Array.from(meal.querySelectorAll(".portion-list > fieldset"), (portion) => ({
        food_id: field(portion, "food").value,
        grams: Number(field(portion, "grams").value),
      })),
    })),
  }));
  revisionForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!reviewedDraft?.ready || saving) return;
    const draft = reviewedDraft;
    const inputs = Array.from(document.querySelectorAll("#draft-reasons input"));
    const reasons = draft.keys.map((key, index) => ({ ...key, explanation: inputs[index].value.trim() }));
    if (reasons.some((reason) => !reason.explanation)) {
      proposalMessage.textContent = "Enter an explanation for every change.";
      return;
    }
    saving = true;
    form.inert = true;
    revisionForm.inert = true;
    saveProposal.disabled = true;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    proposalMessage.textContent = "Saving the pending proposal…";
    try {
      const response = await fetch("/api/weekly-plans/proposals", {
        method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ days: draft.days, reasons, expected_base_version_id: draft.baseVersionId }),
        signal: controller.signal,
      });
      if (!response.ok) {
        proposalMessage.textContent = response.status === 409
          ? "The active plan or review inputs changed. Review the draft again."
          : response.status === 401 ? "Your session expired. Sign in again."
            : "The proposal could not be saved. Review the draft again.";
        reviewedDraft = null;
        return;
      }
      const proposal = await response.json();
      window.location.assign(`/weekly-plan/proposals/${encodeURIComponent(proposal.proposal_id)}`);
    } catch (error) {
      reviewedDraft = null;
      proposalMessage.textContent = "The save status is uncertain. Check weekly plans before retrying.";
    } finally {
      clearTimeout(timeout);
      form.inert = false;
      revisionForm.inert = false;
      saving = false;
      saveProposal.disabled = !reviewedDraft?.ready;
    }
  });
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (form.dataset.busy === "true") return;
    const days = collect();
    const button = form.querySelector('button[type="submit"]');
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    form.dataset.busy = "true";
    // Prevent edits while the result is being calculated.
    form.inert = true;
    button.disabled = true;
    result.hidden = true;
    message.textContent = "Reviewing the draft…";
    try {
      const response = await fetch("/api/weekly-plans/draft-review", {
        method: "POST", credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ days }), signal: controller.signal,
      });
      const data = await response.json();
      if (!response.ok) {
        message.textContent = response.status === 401 ? "Your session expired. Sign in again."
          : response.status === 409 ? "Complete your saved plan inputs first."
          : "Check the schedule, catalog selections and meal times.";
        return;
      }
      document.getElementById("draft-status").textContent = data.ready_for_proposal
        ? "The draft passed this review. No plan was saved."
        : "The draft has unresolved review issues. No plan was saved.";
      const issues = document.getElementById("draft-issues");
      issues.replaceChildren();
      data.issues.forEach((issue) => {
        const item = document.createElement("li");
        item.textContent = `${issue.code.replaceAll("_", " ")} · ${issue.count}`;
        issues.append(item);
      });
      const energy = document.getElementById("draft-energy");
      energy.replaceChildren();
      const weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
      data.energy.forEach((day) => {
        const item = document.createElement("li");
        const planned = day.planned_kcal === null ? "unknown" : `${Math.round(day.planned_kcal)} kcal`;
        const delta = day.difference_kcal === null ? "unknown" : `${Math.round(day.difference_kcal)} kcal`;
        item.textContent = `${weekdays[day.weekday - 1]} · planned ${planned} · difference ${delta}`;
        energy.append(item);
      });
      const weekly = data.weekly_energy;
      const weeklyText = document.getElementById("draft-weekly-energy");
      weeklyText.textContent = weekly.known_days < 7
        ? `Energy is known for ${weekly.known_days} of 7 days. Weekly differences are unknown.`
        : `Planned ${Math.round(weekly.planned_kcal)} kcal · target ${Math.round(weekly.target_kcal)} kcal · net difference ${Math.round(weekly.difference_kcal)} kcal · mean absolute daily difference ${Math.round(weekly.mean_absolute_daily_difference_kcal)} kcal.`;
      const macros = document.getElementById("draft-macros");
      macros.replaceChildren();
      const names = { protein_g: "Protein", fat_g: "Fat", carbohydrate_g: "Carbohydrate" };
      data.macronutrients.forEach((macro) => {
        const item = document.createElement("li");
        const total = macro.weekly_grams === null ? "weekly total unknown" : `${macro.weekly_grams.toFixed(1)} g`;
        item.textContent = `${names[macro.nutrient]} · ${total} · ${macro.known_days}/7 days known`;
        macros.append(item);
      });
      const shopping = document.getElementById("draft-shopping");
      shopping.replaceChildren();
      const foodOptions = document.getElementById("portion-template").content
        .querySelector('[data-field="food"]').options;
      const foodNames = new Map(Array.from(foodOptions, (option) => [option.value, option.textContent.trim()]));
      data.shopping_items.forEach((food) => {
        const item = document.createElement("li");
        item.textContent = `${foodNames.get(food.food_id) || food.food_id} · ${food.preparation_state} · ${food.grams.toLocaleString("en-US", { maximumFractionDigits: 2 })} g`;
        shopping.append(item);
      });
      const revisionStatus = document.getElementById("draft-revision-status");
      revisionStatus.textContent = !data.base_version_id
        ? "There is no active plan to compare."
        : data.required_reasons.length === 0
          ? "The draft matches the active plan."
          : "These changes require an explanation when submitting a revision.";
      const reasons = document.getElementById("draft-reasons");
      reasons.replaceChildren();
      const detailKey = (key) => JSON.stringify([key.weekday, key.kind, key.item_id]);
      const details = new Map(data.change_details.map((detail) => [detailKey(detail), detail]));
      if (data.details_truncated) {
        revisionStatus.textContent += " Detailed summaries are shown for the first 50 changes.";
      }
      data.required_reasons.forEach((reason) => {
        const item = document.createElement("li");
        const label = document.createElement("label");
        const subject = reason.item_id || "exercise order";
        label.textContent = `${weekdays[reason.weekday - 1]} · ${reason.kind.replaceAll("_", " ")} · ${subject}`;
        const input = document.createElement("input");
        input.type = "text";
        input.required = true;
        input.maxLength = 240;
        const detail = details.get(detailKey(reason));
        if (detail) {
          const summary = document.createElement("p");
          summary.textContent = `${detail.change_type}: ${detail.before ?? "None"} → ${detail.after ?? "None"}`;
          item.append(summary);
        }
        label.append(input);
        item.append(label);
        reasons.append(item);
      });
      reviewedDraft = { days, baseVersionId: data.base_version_id, keys: data.required_reasons,
        ready: data.ready_for_proposal };
      saveProposal.disabled = !reviewedDraft.ready ||
        (reviewedDraft.baseVersionId !== null && reviewedDraft.keys.length === 0);
      proposalMessage.textContent = reviewedDraft.ready ? "" : "Resolve the review issues before saving.";
      const timing = document.getElementById("draft-timing");
      timing.replaceChildren();
      data.session_timing.forEach((day) => {
        const item = document.createElement("li");
        const status = {
          exceeds: "Known time exceeds capacity",
          no_time_for_repetitions: "No time remains for repetitions",
          unresolved: "Repetition time is unknown",
          known_work_fits: "Known work fits; transitions are unmeasured",
        }[day.capacity_status];
        item.textContent = `${weekdays[day.weekday - 1]} · ${day.known_seconds}s known of ${day.available_seconds}s · ${status}`;
        timing.append(item);
      });
      result.hidden = false;
      message.textContent = "Review complete.";
    } catch (error) {
      message.textContent = "The review could not be completed. Try again.";
    } finally {
      clearTimeout(timeout);
      form.inert = false;
      button.disabled = false;
      form.dataset.busy = "false";
    }
  });
}
