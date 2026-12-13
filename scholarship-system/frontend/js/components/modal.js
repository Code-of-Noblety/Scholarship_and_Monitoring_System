// The pop-up window used for every form in the app.

import { navigate, refresh } from "../core/events.js";
import { onAction } from "../core/actions.js";
import { ApiError } from "../api/client.js";
import { $ } from "../utils/dom.js";
import { notify } from "./toast.js";

/** Throw this-style error from onSubmit to show a message inside the modal. */
export const fail = message => {
    throw new ApiError(message);
};

/**
 * openModal({ title, body, submit, onSubmit })
 *
 * onSubmit(formData, form) runs the API calls. If it throws, the message is
 * shown in the modal and nothing closes. If it returns, the modal closes,
 * the toast shows result.message, and the page refreshes (or moves to
 * result.goTo).
 */
export function openModal({ title, body, submit = "Save", onSubmit }) {
    $("modalTitle").textContent = title;
    $("modalBody").innerHTML = body;
    $("modalError").textContent = "";
    $("modalSubmit").textContent = submit;
    $("modal").classList.remove("hidden");

    const form = $("modalForm");

    form.onsubmit = async event => {
        event.preventDefault();
        $("modalError").textContent = "";
        $("modalSubmit").disabled = true;            // stop double clicks

        try {
            const result = (await onSubmit(new FormData(form), form)) || {};
            closeModal();
            notify(result.message || "Changes saved.");
            result.goTo ? navigate(result.goTo) : refresh();
        } catch (error) {
            if (!(error instanceof ApiError)) throw error;
            $("modalError").textContent = error.message;
            $("modalError").scrollIntoView({ block: "nearest" });
        } finally {
            $("modalSubmit").disabled = false;
        }
    };
}

export function closeModal() {
    $("modal").classList.add("hidden");
}

onAction("modal:close", closeModal);

document.addEventListener("keydown", event => {
    if (event.key === "Escape") closeModal();
});

$("modal").addEventListener("mousedown", event => {
    if (event.target === $("modal")) closeModal();
});
