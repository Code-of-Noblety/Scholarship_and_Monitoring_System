// Sign in, create account, forgot password and logout.

import * as authApi from "../api/auth.js";
import { onAction } from "../core/actions.js";
import { showPortal, showSignedOut } from "../core/session.js";
import { state } from "../core/state.js";
import { notify } from "../components/toast.js";
import { ApiError } from "../api/client.js";
import { $, esc } from "../utils/dom.js";

function showRegister() {
    $("loginPage").classList.add("hidden");
    $("registerPage").classList.remove("hidden");

    $("regCourse").innerHTML = state.lookups.courses
        .map(c => `<option value="${c.id}">${esc(c.name)}</option>`).join("");
}

function showLogin() {
    $("registerPage").classList.add("hidden");
    $("loginPage").classList.remove("hidden");
}

async function submitLogin(event) {
    event.preventDefault();
    $("loginError").textContent = "";

    try {
        const { user } = await authApi.login($("username").value.trim(), $("password").value);
        $("loginForm").reset();
        showPortal(user);
    } catch (error) {
        if (!(error instanceof ApiError)) throw error;
        $("loginError").textContent = error.message;
    }
}

async function submitRegister(event) {
    event.preventDefault();
    $("registerError").textContent = "";

    if ($("regPassword").value !== $("regConfirm").value) {
        $("registerError").textContent = "Passwords do not match.";
        return;
    }

    const data = Object.fromEntries(new FormData($("registerForm")));
    data.last_name = (data.last_name || "").trim();
    data.first_name = (data.first_name || "").trim();
    data.middle_name = (data.middle_name || "").trim() || null;
    data.course_id = Number(data.course_id);
    data.year_level = Number(data.year_level);

    try {
        await authApi.register(data);
        $("registerForm").reset();
        showLogin();
        notify("Account created. You can sign in now.");
    } catch (error) {
        if (!(error instanceof ApiError)) throw error;
        $("registerError").textContent = error.message;
    }
}

export function initAuthPages() {
    $("loginForm").addEventListener("submit", submitLogin);
    $("registerForm").addEventListener("submit", submitRegister);

    $("showPassword").addEventListener("change", event => {
        $("password").type = event.target.checked ? "text" : "password";
    });

    onAction("auth:show-register", showRegister);
    onAction("auth:show-login", showLogin);
    onAction("auth:forgot", () =>
        notify("Please contact the scholarship administrator to request a password reset."));

    onAction("auth:logout", async () => {
        await authApi.logout();
        showSignedOut();
    });
}
