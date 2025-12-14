"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { apiClient } from "@/lib/api-client";
import type { Avatar } from "@/types/api";
import { VideoGenerationDialog } from "../videos/VideoGenerationDialog";
import { VideoList } from "../videos/VideoList";

interface AvatarDetailProps {
  avatarId: string;
}

export function AvatarDetail({ avatarId }: AvatarDetailProps) {
  const [avatar, setAvatar] = useState<Avatar | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showGenerateDialog, setShowGenerateDialog] = useState(false);

  useEffect(() => {
    loadAvatar();
  }, [avatarId]);

  const loadAvatar = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getAvatar(avatarId);
      setAvatar(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load avatar");
      console.error("Failed to load avatar:", err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error || !avatar) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">Erro: {error || "Avatar not found"}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <Link href="/" className="text-blue-600 hover:text-blue-700 mb-4 inline-block">
          ← Voltar
        </Link>
        
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{avatar.name}</h1>
            <p className="text-gray-600 mt-1">Avatar criado em {new Date(avatar.created_at).toLocaleDateString()}</p>
          </div>
          <div className="flex gap-3">
            <Link
              href={`/avatars/${avatar.id}/edit`}
              className="px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition"
            >
              Editar
            </Link>
            <button
              onClick={() => setShowGenerateDialog(true)}
              className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
            >
              + Gerar Vídeo
            </button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2 bg-white rounded-lg border border-gray-200 p-6">
          <h2 className="text-xl font-semibold mb-4">Personalidade</h2>
          <p className="text-gray-700 whitespace-pre-line">{avatar.personality_description}</p>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h2 className="text-xl font-semibold mb-4">Informações</h2>
          <dl className="space-y-3">
            <div>
              <dt className="text-sm text-gray-500">Status de Imagens</dt>
              <dd className="text-gray-900">
                {avatar.has_generated_images ? "Geradas por IA" : 
                 avatar.reference_images_folder ? "Imagens locais" : "Sem imagens"}
              </dd>
            </div>
            {avatar.reference_images_folder && (
              <div>
                <dt className="text-sm text-gray-500">Pasta de Imagens</dt>
                <dd className="text-gray-900 text-sm break-all">{avatar.reference_images_folder}</dd>
              </div>
            )}
            <div>
              <dt className="text-sm text-gray-500">Última Atualização</dt>
              <dd className="text-gray-900">{new Date(avatar.updated_at).toLocaleDateString()}</dd>
            </div>
          </dl>
        </div>
      </div>

      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h2 className="text-2xl font-semibold mb-6">Vídeos Gerados</h2>
        <VideoList avatarId={avatar.id} />
      </div>

      {showGenerateDialog && (
        <VideoGenerationDialog
          avatarId={avatar.id}
          avatarName={avatar.name}
          onClose={() => setShowGenerateDialog(false)}
        />
      )}
    </div>
  );
}

