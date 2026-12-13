import { api } from "./client.js";

export const listUsers = () => api.get("/api/users");
export const createAdmin = data => api.post("/api/users", data);
export const resetPassword = (id, password) => api.post(`/api/users/${id}/reset-password`, { password });
export const setUserActive = (id, isActive) => api.patch(`/api/users/${id}`, { is_active: isActive });
