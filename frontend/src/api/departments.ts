import apiClient from "./client";

export const getDepartments = async () => {
  const res = await apiClient.get("/departments");
  return res.data;
};

export const createDepartment = async (payload: { name: string; description?: string }) => {
  const res = await apiClient.post("/departments", payload);
  return res.data;
};

export const updateDepartment = async (id: string, payload: { name?: string; description?: string }) => {
  const res = await apiClient.patch(`/departments/${id}`, payload);
  return res.data;
};

export const deleteDepartment = async (id: string) => {
  const res = await apiClient.delete(`/departments/${id}`);
  return res.data;
};
