"use client";

import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Job } from "@/types/api";

interface JobCardProps {
  job: Job;
}

export function JobCard({ job }: JobCardProps) {
  const statusColors: Record<string, string> = {
    pending: "bg-yellow-500",
    processing: "bg-blue-500",
    completed: "bg-green-500",
    failed: "bg-red-500",
    cancelled: "bg-gray-500",
  };

  const formatDate = (date: string) => {
    return new Date(date).toLocaleString();
  };

  return (
    <Link href={`/jobs/${job.id}`}>
      <Card className="hover:shadow-lg transition-shadow cursor-pointer">
        <CardHeader>
          <div className="flex justify-between items-start">
            <CardTitle className="text-lg line-clamp-2">
              {job.theme_prompt}
            </CardTitle>
            <Badge
              variant="outline"
              className={statusColors[job.status] + " text-white"}
            >
              {job.status}
            </Badge>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-2 text-sm text-muted-foreground">
            <div>Created: {formatDate(job.created_at)}</div>
            {job.current_step && (
              <div>Current Step: {job.current_step}</div>
            )}
            {job.estimated_cost_usd && (
              <div>
                Estimated Cost: ${job.estimated_cost_usd.toFixed(2)}
              </div>
            )}
            {job.video_url && (
              <div className="text-green-600 font-medium">✓ Video Ready</div>
            )}
            {job.error_message && (
              <div className="text-red-600 text-xs">{job.error_message}</div>
            )}
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}

