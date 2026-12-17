import apiClient from "../api/client";

export const complaintService = {
  list: (params) => apiClient.get("/complaints/", { params }).then((r) => r.data),
  get: (id) => apiClient.get(`/complaints/${id}/`).then((r) => r.data),
  create: (data) => apiClient.post("/complaints/", data).then((r) => r.data),
  update: (id, data) => apiClient.patch(`/complaints/${id}/`, data).then((r) => r.data),
  verify: (id, data) => apiClient.post(`/complaints/${id}/verify/`, data).then((r) => r.data),
  reject: (id, reason) => apiClient.post(`/complaints/${id}/reject/`, { reason }).then((r) => r.data),
  requestInfo: (id, message) =>
    apiClient.post(`/complaints/${id}/request-info/`, { message }).then((r) => r.data),
  transition: (id, data) =>
    apiClient.post(`/complaints/${id}/transition/`, data).then((r) => r.data),
  reopen: (id, reason) =>
    apiClient.post(`/complaints/${id}/reopen/`, { reason }).then((r) => r.data),
  escalate: (id, reason) =>
    apiClient.post(`/complaints/${id}/escalate/`, { reason }).then((r) => r.data),
  mapMarkers: (params) => apiClient.get("/complaints/map/", { params }).then((r) => r.data),
  categories: (params) =>
    apiClient.get("/complaints/categories/", { params }).then((r) => r.data),
  createCategory: (data) =>
    apiClient.post("/complaints/categories/", data).then((r) => r.data),
  uploadAttachment: (formData) =>
    apiClient
      .post("/documents/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      })
      .then((r) => r.data),
};
