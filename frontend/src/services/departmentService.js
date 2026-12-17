import apiClient from "../api/client";

export const departmentService = {
  list: (params) => apiClient.get("/departments/", { params }).then((r) => r.data),
  get: (id) => apiClient.get(`/departments/${id}/`).then((r) => r.data),
  create: (data) => apiClient.post("/departments/", data).then((r) => r.data),
  update: (id, data) => apiClient.patch(`/departments/${id}/`, data).then((r) => r.data),
  deactivate: (id) => apiClient.post(`/departments/${id}/deactivate/`).then((r) => r.data),
  officers: (id) => apiClient.get(`/departments/${id}/officers/`).then((r) => r.data),
};
