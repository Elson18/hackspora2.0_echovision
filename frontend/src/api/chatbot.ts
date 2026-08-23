import apiClient from "./client";

export const sendMessage = async (payload: { session_id?: string; message: string; language?: string }) => {
  const res = await apiClient.post("/chatbot/message", payload);
  return res.data;
};

export const sendVoiceQuery = async (audioBlob: Blob, sessionId?: string, language?: string) => {
  const formData = new FormData();
  formData.append("file", audioBlob, "voice.wav");
  if (sessionId) formData.append("session_id", sessionId);
  if (language) formData.append("language", language);
  
  const res = await apiClient.post("/chatbot/voice", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return res.data;
};

export const getSpeechSynthesis = async (text: string, language: string) => {
  const res = await apiClient.post("/chatbot/speech", { text, language }, {
    responseType: "blob",
  });
  return res.data;
};
