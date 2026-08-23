import apiClient from "./client";

export const login = async (payload: any) => {
  const res = await apiClient.post("/auth/login", payload);
  return res.data;
};

export const register = async (payload: any) => {
  const res = await apiClient.post("/auth/register", payload);
  return res.data;
};

export const getMe = async () => {
  const res = await apiClient.get("/auth/me");
  return res.data;
};

export const forgotPassword = async (payload: { email: string }) => {
  const res = await apiClient.post("/auth/forgot-password", payload);
  return res.data;
};

export const resetPassword = async (payload: { token: string; new_password: string }) => {
  const res = await apiClient.post("/auth/reset-password", payload);
  return res.data;
};

export const updateUserLanguage = async (language: string) => {
  const res = await apiClient.patch("/users/language", { language });
  return res.data;
};
