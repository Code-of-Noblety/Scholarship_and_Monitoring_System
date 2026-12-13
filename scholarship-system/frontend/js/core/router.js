// Shows the right page for the clicked menu item.

import { MENUS } from "../config.js";
import { onAction } from "./actions.js";
import { state, isAdmin } from "./state.js";
import { PAGES } from "../pages/index.js";
import { esc, $ } from "../utils/dom.js";
import { ApiError } from "../api/client.js";

let latestRequest = 0;

const currentMenu = () => MENUS[isAdmin() ? "Administrator" : "Applicant"];

export function renderNavigation() {
    $("navigation").innerHTML = currentMenu().map(([page, icon, label]) => `
        <button class="nav-btn ${page === state.page ? "active" : ""}"
            ${page === state.page ? 'aria-current="page"' : ""}
            data-action="nav:go" data-page="${page}">
            <span>${icon}</span> ${esc(label)}
        </button>
    `).join("");
}

export async function showPage(page) {
    const menuItem = currentMenu().find(item => item[0] === page);
    if (!state.user || !menuItem) return;

    const switching = page !== state.page;
    state.page = page;

    try { sessionStorage.setItem("scholarPage", page); } catch { /* private mode */ }

    $("pageTitle").textContent = menuItem[2];
    $("sidebar").classList.remove("open");
    renderNavigation();

    if (switching) $("content").innerHTML = '<p class="empty">Loading…</p>';

    // If the user clicks again before this page loads, the newest click wins.
    const request = ++latestRequest;

    try {
        const html = await PAGES[page]();
        if (request === latestRequest) $("content").innerHTML = html;
    } catch (error) {
        if (request !== latestRequest) return;
        const message = error instanceof ApiError ? error.message : "This page could not be loaded.";
        if (!(error instanceof ApiError)) console.error(error);

        $("content").innerHTML = `
            <div class="panel">
                <h3>Something went wrong</h3>
                <p class="fit bad">${esc(message)}</p>
                <button class="action-btn" data-action="nav:go" data-page="${page}">Try again</button>
            </div>`;
    }
}

onAction("nav:go", button => showPage(button.dataset.page));
onAction("layout:toggle-sidebar", () => $("sidebar").classList.toggle("open"));

document.addEventListener("app:navigate", event => showPage(event.detail));
document.addEventListener("app:refresh", () => showPage(state.page));
