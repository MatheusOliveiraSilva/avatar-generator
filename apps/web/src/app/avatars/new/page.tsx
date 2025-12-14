import { AvatarForm } from "@/components/avatars/AvatarForm";

export default function NewAvatarPage() {
  return (
    <div className="container mx-auto px-4 py-8 max-w-2xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Novo Avatar</h1>
        <p className="text-gray-600 mt-1">
          Crie um novo avatar para gerar vídeos personalizados
        </p>
      </div>
      
      <AvatarForm />
    </div>
  );
}

