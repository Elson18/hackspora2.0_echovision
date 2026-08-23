import apiClient from "./client";

export const createComplaint = async (payload: any) => {
  const res = await apiClient.post("/complaints", payload);
  return res.data;
};

export const getComplaintDetails = async (id: string) => {
  const res = await apiClient.get(`/complaints/${id}`);
  return res.data;
};

export const getMyComplaints = async (limit = 50, skip = 0) => {
  const res = await apiClient.get(`/complaints/my?limit=${limit}&skip=${skip}`);
  return res.data;
};

export const updateComplaint = async (id: string, payload: any) => {
  const res = await apiClient.patch(`/complaints/${id}`, payload);
  return res.data;
};

export const deleteComplaint = async (id: string) => {
  const res = await apiClient.delete(`/complaints/${id}`);
  return res.data;
};

export const getComplaintTracking = async (id: string) => {
  const res = await apiClient.get(`/complaints/${id}/tracking`);
  return res.data;
};

export const getComplaintHistory = async (id: string) => {
  const res = await apiClient.get(`/complaints/${id}/history`);
  return res.data;
};

export const getComments = async (id: string) => {
  const res = await apiClient.get(`/complaints/${id}/comments`);
  return res.data;
};

export const addComment = async (id: string, comment: string) => {
  const res = await apiClient.post(`/complaints/${id}/comments`, { comment });
  return res.data;
};

export const uploadAttachment = async (id: string, file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  const res = await apiClient.post(`/complaints/${id}/attachments`, formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return res.data;
};

export const assignComplaint = async (id: string, departmentId: string, officerId: string) => {
  const res = await apiClient.post(`/complaints/${id}/assign`, {
    department_id: departmentId,
    officer_id: officerId,
  });
  return res.data;
};

export const resolveComplaint = async (id: string, resolutionNotes: string) => {
  const res = await apiClient.post(`/complaints/${id}/resolve`, {
    resolution_notes: resolutionNotes,
  });
  return res.data;
};

export const submitFeedback = async (id: string, rating: number, comment?: string) => {
  const res = await apiClient.post(`/complaints/${id}/feedback`, {
    rating,
    comment,
  });
  return res.data;
};

export const reopenComplaint = async (id: string, reason: string) => {
  const res = await apiClient.post(`/complaints/${id}/reopen?reason=${encodeURIComponent(reason)}`);
  return res.data;
};

export const getMapComplaints = async () => {
  const res = await apiClient.get("/complaints/map");
  return res.data;
};
