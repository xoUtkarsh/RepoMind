import axios from "axios";

const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_URL ||
    "http://127.0.0.1:8000/api",

  timeout: 600000,

  headers: {
    "Content-Type": "application/json"
  }
});

export const getHealth = async () => {
  const response = await api.get("/health");
  return response.data;
};

export const getRepositories = async () => {
  const response = await api.get("/repositories");
  return response.data;
};

export const indexRepository = async (repoUrl) => {
  const response = await api.post("/repositories/index", {
    repo_url: repoUrl
  });

  return response.data;
};

export const getRepository = async (collectionId) => {
  const response = await api.get(
    `/repositories/${encodeURIComponent(collectionId)}`
  );

  return response.data;
};

export const askQuestion = async (
  collectionId,
  question,
  topK,
  history = [],
  language = null,
  filePath = null
) => {
  const response = await api.post("/chat", {
    collection_id: collectionId,
    question,
    top_k: topK,
    history,
    language,
    file_path: filePath
  });

  return response.data;
};

export const deleteRepository = async (collectionId) => {
  const response = await api.delete(
    `/repositories/${encodeURIComponent(collectionId)}`
  );

  return response.data;
};

export const getErrorMessage = (error) => {
  const detail = error.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).join(", ");
  }

  return error.message || "An unexpected error occurred.";
};

export default api;