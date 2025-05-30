import os
from typing import Union, Optional
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from one directory above this script
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path)

from b2sdk.v2 import B2Api, InMemoryAccountInfo
from b2sdk.v2.exception import FileNotPresent, NonExistentBucket

class B2Downloader:
    """
    Simple Backblaze B2 downloader that connects to a bucket
    and provides a method to download a file by its name.
    """

    def __init__(
        self,
        key_id: Optional[str] = None,
        app_key: Optional[str] = None,
        bucket_name: Optional[str] = None
    ):
        # Load credentials and bucket name from parameters or environment
        self.key_id = key_id or os.getenv("B2_KEY_ID")
        self.app_key = app_key or os.getenv("B2_APPLICATION_KEY")
        self.bucket_name = bucket_name or os.getenv("B2_BUCKET_NAME")

        if not all([self.key_id, self.app_key, self.bucket_name]):
            raise ValueError(
                "Environment variables B2_KEY_ID, B2_APPLICATION_KEY, and B2_BUCKET_NAME must be set."
            )

        # Initialize B2 API and authorize account
        account_info = InMemoryAccountInfo()
        self.api = B2Api(account_info)
        self.api.authorize_account("production", self.key_id, self.app_key)

        # Retrieve the specified bucket
        try:
            self.bucket = self.api.get_bucket_by_name(self.bucket_name)
            print(f"[B2Downloader] Connected to bucket: {self.bucket_name}")
        except NonExistentBucket:
            raise ValueError(f"Bucket '{self.bucket_name}' does not exist")

    def download_file(self, file_name: str, dest_path: Union[str, Path]) -> None:
        """
        Download a file from the B2 bucket and save it to a local path.
        
        Parameters:
        - file_name: the name of the file in the B2 bucket
        - dest_path: local filesystem path where the file will be saved
        """
        try:
            download_version = self.bucket.download_file_by_name(file_name)
            with open(dest_path, "wb") as local_file:
                download_version.save(local_file)
            print(f"[B2Downloader] Successfully downloaded '{file_name}' to '{dest_path}'")
        except FileNotPresent:
            print(f"[B2Downloader] File not found in bucket: {file_name}")
        except Exception as e:
            print(f"[B2Downloader] Error downloading '{file_name}': {e}")