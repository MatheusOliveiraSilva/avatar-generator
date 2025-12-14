"use client";

import { useEffect, useState } from "react";
import { AvatarCard } from "./AvatarCard";
import { apiClient } from "@/lib/api-client";
import type { Avatar } from "@/types/api";

export function AvatarList() {
  const [avatars, setAvatars] = useState<Avatar[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadAvatars();
  }, []);

  const loadAvatars = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.listAvatars();
      setAvatars(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load avatars");
      console.error("Failed to load avatars:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Tem certeza que deseja deletar este avatar?")) {
      return;
    }

    try {
      await apiClient.deleteAvatar(id);
      await loadAvatars();
    } catch (err) {
      alert("Falha ao deletar avatar");
      console.error("Failed to delete avatar:", err);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Erro: {error}</p>
      </div>
    );
  }

  if (avatars.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600 mb-4">Nenhum avatar cadastrado ainda</p>
        <a
          href="/avatars/new"
          className="inline-block px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
        >
          Criar Primeiro Avatar
        </a>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {avatars.map((avatar) => (
        <AvatarCard
          key={avatar.id}
          avatar={avatar}
          onDelete={() => handleDelete(avatar.id)}
        />
      ))}
    </div>
  );
}

