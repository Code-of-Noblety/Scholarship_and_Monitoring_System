// Switching between the sign-in screens and the portal.

import { state, isAdmin, myStudent } from "./state.js";
import { renderNavigation, showPage } from "./router.js";
import { $ } from "../utils/dom.js";

export function showName() {
    const user = state.user;
    $("displayName").textContent = isAdmin() ? user.username : myStudent()?.full_name || user.username;
}
export function showPortal(user) {
    state.user = user;

    $("loginPage").classList.add("hidden");
    $("registerPage").classList.add("hidden");
    $("portalPage").classList.remove("hidden");

    $("portalRole").textContent = user.role + " Portal";
    $("displayName").textContent = isAdmin() ? user.username : myStudent()?.full_name || user.username;
    $("displayRole").textContent = user.role;
    $("avatar").textContent = isAdmin() ? "AD" : "ST";

    let page = "dashboard";
    try { page = sessionStorage.getItem("scholarPage") || page; } catch { /* private mode */ }

    state.page = null;                // force the loading state on first show
    renderNavigation();
    showPage(page);
}

export function showSignedOut() {
    state.user = null;
    state.page = null;

    try { sessionStorage.removeItem("scholarPage"); } catch { /* private mode */ }

    $("portalPage").classList.add("hidden");
    $("registerPage").classList.add("hidden");
    $("loginPage").classList.remove("hidden");
    $("content").innerHTML = "";
}
