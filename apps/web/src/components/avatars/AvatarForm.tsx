"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api-client";

export function AvatarForm() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [formData, setFormData] = useState({
    name: "",
    personality_description: "",
    reference_images_folder: "",
  });
  const [uploadImages, setUploadImages] = useState<File[]>([]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    // Validate required fields
    if (!formData.name.trim()) {
      setError("Nome é obrigatório");
      setLoading(false);
      return;
    }

    if (!formData.personality_description.trim()) {
      setError("Descrição de personalidade é obrigatória");
      setLoading(false);
      return;
    }

    try {
      // Create avatar
      const avatar = await apiClient.createAvatar({
        name: formData.name.trim(),
        personality_description: formData.personality_description.trim(),
        reference_images_folder: formData.reference_images_folder.trim() || null,
      });

      // Upload images if provided
      if (uploadImages.length > 0) {
        await apiClient.uploadAvatarImages(avatar.id, uploadImages);
      }

      router.push(`/avatars/${avatar.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create avatar");
      console.error("Failed to create avatar:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setUploadImages(Array.from(e.target.files));
    }
  };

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
            placeholder="Ex: Tião"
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
            placeholder="Ex: Vendedor maluco de produtos inúteis. Sotaque caipira forte, sempre falando 'uai', 'sô' e 'trem bão'. Energético e persuasivo."
          />
          <p className="mt-1 text-sm text-gray-500">
            Descreva a personalidade, sotaque, maneirismos e características únicas do avatar
          </p>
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
            placeholder="Ex: assets/avatar_tiao/photos"
          />
          <p className="mt-1 text-sm text-gray-500">
            Caminho para pasta com imagens de referência locais
          </p>
        </div>

        <div>
          <label htmlFor="images" className="block text-sm font-medium text-gray-700 mb-2">
            Upload de Imagens (opcional)
          </label>
          <input
            type="file"
            id="images"
            multiple
            accept="image/*"
            onChange={handleFileChange}
            className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
          <p className="mt-1 text-sm text-gray-500">
            Faça upload de até 10 imagens de referência (PNG, JPG, WEBP)
          </p>
          {uploadImages.length > 0 && (
            <p className="mt-2 text-sm text-green-600">
              {uploadImages.length} arquivo(s) selecionado(s)
            </p>
          )}
        </div>

        <div className="flex gap-4">
          <button
            type="submit"
            disabled={loading}
            className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? "Criando..." : "Criar Avatar"}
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

