import boto3
from botocore.config import Config

from vidgen.external.storage.storage_port import StoragePort

UPLOAD_URL_EXPIRY_SECONDS = 600
DOWNLOAD_URL_EXPIRY_SECONDS = 3600
DELETE_BATCH_SIZE = 1000


class R2Adapter(StoragePort):
    def __init__(
        self,
        endpoint_url: str,
        access_key_id: str,
        secret_access_key: str,
        bucket_name: str,
    ) -> None:
        self._bucket_name = bucket_name
        self._client = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            region_name="auto",
            config=Config(signature_version="s3v4"),
        )

    def generate_upload_url(self, key: str, content_type: str) -> str:
        return self._client.generate_presigned_url(
            "put_object",
            Params={"Bucket": self._bucket_name, "Key": key, "ContentType": content_type},
            ExpiresIn=UPLOAD_URL_EXPIRY_SECONDS,
        )

    def generate_download_url(self, key: str) -> str:
        return self._client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self._bucket_name, "Key": key},
            ExpiresIn=DOWNLOAD_URL_EXPIRY_SECONDS,
        )

    def resolve_readable_path(self, key: str) -> str:
        return self.generate_download_url(key)

    def download(self, key: str, destination_path: str) -> None:
        self._client.download_file(self._bucket_name, key, destination_path)

    def delete(self, key: str) -> None:
        self._client.delete_object(Bucket=self._bucket_name, Key=key)

    def _delete_many(self, keys: list[str]) -> None:
        for start in range(0, len(keys), DELETE_BATCH_SIZE):
            batch = keys[start : start + DELETE_BATCH_SIZE]
            self._client.delete_objects(
                Bucket=self._bucket_name,
                Delete={"Objects": [{"Key": key} for key in batch]},
            )

    def delete_prefix(self, prefix: str) -> None:
        paginator = self._client.get_paginator("list_objects_v2")
        keys = [
            obj["Key"]
            for page in paginator.paginate(Bucket=self._bucket_name, Prefix=f"{prefix}/")
            for obj in page.get("Contents", [])
        ]
        self._delete_many(keys)

    def put_object(self, key: str, file_path: str, content_type: str) -> None:
        self._client.upload_file(
            file_path, self._bucket_name, key, ExtraArgs={"ContentType": content_type}
        )
