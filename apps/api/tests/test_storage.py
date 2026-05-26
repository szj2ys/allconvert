import os
import tempfile
import time

import pytest

from app.services.storage import TempStorage, FileValidationError


class TestFileValidation:
    def test_reject_oversized_file(self):
        storage = TempStorage(max_size_bytes=100)
        with pytest.raises(FileValidationError, match="exceeds maximum"):
            storage.validate(b"x" * 101, "test.png", "image/png")

    def test_accept_valid_png(self):
        storage = TempStorage()
        # Minimal PNG header
        png_header = b"\x89PNG\r\n\x1a\n"
        storage.validate(png_header + b"\x00" * 10, "test.png", "image/png")

    def test_reject_mime_mismatch(self):
        storage = TempStorage()
        with pytest.raises(FileValidationError, match="MIME type"):
            storage.validate(b"\x89PNG", "test.png", "application/pdf")

    def test_reject_unknown_extension(self):
        storage = TempStorage()
        with pytest.raises(FileValidationError, match="Unsupported file type"):
            storage.validate(b"data", "test.xyz", "application/octet-stream")

    def test_reject_empty_file(self):
        storage = TempStorage()
        with pytest.raises(FileValidationError, match="empty"):
            storage.validate(b"", "test.png", "image/png")


class TestTempStorage:
    def test_save_and_retrieve(self, tmp_path):
        storage = TempStorage(storage_dir=str(tmp_path), ttl_seconds=3600)
        content = b"hello world"
        file_id = storage.save(content, "test.txt")
        retrieved = storage.get_path(file_id)
        assert os.path.exists(retrieved)
        with open(retrieved, "rb") as f:
            assert f.read() == content

    def test_expired_file_removed(self, tmp_path):
        storage = TempStorage(storage_dir=str(tmp_path), ttl_seconds=0)
        file_id = storage.save(b"data", "test.txt")
        time.sleep(0.1)
        storage.cleanup_expired()
        assert storage.get_path(file_id) is None

    def test_delete_file(self, tmp_path):
        storage = TempStorage(storage_dir=str(tmp_path), ttl_seconds=3600)
        file_id = storage.save(b"data", "test.txt")
        path = storage.get_path(file_id)
        assert os.path.exists(path)
        storage.delete(file_id)
        assert not os.path.exists(path)
        assert storage.get_path(file_id) is None

    def test_cleanup_removes_only_expired(self, tmp_path):
        storage = TempStorage(storage_dir=str(tmp_path), ttl_seconds=3600)
        fid1 = storage.save(b"a", "a.txt")
        # Manually expire fid1
        storage._files[fid1].expires_at = time.time() - 1
        fid2 = storage.save(b"b", "b.txt")

        storage.cleanup_expired()
        assert storage.get_path(fid1) is None
        assert storage.get_path(fid2) is not None
