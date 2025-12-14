"use client";

import { useEffect, useState } from "react";
import { use } from "react";
import Link from "next/link";
import { apiClient } from "@/lib/api-client";
import { Job } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { VideoPlayer } from "@/components/jobs/VideoPlayer";

export default function JobDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const resolvedParams = use(params);
  const [job, setJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchJob();
    // Poll for updates every 3 seconds if job is still processing
    const interval = setInterval(() => {
      if (job?.status === "processing" || job?.status === "pending") {
        fetchJob();
      }
    }, 3000);
    return () => clearInterval(interval);
  }, [resolvedParams.id, job?.status]);

  const fetchJob = async () => {
    try {
      const response = await apiClient.get<Job>(
        `/api/v1/jobs/${resolvedParams.id}`
      );
      setJob(response.data);
      setError(null);
    } catch (err) {
      console.error("Failed to fetch job:", err);
      setError("Failed to load job details");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="text-lg text-muted-foreground">Loading job...</div>
        </div>
      </div>
    );
  }

  if (error || !job) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="text-center text-red-600">{error || "Job not found"}</div>
        <div className="text-center mt-4">
          <Link href="/jobs">
            <Button variant="outline">Back to Jobs</Button>
          </Link>
        </div>
      </div>
    );
  }

  const statusColors: Record<string, string> = {
    pending: "bg-yellow-500",
    processing: "bg-blue-500",
    completed: "bg-green-500",
    failed: "bg-red-500",
    cancelled: "bg-gray-500",
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold">Job Details</h1>
        <Link href="/jobs">
          <Button variant="outline">Back to Jobs</Button>
        </Link>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <div className="flex justify-between items-start">
                <CardTitle>Status</CardTitle>
                <Badge
                  variant="outline"
                  className={statusColors[job.status] + " text-white"}
                >
                  {job.status}
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm">
                {job.current_step && (
                  <div>
                    <strong>Current Step:</strong> {job.current_step}
                  </div>
                )}
                <div>
                  <strong>Created:</strong>{" "}
                  {new Date(job.created_at).toLocaleString()}
                </div>
                {job.started_at && (
                  <div>
                    <strong>Started:</strong>{" "}
                    {new Date(job.started_at).toLocaleString()}
                  </div>
                )}
                {job.completed_at && (
                  <div>
                    <strong>Completed:</strong>{" "}
                    {new Date(job.completed_at).toLocaleString()}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Prompt</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm">{job.theme_prompt}</p>
              {job.background_prompt && (
                <p className="text-sm text-muted-foreground mt-2">
                  Background: {job.background_prompt}
                </p>
              )}
            </CardContent>
          </Card>

          {job.script && (
            <Card>
              <CardHeader>
                <CardTitle>Generated Script</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm whitespace-pre-wrap">{job.script}</p>
              </CardContent>
            </Card>
          )}

          {(job.estimated_cost_usd || job.actual_cost_usd) && (
            <Card>
              <CardHeader>
                <CardTitle>Cost</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2 text-sm">
                  {job.estimated_cost_usd && (
                    <div>
                      <strong>Estimated:</strong> $
                      {job.estimated_cost_usd.toFixed(2)}
                    </div>
                  )}
                  {job.actual_cost_usd && (
                    <div>
                      <strong>Actual:</strong> $
                      {job.actual_cost_usd.toFixed(2)}
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          )}

          {job.error_message && (
            <Card className="border-red-500">
              <CardHeader>
                <CardTitle className="text-red-600">Error</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-red-600">{job.error_message}</p>
              </CardContent>
            </Card>
          )}
        </div>

        <div className="space-y-6">
          {job.video_url ? (
            <VideoPlayer videoUrl={job.video_url} title={job.theme_prompt} />
          ) : (
            <Card>
              <CardContent className="pt-6 text-center text-muted-foreground">
                {job.status === "processing" || job.status === "pending" ? (
                  <div>
                    <div className="animate-spin h-12 w-12 border-4 border-primary border-t-transparent rounded-full mx-auto mb-4"></div>
                    <p>Video is being generated...</p>
                  </div>
                ) : (
                  <p>No video available</p>
                )}
              </CardContent>
            </Card>
          )}

          {job.generated_image_urls && job.generated_image_urls.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Generated Images</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-3 gap-2">
                  {job.generated_image_urls.map((url, index) => (
                    <div
                      key={index}
                      className="aspect-square bg-muted rounded-lg flex items-center justify-center"
                    >
                      <span className="text-xs text-muted-foreground">
                        Image {index + 1}
                      </span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}

