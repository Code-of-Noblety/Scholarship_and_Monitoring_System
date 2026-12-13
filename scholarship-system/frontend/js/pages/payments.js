import * as paymentsApi from "../api/payments.js";
import { listApplications } from "../api/applications.js";
import { onAction } from "../core/actions.js";
import { isAdmin, state } from "../core/state.js";
import { badge } from "../components/badge.js";
import { field, selectField } from "../components/form.js";
import { actionButton, heading, panel, smallButton, stat, toolbar } from "../components/layout.js";
import { openModal } from "../components/modal.js";
import { searchBox, table } from "../components/table.js";
import { applicationCode, dateOnly, money } from "../utils/format.js";
import { esc } from "../utils/dom.js";

let payments = [];

export async function renderPayments() {
    const data = await paymentsApi.listPayments();
    payments = data.items;
    const admin = isAdmin();

    return `
        ${heading(admin ? "Billing & Disbursements" : "Billing & Allowance",
            admin ? "Record allowance payments for approved applications."
                  : "Your scholarship allowance payments.")}

        <div class="stats-grid">
            ${stat("Total Released", money(data.totals.total_released))}
            ${stat("Records", data.totals.records)}
            ${stat("Pending", data.totals.pending)}
            ${stat("Released", data.totals.released)}
        </div>

        ${panel(`
            ${toolbar(searchBox(), admin ? actionButton("+ Add Payment", "payment:edit") : "")}
            ${table(
                ["Application", "Student", "Program", "Amount", "Method", "Reference", "Release Date", "Status", ...(admin ? ["Action"] : [])],
                payments.map(p => [
                    applicationCode(p.application.id),
                    esc(p.application.student_name),
                    esc(p.application.program_name),
                    money(p.amount),
                    esc(p.payment_method.name),
                    esc(p.reference_number),
                    esc(dateOnly(p.release_date)),
                    badge(p.status),
                    ...(admin ? [smallButton("Edit", "payment:edit", { id: p.id })] : []),
                ]),
                "No payments yet."
            )}
        `)}
    `;
}

onAction("payment:edit", async button => {
    const payment = payments.find(p => p.id === Number(button.dataset.id));
    const approved = (await listApplications("Approved")).items;

    // When editing, the payment's own application must stay selectable.
    const options = approved.map(a =>
        [a.id, `${applicationCode(a.id)} · ${a.student.full_name} · ${a.program.name}`]);

    if (!options.length) {
        return openModal({
            title: "Add Payment", submit: "Close",
            body: `<p class="fit neutral">There are no approved applications to pay yet.</p>`,
            onSubmit: async () => ({ message: "No payment added." }),
        });
    }

    openModal({
        title: payment ? "Edit Payment" : "Add Payment",
        body: `
            ${selectField("Approved application", "application_id", options, payment?.application.id)}
            <div class="form-grid">
                ${field("Amount (₱)", "amount", payment?.amount ?? "", "number", { required: true, min: 0.01, step: 0.01 })}
                ${selectField("Payment method", "payment_method_id",
                    state.lookups.payment_methods.map(m => [m.id, m.name]), payment?.payment_method.id)}
                ${field("Reference number", "reference_number", payment?.reference_number ?? "")}
                ${selectField("Status", "status", ["Pending", "Released", "Cancelled"], payment?.status ?? "Pending")}
            </div>
            ${field("Release date (required when Released)", "release_date", payment?.release_date?.slice(0, 10) ?? "", "date", {})}
        `,
        onSubmit: async data => {
            const body = Object.fromEntries(data);
            body.application_id = Number(body.application_id);
            body.payment_method_id = Number(body.payment_method_id);
            body.release_date = body.release_date || null;

            payment ? await paymentsApi.updatePayment(payment.id, body)
                    : await paymentsApi.createPayment(body);
            return { message: payment ? "Payment updated." : "Payment added." };
        },
    });
});
