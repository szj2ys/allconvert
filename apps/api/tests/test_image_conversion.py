import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)


def _make_test_image(fmt: str = "PNG", size: tuple = (10, 10)) -> bytes:
    img = Image.new("RGB", size, color="red")
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


class TestBatchImageConversion:
    def test_batch_png_to_jpg(self):
        files = [
            ("files", (f"test{i}.png", _make_test_image("PNG"), "image/png"))
            for i in range(3)
        ]
        resp = client.post(
            "/api/convert/batch",
            files=files,
            data={"target_format": "jpg"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["results"]) == 3
        assert len(data["errors"]) == 0
        for r in data["results"]:
            assert "filename" in r
            assert r["filename"].endswith(".jpg")

    def test_batch_rejects_too_many_files(self):
        files = [
            ("files", (f"test{i}.png", _make_test_image("PNG"), "image/png"))
            for i in range(11)
        ]
        resp = client.post(
            "/api/convert/batch",
            files=files,
            data={"target_format": "jpg"},
        )
        assert resp.status_code == 400

    def test_batch_rejects_empty_list(self):
        resp = client.post(
            "/api/convert/batch",
            files=[],
            data={"target_format": "jpg"},
        )
        assert resp.status_code == 422


class TestImageQuality:
    def test_jpg_with_quality_param(self):
        img_bytes = _make_test_image("PNG", size=(100, 100))
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.png", img_bytes, "image/png")},
            data={"target_format": "jpg", "quality": "50"},
        )
        assert resp.status_code == 200
        # Low quality should produce smaller file than high quality
        low_quality_size = len(resp.content)

        resp2 = client.post(
            "/api/convert/",
            files={"file": ("test.png", img_bytes, "image/png")},
            data={"target_format": "jpg", "quality": "95"},
        )
        assert resp2.status_code == 200
        high_quality_size = len(resp2.content)

        assert high_quality_size >= low_quality_size

    def test_webp_with_quality_param(self):
        img_bytes = _make_test_image("PNG", size=(100, 100))
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.png", img_bytes, "image/png")},
            data={"target_format": "webp", "quality": "80"},
        )
        assert resp.status_code == 200
        assert len(resp.content) > 0

    def test_invalid_quality_clamped(self):
        img_bytes = _make_test_image("PNG")
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.png", img_bytes, "image/png")},
            data={"target_format": "jpg", "quality": "150"},
        )
        assert resp.status_code == 200
