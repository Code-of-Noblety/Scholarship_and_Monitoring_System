// Tiny event helpers so pages can ask the router to move or refresh
// without importing it (keeps files independent of each other).

export const navigate = page =>
    document.dispatchEvent(new CustomEvent("app:navigate", { detail: page }));

export const refresh = () =>
    document.dispatchEvent(new CustomEvent("app:refresh"));
