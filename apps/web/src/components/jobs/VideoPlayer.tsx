"use client";

interface VideoPlayerProps {
  videoUrl: string;
  title?: string;
}

export function VideoPlayer({ videoUrl, title }: VideoPlayerProps) {
  return (
    <div className="w-full max-w-md mx-auto">
      <div className="aspect-[9/16] bg-black rounded-lg overflow-hidden">
        <video
          src={videoUrl}
          controls
          className="w-full h-full object-contain"
          title={title || "Generated Video"}
        >
          Your browser does not support the video tag.
        </video>
      </div>
      {title && (
        <div className="mt-4 text-center text-sm text-muted-foreground">
          {title}
        </div>
      )}
    </div>
  );
}

