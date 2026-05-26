import os
import tempfile
import time
import uuid
from dataclasses import dataclass

ALLOWED_MIME_TYPES = {
    # Images
    "image/jpeg": {"jpg", "jpeg"},
    "image/png": {"png"},
    "image/webp": {"webp"},
    "image/heic": {"heic"},
    "image/gif": {"gif"},
    "image/bmp": {"bmp"},
    "image/tiff": {"tiff", "tif"},
    "image/svg+xml": {"svg"},
    "image/x-icon": {"ico"},
    "image/avif": {"avif"},
    # Video
    "video/mp4": {"mp4"},
    "video/quicktime": {"mov"},
    "video/x-msvideo": {"avi"},
    "video/x-matroska": {"mkv"},
    "video/webm": {"webm"},
    "video/x-flv": {"flv"},
    "video/x-ms-wmv": {"wmv"},
    # Audio
    "audio/mpeg": {"mp3"},
    "audio/wav": {"wav"},
    "audio/aac": {"aac"},
    "audio/flac": {"flac"},
    "audio/ogg": {"ogg"},
    "audio/x-ms-wma": {"wma"},
    "audio/mp4": {"m4a"},
    # Documents
    "application/pdf": {"pdf"},
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": {"docx"},
}

DEFAULT_MAX_SIZE = 100 * 1024 * 1024  # 100MB
DEFAULT_TTL = 3600  # 1 hour


class FileValidationError(Exception):
    pass


@dataclass
class StoredFile:
    file_id: str
    path: str
    original_name: str
    expires_at: float


class TempStorage:
    def __init__(
        self,
        storage_dir: str | None = None,
        max_size_bytes: int = DEFAULT_MAX_SIZE,
        ttl_seconds: int = DEFAULT_TTL,
    ):
        self.storage_dir = storage_dir or tempfile.mkdtemp(prefix="allconvert_")
        self.max_size_bytes = max_size_bytes
        self.ttl_seconds = ttl_seconds
        self._files: dict[str, StoredFile] = {}
        os.makedirs(self.storage_dir, exist_ok=True)

    def validate(self, content: bytes, filename: str, mime_type: str) -> None:
        if not content:
            raise FileValidationError("File is empty")
        if len(content) > self.max_size_bytes:
            raise FileValidationError(
                f"File size ({len(content)} bytes) exceeds maximum ({self.max_size_bytes} bytes)"
            )

        ext = os.path.splitext(filename)[1].lstrip(".").lower()
        if not ext:
            raise FileValidationError("File has no extension")

        allowed_exts = ALLOWED_MIME_TYPES.get(mime_type)
        if allowed_exts is None:
            raise FileValidationError(f"Unsupported file type: {mime_type}")
        if ext not in allowed_exts:
            raise FileValidationError(
                f"MIME type {mime_type} does not match file extension .{ext}"
            )

    def save(self, content: bytes, original_name: str) -> str:
        file_id = str(uuid.uuid4())
        ext = os.path.splitext(original_name)[1]
        path = os.path.join(self.storage_dir, f"{file_id}{ext}")
        with open(path, "wb") as f:
            f.write(content)
        self._files[file_id] = StoredFile(
            file_id=file_id,
            path=path,
            original_name=original_name,
            expires_at=time.time() + self.ttl_seconds,
        )
        return file_id

    def get_path(self, file_id: str) -> str | None:
        entry = self._files.get(file_id)
        if entry is None:
            return None
        if time.time() > entry.expires_at:
            self.delete(file_id)
            return None
        return entry.path

    def delete(self, file_id: str) -> None:
        entry = self._files.pop(file_id, None)
        if entry and os.path.exists(entry.path):
            os.unlink(entry.path)

    def cleanup_expired(self) -> int:
        now = time.time()
        expired = [fid for fid, f in self._files.items() if now > f.expires_at]
        for fid in expired:
            self.delete(fid)
        return len(expired)
