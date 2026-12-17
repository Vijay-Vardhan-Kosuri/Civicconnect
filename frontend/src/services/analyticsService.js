import apiClient from "../api/client";

export const analyticsService = {
  citizenDashboard: () => apiClient.get("/citizens/dashboard/").then((r) => r.data),
  citizenProfile: () => apiClient.get("/citizens/profile/").then((r) => r.data),
  updateCitizenProfile: (data) => apiClient.patch("/citizens/profile/", data).then((r) => r.data),
  overview: (params) => apiClient.get("/analytics/overview/", { params }).then((r) => r.data),
  departments: (params) => apiClient.get("/analytics/departments/", { params }).then((r) => r.data),
  categories: (params) => apiClient.get("/analytics/categories/", { params }).then((r) => r.data),
  wards: (params) => apiClient.get("/analytics/wards/", { params }).then((r) => r.data),
  trends: (params) => apiClient.get("/analytics/trends/", { params }).then((r) => r.data),
  exportReport: async (format = "csv", params = {}) => {
    const res = await apiClient.get("/analytics/export/", {
      params: { ...params, format },
      responseType: "blob",
    });
    const ext = format === "excel" ? "xlsx" : format;
    const url = URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `civicconnect_report.${ext}`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
  },
};
