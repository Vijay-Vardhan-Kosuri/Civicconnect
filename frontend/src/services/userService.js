import apiClient from "../api/client";

export const auditService = {
  list: (params) => apiClient.get("/audit/", { params }).then((r) => r.data),
};

export const userService = {
  list: (params) => apiClient.get("/auth/users/", { params }).then((r) => r.data),
  create: (data) => apiClient.post("/auth/users/", data).then((r) => r.data),
  update: (id, data) => apiClient.patch(`/auth/users/${id}/`, data).then((r) => r.data),
  deactivate: (id) => apiClient.post(`/auth/users/${id}/deactivate/`).then((r) => r.data),
  activate: (id) => apiClient.post(`/auth/users/${id}/activate/`).then((r) => r.data),
  roles: () => apiClient.get("/auth/roles/").then((r) => r.data),
  changePassword: (data) => apiClient.post("/auth/change-password/", data).then((r) => r.data),
};
