// Turning raw API values into text for the screen.

export const money = amount =>
    "₱" + Number(amount || 0).toLocaleString("en-PH", {
        minimumFractionDigits: 2, maximumFractionDigits: 2,
    });

export const gpa = value => Number(value).toFixed(2);

/** "2026-12-12T10:30:00Z" -> "2026-12-12" */
export const dateOnly = iso => (iso ? String(iso).slice(0, 10) : "—");

export const dateTime = iso =>
    iso ? new Date(iso).toLocaleString("en-PH") : "—";

export const applicationCode = id => `APP-${id}`;
