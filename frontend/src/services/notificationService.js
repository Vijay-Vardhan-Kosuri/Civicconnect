import apiClient from "../api/client";

export const notificationService = {
  list: (params) => apiClient.get("/notifications/", { params }).then((r) => r.data),
  unreadCount: () => apiClient.get("/notifications/unread-count/").then((r) => r.data),
  markRead: (id) => apiClient.patch(`/notifications/${id}/read/`).then((r) => r.data),
  markAllRead: () => apiClient.post("/notifications/mark-all-read/").then((r) => r.data),
  getPreferences: () => apiClient.get("/notifications/preferences/").then((r) => r.data),
  updatePreferences: (data) =>
    apiClient.patch("/notifications/preferences/", data).then((r) => r.data),
};
