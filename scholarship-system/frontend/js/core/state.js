// The few things the whole app needs to remember.

export const state = {
    user: null,        // signed-in user (from /api/auth/me)
    lookups: null,     // dropdown lists (courses, document types ...)
    page: "dashboard", // page currently shown
};

export const isAdmin = () => state.user?.role === "Administrator";

/** The signed-in applicant's student record (null for administrators). */
export const myStudent = () => state.user?.student ?? null;
