"use client";

import { useState } from "react";
import { apiClient } from "@/lib/api-client";
import { VideoProgressTracker } from "./VideoProgressTracker";

interface VideoGenerationDialogProps {
  avatarId: string;
  avatarName: string;
  onClose: () => void;
}

export function VideoGenerationDialog({ avatarId, avatarName, onClose }: VideoGenerationDialogProps) {
  const [generating, setGenerating] = useState(false);
  const [jobId, setJobId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [formData, setFormData] = useState({
    theme: "",
    background: "",
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    setError(null);

    try {
      const job = await apiClient.createVideoJob(
        avatarId,
        formData.theme,
        formData.background || "Ambiente neutro e profissional"
      );
      setJobId(job.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start video generation");
      console.error("Failed to start video generation:", err);
      setGenerating(false);
    }
  };

  const handleComplete = () => {
    window.location.reload(); // Reload to show the new video
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg max-w-2xl w-full p-6">
        {!generating ? (
          <>
            <div className="flex justify-between items-start mb-6">
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Gerar Vídeo</h2>
                <p className="text-gray-600 mt-1">Avatar: {avatarName}</p>
              </div>
              <button
                onClick={onClose}
                className="text-gray-400 hover:text-gray-600"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            {error && (
              <div className="mb-4 bg-red-50 border border-red-200 rounded-lg p-4">
                <p className="text-red-800">{error}</p>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <label htmlFor="theme" className="block text-sm font-medium text-gray-700 mb-2">
                  Tema do Vídeo *
                </label>
                <textarea
                  id="theme"
                  required
                  rows={4}
                  value={formData.theme}
                  onChange={(e) => setFormData({ ...formData, theme: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Ex: contando como é o desafio de criar filhos, use sabedorias de pessoas do interior e coisas do gênero"
                />
              </div>

              <div>
                <label htmlFor="background" className="block text-sm font-medium text-gray-700 mb-2">
                  Cenário/Fundo
                </label>
                <input
                  type="text"
                  id="background"
                  value={formData.background}
                  onChange={(e) => setFormData({ ...formData, background: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Ex: background com vacas ao fundo na fazenda"
                />
                <p className="mt-1 text-sm text-gray-500">
                  Se não informado, será usado um ambiente neutro
                </p>
              </div>

              <div className="flex gap-4">
                <button
                  type="submit"
                  className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
                >
                  Gerar Vídeo
                </button>
                <button
                  type="button"
                  onClick={onClose}
                  className="px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition"
                >
                  Cancelar
                </button>
              </div>
            </form>
          </>
        ) : (
          <VideoProgressTracker jobId={jobId!} onComplete={handleComplete} onClose={onClose} />
        )}
      </div>
    </div>
  );
}

