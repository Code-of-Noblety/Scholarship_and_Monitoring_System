import { api } from "./client.js";

export const listStudents = () => api.get("/api/students");
export const getMyProfile = () => api.get("/api/students/me");
export const updateMyProfile = data => api.patch("/api/students/me", data);
export const updateStudent = (id, data) => api.patch(`/api/students/${id}`, data);
