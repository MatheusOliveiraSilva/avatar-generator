"use client";

import { useEffect, useState } from "react";

interface ProgressEvent {
  step: string;
  progress: number;
  message: string;
  data?: any;
}

interface VideoProgressTrackerProps {
  jobId: string;
  onComplete: () => void;
  onClose: () => void;
}

export function VideoProgressTracker({ jobId, onComplete, onClose }: VideoProgressTrackerProps) {
  const [progress, setProgress] = useState<ProgressEvent>({
    step: "connected",
    progress: 0,
    message: "Conectando...",
  });
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/api/v1/ws/jobs/${jobId}`);

    ws.onopen = () => {
      console.log("WebSocket connected");
    };

    ws.onmessage = (event) => {
      const data: ProgressEvent = JSON.parse(event.data);
      console.log("Progress update:", data);
      setProgress(data);

      if (data.step === "completed") {
        setTimeout(() => {
          ws.close();
          onComplete();
        }, 2000);
      } else if (data.step === "failed") {
        setError(data.message);
        setTimeout(() => ws.close(), 3000);
      }
    };

    ws.onerror = (error) => {
      console.error("WebSocket error:", error);
      setError("Erro de conexão");
    };

    ws.onclose = () => {
      console.log("WebSocket disconnected");
    };

    return () => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.close();
      }
    };
  }, [jobId, onComplete]);

  const getStepLabel = (step: string) => {
    const labels: Record<string, string> = {
      connected: "Conectado",
      script_generation: "Gerando roteiro",
      image_generation: "Gerando imagens",
      check_images: "Verificando imagens",
      video_generation: "Gerando vídeo",
      completed: "Concluído",
      failed: "Falhou",
    };
    return labels[step] || step;
  };

  return (
    <div className="py-8">
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          {progress.step === "completed" ? "Vídeo Gerado!" : "Gerando Vídeo..."}
        </h2>
        <p className="text-gray-600">{progress.message}</p>
      </div>

      {error ? (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
          <p className="text-red-800">{error}</p>
        </div>
      ) : (
        <>
          <div className="mb-6">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>{getStepLabel(progress.step)}</span>
              <span>{Math.round(progress.progress * 100)}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-3">
              <div
                className="bg-blue-600 h-3 rounded-full transition-all duration-500"
                style={{ width: `${progress.progress * 100}%` }}
              ></div>
            </div>
          </div>

          <div className="space-y-3">
            {["script_generation", "check_images", "video_generation", "completed"].map((step, idx) => {
              const isActive = progress.step === step;
              const isCompleted = ["script_generation", "check_images"].includes(step) && 
                                 ["video_generation", "completed"].includes(progress.step);
              const isPending = !isActive && !isCompleted;

              return (
                <div key={step} className="flex items-center gap-3">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                    isCompleted ? "bg-green-500" :
                    isActive ? "bg-blue-600 animate-pulse" :
                    "bg-gray-300"
                  }`}>
                    {isCompleted ? (
                      <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                      </svg>
                    ) : (
                      <span className="text-white text-sm font-semibold">{idx + 1}</span>
                    )}
                  </div>
                  <span className={`${
                    isActive ? "text-blue-600 font-semibold" :
                    isCompleted ? "text-gray-900" :
                    "text-gray-500"
                  }`}>
                    {getStepLabel(step)}
                  </span>
                </div>
              );
            })}
          </div>
        </>
      )}

      {(progress.step === "completed" || error) && (
        <button
          onClick={onClose}
          className="w-full mt-6 px-6 py-3 bg-gray-900 text-white rounded-lg hover:bg-gray-800 transition"
        >
          Fechar
        </button>
      )}
    </div>
  );
}

