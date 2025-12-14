import Link from "next/link";
import { AvatarList } from "@/components/avatars/AvatarList";

export default function HomePage() {
  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Meus Avatares</h1>
          <p className="text-gray-600 mt-1">
            Gerencie seus avatares e crie vídeos personalizados
          </p>
        </div>
        <Link
          href="/avatars/new"
          className="inline-flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
        >
          + Novo Avatar
        </Link>
      </div>
      
      <AvatarList />
    </div>
  );
}
