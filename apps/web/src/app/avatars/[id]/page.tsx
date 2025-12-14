import { AvatarDetail } from "@/components/avatars/AvatarDetail";

export default function AvatarDetailPage({ params }: { params: { id: string } }) {
  return <AvatarDetail avatarId={params.id} />;
}

