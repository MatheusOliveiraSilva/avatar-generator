import axios from "axios";
import type { Avatar, Job, CreateAvatarRequest, UpdateAvatarRequest } from "@/types/api";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";

const axiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Response interceptor for handling errors
axiosInstance.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      console.error("API Error:", error.response.status, error.response.data);
      
      // Format validation errors from FastAPI
      if (error.response.status === 422 && error.response.data?.detail) {
        const detail = error.response.data.detail;
        if (Array.isArray(detail)) {
          const fieldErrors = detail.map((err: any) => {
            const field = err.loc?.join('.') || 'field';
            return `${field}: ${err.msg}`;
          }).join(', ');
          error.message = `Validation error: ${fieldErrors}`;
        } else if (typeof detail === 'string') {
          error.message = detail;
        }
      }
    } else if (error.request) {
      console.error("Network Error:", error.message);
    } else {
      console.error("Error:", error.message);
    }
    return Promise.reject(error);
  }
);

export const apiClient = {
  // Avatar endpoints
  async listAvatars(): Promise<Avatar[]> {
    const response = await axiosInstance.get("/agents");
    return response.data;
  },

  async getAvatar(id: string): Promise<Avatar> {
    const response = await axiosInstance.get(`/agents/${id}`);
    return response.data;
  },

  async createAvatar(data: CreateAvatarRequest): Promise<Avatar> {
    const response = await axiosInstance.post("/agents", data);
    return response.data;
  },

  async updateAvatar(id: string, data: UpdateAvatarRequest): Promise<Avatar> {
    const response = await axiosInstance.put(`/agents/${id}`, data);
    return response.data;
  },

  async deleteAvatar(id: string): Promise<void> {
    await axiosInstance.delete(`/agents/${id}`);
  },

  async uploadAvatarImages(id: string, files: File[]): Promise<{ images: string[] }> {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append("files", file);
    });

    const response = await axiosInstance.post(`/agents/${id}/images`, formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return response.data;
  },

  // Job endpoints
  async createVideoJob(agentId: string, theme: string, background: string): Promise<Job> {
    const response = await axiosInstance.post("/jobs", {
      agent_id: agentId,
      theme_prompt: theme,
      background_prompt: background,
    });
    return response.data;
  },

  async listVideoJobs(agentId: string): Promise<Job[]> {
    const response = await axiosInstance.get(`/jobs?agent_id=${agentId}`);
    return response.data;
  },

  async getVideoJob(id: string): Promise<Job> {
    const response = await axiosInstance.get(`/jobs/${id}`);
    return response.data;
  },
};

