"use client";

import { useEffect, useState } from "react";
import { apiClient } from "@/lib/api-client";
import type { Job } from "@/types/api";

interface VideoListProps {
  avatarId: string;
}

export function VideoList({ avatarId }: VideoListProps) {
  const [videos, setVideos] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadVideos();
  }, [avatarId]);

  const loadVideos = async () => {
    try {
      setLoading(true);
      const data = await apiClient.listVideoJobs(avatarId);
      setVideos(data);
    } catch (err) {
      console.error("Failed to load videos:", err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-8 text-gray-600">Carregando vídeos...</div>;
  }

  if (videos.length === 0) {
    return (
      <div className="text-center py-8 text-gray-600">
        Nenhum vídeo gerado ainda. Clique em "Gerar Vídeo" para começar!
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {videos.map((video) => (
        <div key={video.id} className="border border-gray-200 rounded-lg p-4">
          <div className="flex justify-between items-start mb-3">
            <div>
              <h3 className="font-semibold text-gray-900">{video.theme_prompt}</h3>
              <p className="text-sm text-gray-500 mt-1">
                {new Date(video.created_at).toLocaleString()}
              </p>
            </div>
            <span className={`px-3 py-1 rounded-full text-sm font-medium ${
              video.status === "completed" ? "bg-green-100 text-green-800" :
              video.status === "processing" ? "bg-blue-100 text-blue-800" :
              video.status === "failed" ? "bg-red-100 text-red-800" :
              "bg-gray-100 text-gray-800"
            }`}>
              {video.status === "completed" ? "Concluído" :
               video.status === "processing" ? "Processando" :
               video.status === "failed" ? "Falhou" : video.status}
            </span>
          </div>

          {video.status === "completed" && video.video_url && (
            <div className="mt-4">
              {video.video_url.includes("commondatastorage.googleapis.com") && (
                <div className="mb-2 bg-yellow-50 border border-yellow-200 rounded-lg p-3">
                  <p className="text-sm text-yellow-800">
                    📹 <strong>Vídeo de Demonstração</strong> - Este é um vídeo de exemplo do Big Buck Bunny.
                    O vídeo real do avatar será gerado quando a integração com Veo 3.1 estiver completa.
                  </p>
                </div>
              )}
              <video
                src={video.video_url}
                controls
                preload="metadata"
                crossOrigin="anonymous"
                className="w-full rounded-lg bg-gray-900"
                style={{ maxHeight: "500px" }}
              >
                Seu navegador não suporta o elemento de vídeo.
              </video>
              <p className="mt-2 text-xs text-gray-500">
                URL: {video.video_url}
              </p>
            </div>
          )}

          {video.status === "failed" && video.error_message && (
            <div className="mt-2 text-sm text-red-600">
              Erro: {video.error_message}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

