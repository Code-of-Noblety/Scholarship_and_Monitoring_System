import * as usersApi from "../api/users.js";
import { onAction } from "../core/actions.js";
import { state } from "../core/state.js";
import { badge } from "../components/badge.js";
import { field } from "../components/form.js";
import { actionButton, heading, hint, panel, smallButton, toolbar } from "../components/layout.js";
import { openModal } from "../components/modal.js";
import { searchBox, table } from "../components/table.js";
import { dateOnly } from "../utils/format.js";
import { esc } from "../utils/dom.js";

let users = [];

export async function renderUsers() {
    users = (await usersApi.listUsers()).items;

    return `
        ${heading("User Management", "Manage applicant and administrator accounts.")}
        ${panel(`
            ${toolbar(searchBox(), actionButton("+ Create Administrator", "user:create"))}
            ${table(
                ["User ID", "Username", "Role", "Status", "Created", "Action"],
                users.map(u => [
                    esc(u.id),
                    esc(u.username),
                    esc(u.role),
                    badge(u.is_active ? "Active" : "Inactive"),
                    esc(dateOnly(u.created_at)),
                    smallButton("Reset Password", "user:reset", { id: u.id }) +
                    (u.id === state.user.id ? "" :
                        smallButton(u.is_active ? "Deactivate" : "Activate", "user:toggle", { id: u.id })),
                ])
            )}
        `)}
    `;
}

onAction("user:create", () => openModal({
    title: "Create Administrator Account",
    submit: "Create Account",
    body: `
        ${field("Username", "username")}
        ${field("Password", "password", "", "password", { required: true, minlength: 8 })}
        ${hint("At least 8 characters.")}
    `,
    onSubmit: async data => {
        await usersApi.createAdmin(Object.fromEntries(data));
        return { message: "Administrator account created." };
    },
}));

onAction("user:reset", button => {
    const user = users.find(u => u.id === Number(button.dataset.id));

    openModal({
        title: "Reset Password",
        submit: "Reset Password",
        body: `
            <p>Account: <strong>${esc(user.username)}</strong></p>
            ${field("New Password", "password", "", "password", { required: true, minlength: 8 })}
            ${hint("At least 8 characters. Tell the user their new password.")}
        `,
        onSubmit: async data => {
            await usersApi.resetPassword(user.id, data.get("password"));
            return { message: "Password reset." };
        },
    });
});

onAction("user:toggle", async button => {
    const user = users.find(u => u.id === Number(button.dataset.id));
    await usersApi.setUserActive(user.id, !user.is_active);
    document.dispatchEvent(new CustomEvent("app:refresh"));
});
