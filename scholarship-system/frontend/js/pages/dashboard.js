import { getDashboard } from "../api/dashboard.js";
import { isAdmin, myStudent } from "../core/state.js";
import { badge } from "../components/badge.js";
import { stat } from "../components/layout.js";
import { table } from "../components/table.js";
import { applicationCode, money } from "../utils/format.js";
import { esc } from "../utils/dom.js";

function attentionPanel(items) {
    return `
        <div class="panel">
            <h3>${isAdmin() ? "Needs your attention" : "What to do next"}</h3>

            ${items.length ? `
                <ul class="todo-list">
                    ${items.map(item => `
                        <li>
                            <span>${esc(item.text)}</span>
                            <button class="small-btn" data-action="nav:go"
                                data-page="${esc(item.page)}">${esc(item.action)}</button>
                        </li>`).join("")}
                </ul>
            ` : `<p class="empty">You are all caught up. Nothing needs action right now.</p>`}
        </div>
    `;
}

function statusChart(stats) {
    const total = stats.applications;
    const approvedEnd = total ? (stats.approved / total) * 100 : 0;
    const pendingEnd = total ? ((stats.approved + stats.pending) / total) * 100 : 0;

    const gradient = total
        ? `conic-gradient(#16a34a 0% ${approvedEnd}%, #f59e0b ${approvedEnd}% ${pendingEnd}%, #dc2626 ${pendingEnd}% 100%)`
        : "#e2e8f0";

    return `
        <div class="panel">
            <h3>Application Status Overview</h3>
            <div class="chart-layout">
                <div class="donut" style="background:${gradient}" role="img"
                    aria-label="${stats.approved} approved, ${stats.pending} pending, ${stats.rejected} rejected">
                    <div class="donut-center">
                        <h2>${total}</h2>
                        <small>Applications</small>
                    </div>
                </div>
                <div class="legend">
                    <p>🟢 Approved: ${stats.approved}</p>
                    <p>🟡 Pending: ${stats.pending}</p>
                    <p>🔴 Rejected: ${stats.rejected}</p>
                </div>
            </div>
        </div>
    `;
}

export async function renderDashboard() {
    const { stats, attention, recent_applications: recent } = await getDashboard();
    const admin = isAdmin();

    return `
        <div class="welcome-banner">
            <h2>Welcome, ${esc(admin ? "Administrator" : myStudent()?.full_name)}!</h2>
            <p>${admin
                ? "Here is what is waiting for you today."
                : "Follow the steps below to complete your scholarship application."}</p>
        </div>

        ${attentionPanel(attention)}

        <div class="stats-grid">
            ${admin ? stat("Total Students", stats.students) : stat("My Applications", stats.applications)}
            ${stat("Approved", stats.approved)}
            ${stat("Pending Applications", stats.pending)}
            ${stat("Released Allowance", money(stats.released_amount))}
        </div>

        ${statusChart(stats)}

        <div class="panel">
            <h3>Recent Applications</h3>
            ${table(
                ["Application ID", "Student", "Program", "Date", "Status"],
                recent.map(a => [
                    applicationCode(a.id),
                    esc(a.student.full_name),
                    esc(a.program.name),
                    esc(a.applied_at.slice(0, 10)),
                    badge(a.status),
                ]),
                "No applications yet."
            )}
        </div>
    `;
}
