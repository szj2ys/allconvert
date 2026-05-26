import os
import tempfile
from dataclasses import dataclass

from fastapi import UploadFile

IMAGE_FORMATS = {"jpg", "jpeg", "png", "webp", "heic", "gif", "bmp", "tiff", "svg", "ico", "avif"}
VIDEO_FORMATS = {"mp4", "mov", "avi", "mkv", "webm", "flv", "wmv"}
AUDIO_FORMATS = {"mp3", "wav", "aac", "flac", "ogg", "wma", "m4a"}
DOCUMENT_FORMATS = {"docx", "doc", "pdf"}

ALL_FORMATS = IMAGE_FORMATS | VIDEO_FORMATS | AUDIO_FORMATS | DOCUMENT_FORMATS


@dataclass
class ConversionResult:
    output_path: str
    output_filename: str


def get_format_category(fmt: str) -> str:
    fmt = fmt.lower().lstrip(".")
    if fmt in IMAGE_FORMATS:
        return "image"
    if fmt in VIDEO_FORMATS:
        return "video"
    if fmt in AUDIO_FORMATS:
        return "audio"
    if fmt in DOCUMENT_FORMATS:
        return "document"
    return "unknown"


async def convert_file(
    file: UploadFile,
    target_format: str,
    quality: int | None = None,
) -> ConversionResult:
    target_format = target_format.lower().lstrip(".")
    if target_format not in ALL_FORMATS:
        raise ValueError(f"Unsupported target format: {target_format}")

    source_ext = os.path.splitext(file.filename or "")[1].lstrip(".")
    category = get_format_category(source_ext)

    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{source_ext}") as tmp:
        content = await file.read()
        tmp.write(content)
        input_path = tmp.name

    output_path = tempfile.mktemp(suffix=f".{target_format}")

    try:
        if category == "image":
            _convert_image(input_path, output_path, target_format, quality)
        elif category == "video":
            _convert_video(input_path, output_path, target_format)
        elif category == "audio":
            _convert_audio(input_path, output_path, target_format)
        elif category == "document":
            _convert_document(input_path, output_path, target_format)
        else:
            raise ValueError(f"Unsupported source format: {source_ext}")
    finally:
        os.unlink(input_path)

    output_filename = os.path.splitext(file.filename or "converted")[0] + f".{target_format}"
    return ConversionResult(output_path=output_path, output_filename=output_filename)


def _convert_image(input_path: str, output_path: str, target_format: str, quality: int | None = None):
    from PIL import Image

    img = Image.open(input_path)
    save_format = target_format.upper()
    if save_format == "JPG":
        save_format = "JPEG"
    if save_format in ("JPEG", "WEBP"):
        img = img.convert("RGB")

    kwargs: dict = {}
    if quality is not None:
        quality = max(1, min(100, quality))
        kwargs["quality"] = quality

    img.save(output_path, format=save_format, **kwargs)


def _convert_video(input_path: str, output_path: str, target_format: str):
    import subprocess

    cmd = ["ffmpeg", "-i", input_path, "-y", output_path]
    subprocess.run(cmd, check=True, capture_output=True)


def _convert_audio(input_path: str, output_path: str, target_format: str):
    import subprocess

    cmd = ["ffmpeg", "-i", input_path, "-y", output_path]
    subprocess.run(cmd, check=True, capture_output=True)


def _convert_document(input_path: str, output_path: str, target_format: str):
    if target_format == "docx":
        from pdf2docx import Converter

        cv = Converter(input_path)
        cv.convert(output_path)
        cv.close()
    else:
        raise ValueError(f"Unsupported document conversion: {target_format}")
