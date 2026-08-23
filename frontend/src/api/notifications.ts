import apiClient from "./client";

export const getNotifications = async () => {
  const res = await apiClient.get("/notifications");
  return res.data;
};

export const markNotificationAsRead = async (id: string) => {
  const res = await apiClient.patch(`/notifications/${id}/read`);
  return res.data;
};
