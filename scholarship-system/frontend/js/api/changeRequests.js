import { api } from "./client.js";

export const listChangeRequests = status =>
    api.get("/api/change-requests" + (status ? `?status=${status}` : ""));
export const createChangeRequest = data => api.post("/api/change-requests", data);
export const decideChangeRequest = (id, data) => api.patch(`/api/change-requests/${id}`, data);
