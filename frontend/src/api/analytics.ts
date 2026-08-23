import apiClient from "./client";

export const getDashboardMetrics = async () => {
  const res = await apiClient.get("/admin/dashboard");
  return res.data;
};

export const getCategoryAnalytics = async () => {
  const res = await apiClient.get("/admin/analytics/categories");
  return res.data;
};

export const getStatusAnalytics = async () => {
  const res = await apiClient.get("/admin/analytics/status");
  return res.data;
};

export const getDepartmentAnalytics = async () => {
  const res = await apiClient.get("/admin/analytics/departments");
  return res.data;
};

export const getLocationAnalytics = async () => {
  const res = await apiClient.get("/admin/analytics/locations");
  return res.data;
};

export const getTrendAnalytics = async () => {
  const res = await apiClient.get("/admin/analytics/trends");
  return res.data;
};
