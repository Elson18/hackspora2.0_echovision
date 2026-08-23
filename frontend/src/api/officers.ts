import apiClient from "./client";

export const getOfficers = async (departmentId?: string) => {
  const url = departmentId ? `/officers?department_id=${departmentId}` : "/officers";
  const res = await apiClient.get(url);
  return res.data;
};

export const createOfficer = async (payload: any) => {
  const res = await apiClient.post("/officers", payload);
  return res.data;
};

export const getOfficerDetails = async (id: string) => {
  const res = await apiClient.get(`/officers/${id}`);
  return res.data;
};

export const updateOfficer = async (id: string, payload: { department_id?: string; is_active?: boolean }) => {
  const res = await apiClient.patch(`/officers/${id}`, payload);
  return res.data;
};
