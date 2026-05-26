import io
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from app.services.converter import get_format_category, ALL_FORMATS

client = TestClient(app)


def _make_test_image(fmt: str = "PNG") -> bytes:
    img = Image.new("RGB", (10, 10), color="red")
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


class TestHealthEndpoint:
    def test_health_returns_ok(self):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}


class TestGetFormatCategory:
    def test_jpg_is_image(self):
        assert get_format_category("jpg") == "image"

    def test_mp4_is_video(self):
        assert get_format_category("mp4") == "video"

    def test_mp3_is_audio(self):
        assert get_format_category("mp3") == "audio"

    def test_pdf_is_document(self):
        assert get_format_category("pdf") == "document"

    def test_unknown_format(self):
        assert get_format_category("xyz") == "unknown"

    def test_all_formats_covered(self):
        assert len(ALL_FORMATS) > 0


class TestImageConversion:
    def test_png_to_jpg(self):
        img_bytes = _make_test_image("PNG")
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.png", img_bytes, "image/png")},
            data={"target_format": "jpg"},
        )
        assert resp.status_code == 200
        assert len(resp.content) > 0

    def test_png_to_webp(self):
        img_bytes = _make_test_image("PNG")
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.png", img_bytes, "image/png")},
            data={"target_format": "webp"},
        )
        assert resp.status_code == 200

    def test_unsupported_target_format(self):
        img_bytes = _make_test_image("PNG")
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.png", img_bytes, "image/png")},
            data={"target_format": "xyz"},
        )
        assert resp.status_code == 400
