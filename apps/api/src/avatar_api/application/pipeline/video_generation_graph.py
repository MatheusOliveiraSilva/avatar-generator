"""LangGraph pipeline for video generation."""

import os
from typing import Any, TypedDict

import structlog
from langgraph.graph import END, StateGraph

from avatar_api.application.interfaces.image_provider import ImageGenerationProvider
from avatar_api.application.interfaces.script_provider import ScriptGenerationProvider
from avatar_api.application.interfaces.storage import StorageProvider
from avatar_api.application.interfaces.video_provider import VideoGenerationProvider
from avatar_api.domain.entities.agent import Agent
from avatar_api.infrastructure.providers.gemini_image_provider import GeminiImageProvider
from avatar_api.infrastructure.providers.gemini_script_provider import GeminiScriptProvider
from avatar_api.infrastructure.providers.veo_video_provider import VeoVideoProviderStub
from avatar_api.infrastructure.pubsub.progress_publisher import ProgressPublisher
from avatar_api.infrastructure.storage import MinIOStorageProvider

logger = structlog.get_logger(__name__)


class VideoGenerationState(TypedDict):
    """State for video generation pipeline."""

    job_id: str
    agent: Agent
    theme: str
    background: str
    script: str | None
    reference_images: list[str]
    video_url: str | None
    current_step: str
    error: str | None
    progress_publisher: ProgressPublisher | None


class VideoGenerationPipeline:
    """Pipeline for orchestrating video generation with LangGraph."""

    def __init__(
        self,
        script_provider: ScriptGenerationProvider | None = None,
        image_provider: ImageGenerationProvider | None = None,
        video_provider: VideoGenerationProvider | None = None,
        storage: StorageProvider | None = None,
    ):
        """
        Initialize video generation pipeline.

        Args:
            script_provider: Provider for script generation (defaults to Gemini)
            image_provider: Provider for image generation (defaults to Gemini)
            video_provider: Provider for video generation (defaults to Veo stub)
            storage: Storage provider (defaults to MinIO)
        """
        self.script_provider = script_provider or GeminiScriptProvider()
        self.image_provider = image_provider or GeminiImageProvider()
        self.video_provider = video_provider or VeoVideoProviderStub()
        self.storage = storage or MinIOStorageProvider()

        # Build the graph
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow.

        Returns:
            Compiled StateGraph
        """
        workflow = StateGraph(VideoGenerationState)

        # Add nodes
        workflow.add_node("generate_script", self._generate_script_node)
        workflow.add_node("check_images", self._check_images_node)
        workflow.add_node("generate_images", self._generate_images_node)
        workflow.add_node("generate_video", self._generate_video_node)
        workflow.add_node("save_artifacts", self._save_artifacts_node)

        # Define edges
        workflow.set_entry_point("generate_script")
        workflow.add_edge("generate_script", "check_images")

        # Conditional edge: generate images only if needed
        workflow.add_conditional_edges(
            "check_images",
            lambda state: "generate_images" if not state["reference_images"] else "generate_video"
        )

        workflow.add_edge("generate_images", "generate_video")
        workflow.add_edge("generate_video", "save_artifacts")
        workflow.add_edge("save_artifacts", END)

        return workflow.compile()

    async def _generate_script_node(self, state: VideoGenerationState) -> dict[str, Any]:
        """
        Generate script using AI.

        Args:
            state: Current pipeline state

        Returns:
            Updated state with generated script
        """
        try:
            logger.info("pipeline_step_started", job_id=state["job_id"], step="generate_script")

            # Publish progress
            if state.get("progress_publisher"):
                await state["progress_publisher"].publish_progress(
                    job_id=state["job_id"],
                    step="script_generation",
                    progress=0.25,
                    message="Gerando roteiro do vídeo..."
                )

            # Generate script
            script = await self.script_provider.generate_script(
                personality=state["agent"].personality_description,
                theme=state["theme"],
                background=state["background"],
            )

            logger.info(
                "script_generated",
                job_id=state["job_id"],
                script_length=len(script)
            )

            return {
                "script": script,
                "current_step": "script_generation"
            }

        except Exception as e:
            logger.error(
                "script_generation_failed",
                job_id=state["job_id"],
                error=str(e)
            )
            return {
                "error": f"Script generation failed: {str(e)}",
                "current_step": "failed"
            }

    async def _check_images_node(self, state: VideoGenerationState) -> dict[str, Any]:
        """
        Check if reference images exist.

        Args:
            state: Current pipeline state

        Returns:
            Updated state with reference image URLs
        """
        try:
            logger.info("pipeline_step_started", job_id=state["job_id"], step="check_images")

            reference_images = []

            # Check if agent has a reference images folder
            if state["agent"].reference_images_folder:
                # Try to list images from storage or local folder
                folder_path = state["agent"].reference_images_folder

                # Check if it's a local assets folder
                if folder_path.startswith("assets/"):
                    # List local files
                    local_path = os.path.join(os.getcwd(), folder_path)
                    if os.path.exists(local_path):
                        image_files = [
                            f for f in os.listdir(local_path)
                            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
                        ]
                        reference_images = [
                            f"file://{os.path.join(local_path, f)}"
                            for f in image_files[:3]  # Limit to 3 images
                        ]
                else:
                    # Try to list from MinIO
                    try:
                        urls = await self.storage.list_objects(
                            bucket="avatar-assets",
                            prefix=folder_path
                        )
                        reference_images = urls[:3]  # Limit to 3 images
                    except Exception as e:
                        logger.warning(
                            "failed_to_list_storage_images",
                            folder=folder_path,
                            error=str(e)
                        )

            logger.info(
                "reference_images_checked",
                job_id=state["job_id"],
                count=len(reference_images)
            )

            return {
                "reference_images": reference_images,
                "current_step": "check_images"
            }

        except Exception as e:
            logger.error(
                "check_images_failed",
                job_id=state["job_id"],
                error=str(e)
            )
            # Non-fatal error, continue with no images
            return {
                "reference_images": [],
                "current_step": "check_images"
            }

    async def _generate_images_node(self, state: VideoGenerationState) -> dict[str, Any]:
        """
        Generate reference images using AI.

        Args:
            state: Current pipeline state

        Returns:
            Updated state with generated image URLs
        """
        try:
            logger.info("pipeline_step_started", job_id=state["job_id"], step="generate_images")

            # Publish progress
            if state.get("progress_publisher"):
                await state["progress_publisher"].publish_progress(
                    job_id=state["job_id"],
                    step="image_generation",
                    progress=0.50,
                    message="Gerando imagens de referência..."
                )

            # Generate images
            image_bytes_list = await self.image_provider.generate_images(
                personality=state["agent"].personality_description,
                count=3
            )

            # Upload images to storage
            image_urls = []
            for idx, image_bytes in enumerate(image_bytes_list):
                key = f"agents/{state['agent'].id}/generated/image_{idx}.png"
                url = await self.storage.upload(
                    bucket="avatar-assets",
                    key=key,
                    data=image_bytes,
                    content_type="image/png"
                )
                image_urls.append(url)

            logger.info(
                "images_generated",
                job_id=state["job_id"],
                count=len(image_urls)
            )

            return {
                "reference_images": image_urls,
                "current_step": "image_generation"
            }

        except Exception as e:
            logger.error(
                "image_generation_failed",
                job_id=state["job_id"],
                error=str(e)
            )
            # Non-fatal, continue without images
            return {
                "reference_images": [],
                "current_step": "image_generation"
            }

    async def _generate_video_node(self, state: VideoGenerationState) -> dict[str, Any]:
        """
        Generate video using AI.

        Args:
            state: Current pipeline state

        Returns:
            Updated state with video URL
        """
        try:
            logger.info("pipeline_step_started", job_id=state["job_id"], step="generate_video")

            # Publish progress
            if state.get("progress_publisher"):
                await state["progress_publisher"].publish_progress(
                    job_id=state["job_id"],
                    step="video_generation",
                    progress=0.75,
                    message="Gerando vídeo (isso pode levar alguns minutos)..."
                )

            # Generate video
            video_url = await self.video_provider.generate_video(
                script=state["script"] or "",
                background_prompt=state["background"],
                reference_images=state["reference_images"]
            )

            logger.info(
                "video_generated",
                job_id=state["job_id"],
                video_url=video_url
            )

            return {
                "video_url": video_url,
                "current_step": "video_generation"
            }

        except Exception as e:
            logger.error(
                "video_generation_failed",
                job_id=state["job_id"],
                error=str(e)
            )
            return {
                "error": f"Video generation failed: {str(e)}",
                "current_step": "failed"
            }

    async def _save_artifacts_node(self, state: VideoGenerationState) -> dict[str, Any]:
        """
        Save all generated artifacts.

        Args:
            state: Current pipeline state

        Returns:
            Updated state with completion status
        """
        try:
            logger.info("pipeline_step_started", job_id=state["job_id"], step="save_artifacts")

            # Publish progress
            if state.get("progress_publisher"):
                await state["progress_publisher"].publish_progress(
                    job_id=state["job_id"],
                    step="completed",
                    progress=1.0,
                    message="Vídeo gerado com sucesso!",
                    data={
                        "video_url": state["video_url"],
                        "script": state["script"]
                    }
                )

            logger.info(
                "pipeline_completed",
                job_id=state["job_id"],
                video_url=state["video_url"]
            )

            return {
                "current_step": "completed"
            }

        except Exception as e:
            logger.error(
                "save_artifacts_failed",
                job_id=state["job_id"],
                error=str(e)
            )
            return {
                "error": f"Failed to save artifacts: {str(e)}",
                "current_step": "failed"
            }

    async def execute(
        self,
        job_id: str,
        agent: Agent,
        theme: str,
        background: str,
        progress_publisher: ProgressPublisher | None = None,
    ) -> VideoGenerationState:
        """
        Execute the video generation pipeline.

        Args:
            job_id: ID of the job being processed
            agent: Agent entity
            theme: Theme/topic for the video
            background: Background description
            progress_publisher: Optional progress publisher for real-time updates

        Returns:
            Final pipeline state
        """
        initial_state: VideoGenerationState = {
            "job_id": job_id,
            "agent": agent,
            "theme": theme,
            "background": background,
            "script": None,
            "reference_images": [],
            "video_url": None,
            "current_step": "started",
            "error": None,
            "progress_publisher": progress_publisher,
        }

        logger.info(
            "pipeline_started",
            job_id=job_id,
            agent_id=agent.id,
            theme=theme[:50]
        )

        try:
            # Execute the graph
            final_state = await self.graph.ainvoke(initial_state)

            return final_state

        except Exception as e:
            logger.error(
                "pipeline_failed",
                job_id=job_id,
                error=str(e),
                exc_info=True
            )

            # Publish failure
            if progress_publisher:
                await progress_publisher.publish_progress(
                    job_id=job_id,
                    step="failed",
                    progress=0.0,
                    message=f"Erro: {str(e)}"
                )

            raise

