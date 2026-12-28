from abc import ABC, abstractmethod


class StoragePort(ABC):
    @abstractmethod
    def generate_upload_url(self, key: str, content_type: str) -> str:
        ...

    @abstractmethod
    def generate_download_url(self, key: str) -> str:
        ...

    @abstractmethod
    def resolve_readable_path(self, key: str) -> str:
        ...

    @abstractmethod
    def download(self, key: str, destination_path: str) -> None:
        ...

    @abstractmethod
    def delete(self, key: str) -> None:
        ...

    @abstractmethod
    def delete_prefix(self, prefix: str) -> None:
        ...

    @abstractmethod
    def put_object(self, key: str, file_path: str, content_type: str) -> None:
        ...
