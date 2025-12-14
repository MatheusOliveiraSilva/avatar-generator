"""MinIO storage client."""

from io import BytesIO
from uuid import uuid4

from minio import Minio
from minio.error import S3Error

from avatar_api.config import get_settings
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


class MinIOStorage:
    """MinIO storage client for managing assets."""

    def __init__(self):
        """Initialize MinIO client."""
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
        self.bucket = settings.minio_bucket
        self._ensure_bucket_exists()

    def _ensure_bucket_exists(self) -> None:
        """Ensure the bucket exists, create if not."""
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
                logger.info("minio_bucket_created", bucket=self.bucket)
        except S3Error as e:
            logger.error("minio_bucket_check_failed", error=str(e))
            raise

    async def upload_file(self, file_data: bytes, filename: str, content_type: str = "application/octet-stream") -> str:
        """
        Upload file to MinIO.

        Args:
            file_data: File content as bytes
            filename: Name of the file
            content_type: MIME type of the file

        Returns:
            str: URL of the uploaded file
        """
        try:
            object_name = f"{uuid4()}_{filename}"
            file_stream = BytesIO(file_data)
            file_size = len(file_data)

            self.client.put_object(
                self.bucket,
                object_name,
                file_stream,
                file_size,
                content_type=content_type,
            )

            # Generate URL
            url = f"http://{settings.minio_endpoint}/{self.bucket}/{object_name}"
            logger.info("file_uploaded", url=url, size=file_size)
            return url

        except S3Error as e:
            logger.error("file_upload_failed", filename=filename, error=str(e))
            raise

    async def delete_file(self, url: str) -> bool:
        """
        Delete file from MinIO.

        Args:
            url: URL of the file to delete

        Returns:
            bool: True if deleted successfully
        """
        try:
            # Extract object name from URL
            object_name = url.split(f"/{self.bucket}/")[-1]
            self.client.remove_object(self.bucket, object_name)
            logger.info("file_deleted", url=url)
            return True
        except S3Error as e:
            logger.error("file_delete_failed", url=url, error=str(e))
            return False

    def get_presigned_url(self, object_name: str, expires_seconds: int = 3600) -> str:
        """
        Generate presigned URL for temporary access.

        Args:
            object_name: Name of the object
            expires_seconds: URL expiration time in seconds

        Returns:
            str: Presigned URL
        """
        try:
            from datetime import timedelta
            url = self.client.presigned_get_object(
                self.bucket,
                object_name,
                expires=timedelta(seconds=expires_seconds)
            )
            return url
        except S3Error as e:
            logger.error("presigned_url_failed", object_name=object_name, error=str(e))
            raise

