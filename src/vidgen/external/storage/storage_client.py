from vidgen.core.config import get_settings
from vidgen.external.storage.adapters.local_disk_adapter import LocalDiskAdapter
from vidgen.external.storage.adapters.r2_adapter import R2Adapter
from vidgen.external.storage.storage_port import StoragePort


def _build_adapter() -> StoragePort:
    settings = get_settings()

    if settings.storage_provider == "r2":
        return R2Adapter(
            endpoint_url=settings.r2_endpoint_url,
            access_key_id=settings.r2_access_key_id,
            secret_access_key=settings.r2_secret_access_key,
            bucket_name=settings.r2_bucket_name,
        )

    return LocalDiskAdapter(base_path=settings.local_storage_path)


_adapter = _build_adapter()


def generate_upload_url(key: str, content_type: str) -> str:
    return _adapter.generate_upload_url(key, content_type)


def generate_download_url(key: str) -> str:
    return _adapter.generate_download_url(key)


def resolve_readable_path(key: str) -> str:
    return _adapter.resolve_readable_path(key)


def delete(key: str) -> None:
    _adapter.delete(key)


def put_object(key: str, file_path: str, content_type: str) -> None:
    _adapter.put_object(key, file_path, content_type)
