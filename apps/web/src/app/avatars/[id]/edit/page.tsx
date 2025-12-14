import { AvatarEditForm } from "@/components/avatars/AvatarEditForm";

export default function EditAvatarPage({ params }: { params: { id: string } }) {
  return (
    <div className="container mx-auto px-4 py-8 max-w-2xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Editar Avatar</h1>
        <p className="text-gray-600 mt-1">
          Atualize as informações do avatar
        </p>
      </div>
      
      <AvatarEditForm avatarId={params.id} />
    </div>
  );
}

