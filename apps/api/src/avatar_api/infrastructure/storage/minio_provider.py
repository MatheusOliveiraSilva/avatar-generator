"""MinIO storage provider implementation."""

from minio import Minio
from minio.error import S3Error

from avatar_api.application.interfaces.storage import StorageProvider
from avatar_api.config import get_settings


class MinIOStorageProvider(StorageProvider):
    """MinIO implementation of storage provider."""

    def __init__(self):
        """Initialize MinIO client."""
        settings = get_settings()
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
        self.default_bucket = settings.minio_bucket

    async def upload_file(
        self,
        file_data: bytes,
        bucket: str,
        object_name: str,
        content_type: str | None = None,
    ) -> str:
        """Upload file to MinIO."""
        from io import BytesIO

        # Ensure bucket exists
        if not self.client.bucket_exists(bucket):
            self.client.make_bucket(bucket)

        # Upload file
        self.client.put_object(
            bucket,
            object_name,
            BytesIO(file_data),
            length=len(file_data),
            content_type=content_type or "application/octet-stream",
        )

        return f"{bucket}/{object_name}"

    async def download_file(self, bucket: str, object_name: str) -> bytes:
        """Download file from MinIO."""
        try:
            response = self.client.get_object(bucket, object_name)
            return response.read()
        except S3Error as e:
            raise FileNotFoundError(f"File not found: {bucket}/{object_name}") from e

    async def delete_file(self, bucket: str, object_name: str) -> bool:
        """Delete file from MinIO."""
        try:
            self.client.remove_object(bucket, object_name)
            return True
        except S3Error:
            return False

    async def get_file_url(self, bucket: str, object_name: str, expiry: int = 3600) -> str:
        """Get presigned URL for file."""
        from datetime import timedelta

        return self.client.presigned_get_object(bucket, object_name, expires=timedelta(seconds=expiry))

    async def list_files(self, bucket: str, prefix: str = "") -> list[str]:
        """List files in bucket."""
        try:
            objects = self.client.list_objects(bucket, prefix=prefix, recursive=True)
            return [obj.object_name for obj in objects]
        except S3Error:
            return []

