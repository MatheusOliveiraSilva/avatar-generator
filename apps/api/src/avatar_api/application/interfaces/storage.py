"""Storage provider interface."""

from abc import ABC, abstractmethod


class StorageProvider(ABC):
    """Abstract storage provider for file operations."""

    @abstractmethod
    async def upload_file(
        self,
        file_data: bytes,
        bucket: str,
        object_name: str,
        content_type: str | None = None,
    ) -> str:
        """
        Upload a file to storage.
        
        Args:
            file_data: The file content as bytes
            bucket: The bucket/container name
            object_name: The object path/name in the bucket
            content_type: MIME type of the file
            
        Returns:
            The URL or path to the uploaded file
        """
        pass

    @abstractmethod
    async def download_file(self, bucket: str, object_name: str) -> bytes:
        """
        Download a file from storage.
        
        Args:
            bucket: The bucket/container name
            object_name: The object path/name in the bucket
            
        Returns:
            The file content as bytes
        """
        pass

    @abstractmethod
    async def delete_file(self, bucket: str, object_name: str) -> bool:
        """
        Delete a file from storage.
        
        Args:
            bucket: The bucket/container name
            object_name: The object path/name in the bucket
            
        Returns:
            True if deletion was successful
        """
        pass

    @abstractmethod
    async def get_file_url(self, bucket: str, object_name: str, expiry: int = 3600) -> str:
        """
        Get a presigned URL for a file.
        
        Args:
            bucket: The bucket/container name
            object_name: The object path/name in the bucket
            expiry: URL expiry time in seconds
            
        Returns:
            Presigned URL
        """
        pass

    @abstractmethod
    async def list_files(self, bucket: str, prefix: str = "") -> list[str]:
        """
        List files in a bucket with optional prefix.
        
        Args:
            bucket: The bucket/container name
            prefix: Optional prefix to filter files
            
        Returns:
            List of file paths
        """
        pass

