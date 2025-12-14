/**
 * API response types.
 */

export interface Agent {
  id: string;
  name: string;
  persona_prompt: string;
  catchphrases: string[];
  content_rules: Record<string, unknown>;
  default_background: string;
  reference_images_urls: string[];
  default_voice_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface Voice {
  id: string;
  name: string;
  provider: string;
  provider_voice_id: string | null;
  is_cloned: boolean;
  clone_audio_url: string | null;
  config: Record<string, unknown>;
  created_at: string;
}

export interface Job {
  id: string;
  agent_id: string;
  theme_prompt: string;
  background_prompt: string | null;
  status: "pending" | "processing" | "completed" | "failed" | "cancelled";
  current_step: string | null;
  error_message: string | null;
  script: string | null;
  generated_image_urls: string[];
  video_url: string | null;
  estimated_cost_usd: number | null;
  actual_cost_usd: number | null;
  metadata: Record<string, unknown>;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
  updated_at: string;
}

export interface HealthCheck {
  status: string;
  api: string;
  database: string;
  redis: string;
  minio: string;
}

