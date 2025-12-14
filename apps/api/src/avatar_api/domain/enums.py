"""Domain enums."""

from enum import Enum


class JobStatus(str, Enum):
    """Job status enumeration."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobStep(str, Enum):
    """Job processing step enumeration."""

    ESTIMATE_COST = "estimate_cost"
    CHECK_BUDGET = "check_budget"
    GENERATE_SCRIPT = "generate_script"
    GENERATE_IMAGES = "generate_images"
    GENERATE_VIDEO = "generate_video"
    STORE_ARTIFACTS = "store_artifacts"
    UPDATE_JOB = "update_job"


class VoiceProvider(str, Enum):
    """Voice provider enumeration."""

    ELEVENLABS = "elevenlabs"
    OPENAI = "openai"
    GOOGLE = "google"
    STUB = "stub"  # For MVP without TTS

