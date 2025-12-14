// Avatar types
export interface Avatar {
  id: string;
  name: string;
  personality_description: string;
  reference_images_folder: string | null;
  has_generated_images: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateAvatarRequest {
  name: string;
  personality_description: string;
  reference_images_folder?: string | null;
}

export interface UpdateAvatarRequest {
  name?: string;
  personality_description?: string;
  reference_images_folder?: string | null;
}

// Job types
export interface Job {
  id: string;
  agent_id: string;
  theme_prompt: string;
  background_prompt: string | null;
  status: string;
  current_step: string | null;
  error_message: string | null;
  script: string | null;
  generated_image_urls: string[];
  video_url: string | null;
  estimated_cost_usd: number | null;
  actual_cost_usd: number | null;
  metadata: Record<string, any>;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  updated_at: string;
}

export interface CreateJobRequest {
  agent_id: string;
  theme_prompt: string;
  background_prompt?: string;
}

// WebSocket progress event
export interface ProgressEvent {
  step: string;
  progress: number;
  message: string;
  data?: any;
}
