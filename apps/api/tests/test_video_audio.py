import subprocess
import tempfile

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.converter import VIDEO_FORMATS, AUDIO_FORMATS

client = TestClient(app)


def _make_test_video(duration: float = 0.5) -> bytes:
    """Create a minimal MP4 test video using FFmpeg."""
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", f"color=c=red:s=32x32:d={duration}",
                "-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",
                "-c:v", "libx264", "-c:a", "aac",
                "-shortest", tmp.name,
            ],
            capture_output=True,
            check=True,
        )
        with open(tmp.name, "rb") as f:
            return f.read()


def _make_test_audio(duration: float = 0.5) -> bytes:
    """Create a minimal WAV test audio using FFmpeg."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}",
                tmp.name,
            ],
            capture_output=True,
            check=True,
        )
        with open(tmp.name, "rb") as f:
            return f.read()


class TestVideoConversion:
    @pytest.fixture(autouse=True)
    def check_ffmpeg(self):
        import shutil
        if not shutil.which("ffmpeg"):
            pytest.skip("ffmpeg not installed")

    def test_mp4_to_webm(self):
        video = _make_test_video()
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.mp4", video, "video/mp4")},
            data={"target_format": "webm"},
        )
        assert resp.status_code == 200
        assert len(resp.content) > 0

    def test_mp4_with_resolution(self):
        video = _make_test_video()
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.mp4", video, "video/mp4")},
            data={"target_format": "mp4", "resolution": "480p"},
        )
        assert resp.status_code == 200
        assert len(resp.content) > 0

    def test_invalid_resolution_ignored(self):
        video = _make_test_video()
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.mp4", video, "video/mp4")},
            data={"target_format": "mp4", "resolution": "invalid"},
        )
        assert resp.status_code == 200

    def test_all_video_formats_covered(self):
        expected = {"mp4", "mov", "avi", "mkv", "webm", "flv", "wmv"}
        assert expected == VIDEO_FORMATS


class TestAudioConversion:
    @pytest.fixture(autouse=True)
    def check_ffmpeg(self):
        import shutil
        if not shutil.which("ffmpeg"):
            pytest.skip("ffmpeg not installed")

    def test_wav_to_mp3(self):
        audio = _make_test_audio()
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.wav", audio, "audio/wav")},
            data={"target_format": "mp3"},
        )
        assert resp.status_code == 200
        assert len(resp.content) > 0

    def test_wav_with_bitrate(self):
        audio = _make_test_audio()
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.wav", audio, "audio/wav")},
            data={"target_format": "mp3", "bitrate": "128k"},
        )
        assert resp.status_code == 200

    def test_all_audio_formats_covered(self):
        expected = {"mp3", "wav", "aac", "flac", "ogg", "wma", "m4a"}
        assert expected == AUDIO_FORMATS
