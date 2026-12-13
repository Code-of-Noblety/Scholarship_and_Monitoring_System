// One place that listens for clicks, typing, dropdown changes and form submits.
// HTML says what it wants with attributes, JS registers who answers:
//
//     <button data-action="program:apply" data-id="3">Apply</button>
//     onAction("program:apply", button => apply(button.dataset.id));
//
// If a handler throws an ApiError, the message is shown as a toast.

import { ApiError } from "../api/client.js";
import { notify } from "../components/toast.js";

const handlers = { click: new Map(), input: new Map(), change: new Map(), submit: new Map() };

export const onAction = (name, fn) => handlers.click.set(name, fn);
export const onInput = (name, fn) => handlers.input.set(name, fn);
export const onChange = (name, fn) => handlers.change.set(name, fn);
export const onSubmit = (name, fn) => handlers.submit.set(name, fn);

const ATTRIBUTE = { click: "action", input: "input", change: "change", submit: "submit" };

async function run(handler, element, event) {
    try {
        await handler(element, event);
    } catch (error) {
        if (error instanceof ApiError) return notify(error.message);
        console.error(error);
        notify("Something went wrong. Please try again.");
    }
}

export function startActions() {
    for (const type of Object.keys(handlers)) {
        document.addEventListener(type, event => {
            const element = event.target.closest?.(`[data-${ATTRIBUTE[type]}]`);
            if (!element) return;

            const handler = handlers[type].get(element.dataset[ATTRIBUTE[type]]);
            if (!handler) return;

            if (type === "submit") event.preventDefault();
            run(handler, element, event);
        });
    }
}
