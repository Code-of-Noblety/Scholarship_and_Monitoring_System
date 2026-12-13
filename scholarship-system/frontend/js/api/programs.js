import { api } from "./client.js";

export const listPrograms = () => api.get("/api/programs");
export const createProgram = data => api.post("/api/programs", data);
export const updateProgram = (id, data) => api.put(`/api/programs/${id}`, data);
