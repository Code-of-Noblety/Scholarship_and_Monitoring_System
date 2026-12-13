// Entry point: loads every page (so they register their actions), then starts.

import "./pages/index.js";
import "./components/table.js";
import "./components/modal.js";

import { me } from "./api/auth.js";
import { getLookups } from "./api/lookups.js";
import { startActions } from "./core/actions.js";
import { showPortal, showSignedOut } from "./core/session.js";
import { state } from "./core/state.js";
import { initAuthPages } from "./pages/login.js";
import { notify } from "./components/toast.js";

async function start() {
    startActions();
    initAuthPages();

    document.addEventListener("app:unauthorized", () => {
        if (!state.user) return;
        showSignedOut();
        notify("Your session ended. Please sign in again.");
    });

    try {
        state.lookups = await getLookups();
    } catch {
        notify("Cannot reach the server. Is it running?");
        return;
    }

    try {
        const { user } = await me();
        showPortal(user);
    } catch {
        showSignedOut();            // not signed in: show the login page
    }
}

start();
