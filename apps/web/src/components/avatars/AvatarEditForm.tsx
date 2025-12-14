"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api-client";
import type { Avatar } from "@/types/api";

interface AvatarEditFormProps {
  avatarId: string;
}

export function AvatarEditForm({ avatarId }: AvatarEditFormProps) {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [avatar, setAvatar] = useState<Avatar | null>(null);
  const [formData, setFormData] = useState({
    name: "",
    personality_description: "",
    reference_images_folder: "",
  });

  useEffect(() => {
    loadAvatar();
  }, [avatarId]);

  const loadAvatar = async () => {
    try {
      setLoading(true);
      const data = await apiClient.getAvatar(avatarId);
      setAvatar(data);
      setFormData({
        name: data.name,
        personality_description: data.personality_description,
        reference_images_folder: data.reference_images_folder || "",
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load avatar");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);

    try {
      await apiClient.updateAvatar(avatarId, {
        name: formData.name,
        personality_description: formData.personality_description,
        reference_images_folder: formData.reference_images_folder || null,
      });

      router.push(`/avatars/${avatarId}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update avatar");
      console.error("Failed to update avatar:", err);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error && !avatar) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Erro: {error}</p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-lg border border-gray-200 p-6">
      {error && (
        <div className="mb-4 bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">{error}</p>
        </div>
      )}

      <div className="space-y-6">
        <div>
          <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-2">
            Nome do Avatar *
          </label>
          <input
            type="text"
            id="name"
            required
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>

        <div>
          <label htmlFor="personality" className="block text-sm font-medium text-gray-700 mb-2">
            Personalidade, Sotaque e Tiques *
          </label>
          <textarea
            id="personality"
            required
            rows={6}
            value={formData.personality_description}
            onChange={(e) => setFormData({ ...formData, personality_description: e.target.value })}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>

        <div>
          <label htmlFor="folder" className="block text-sm font-medium text-gray-700 mb-2">
            Pasta de Imagens (opcional)
          </label>
          <input
            type="text"
            id="folder"
            value={formData.reference_images_folder}
            onChange={(e) => setFormData({ ...formData, reference_images_folder: e.target.value })}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>

        <div className="flex gap-4">
          <button
            type="submit"
            disabled={submitting}
            className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {submitting ? "Salvando..." : "Salvar Alterações"}
          </button>
          <button
            type="button"
            onClick={() => router.back()}
            className="px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition"
          >
            Cancelar
          </button>
        </div>
      </div>
    </form>
  );
}

