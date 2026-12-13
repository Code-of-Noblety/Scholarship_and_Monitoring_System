import { api } from "./client.js";

export const listApplications = status =>
    api.get("/api/applications" + (status ? `?status=${encodeURIComponent(status)}` : ""));
export const applyForProgram = programId => api.post("/api/applications", { program_id: programId });
export const getApplication = id => api.get(`/api/applications/${id}`);
export const reviewApplication = (id, data) => api.patch(`/api/applications/${id}/review`, data);
