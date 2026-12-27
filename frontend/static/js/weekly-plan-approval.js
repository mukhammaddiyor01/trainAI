"use strict";

const confirmation = document.getElementById("confirm-plan");
const approve = document.getElementById("approve-plan");
const message = document.getElementById("plan-message");
if (confirmation && approve && message) {
  let busy = false;
  confirmation.addEventListener("change", () => {
    approve.disabled = busy || !confirmation.checked;
  });
  approve.addEventListener("click", async () => {
    if (busy || !confirmation.checked) return;
    busy = true;
    approve.disabled = true;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    message.textContent = "Approving your weekly plan…";
    try {
      const id = encodeURIComponent(approve.dataset.proposalId);
      const response = await fetch(`/api/weekly-plans/proposals/${id}/approve`, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ confirm: true }),
        signal: controller.signal,
      });
      const data = await response.json();
      if (!response.ok) {
        message.textContent = response.status === 401
          ? "Your session expired. Sign in again."
          : response.status === 409
            ? "Your plan or inputs changed. Review a new proposal."
            : "Approval failed. Reload to check the current status.";
        return;
      }
      window.location.assign(`/weekly-plan/versions/${encodeURIComponent(data.version_id)}`);
    } catch (error) {
      message.textContent = "The request status is uncertain. Reload this page to check.";
    } finally {
      clearTimeout(timeout);
      busy = false;
      approve.disabled = !confirmation.checked;
    }
  });
}
