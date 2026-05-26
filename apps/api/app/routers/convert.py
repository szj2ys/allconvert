from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse

from app.services.converter import convert_file

router = APIRouter()

MAX_BATCH_FILES = 10


@router.post("/")
async def convert(
    file: UploadFile = File(...),
    target_format: str = Form(...),
    quality: int | None = Form(None),
    resolution: str | None = Form(None),
    bitrate: str | None = Form(None),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    try:
        result = await convert_file(
            file, target_format, quality=quality, resolution=resolution, bitrate=bitrate
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return FileResponse(
        path=result.output_path,
        filename=result.output_filename,
        media_type="application/octet-stream",
    )


@router.post("/batch")
async def convert_batch(
    files: list[UploadFile] = File(...),
    target_format: str = Form(...),
    quality: int | None = Form(None),
    resolution: str | None = Form(None),
    bitrate: str | None = Form(None),
):
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    if len(files) > MAX_BATCH_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Too many files. Maximum is {MAX_BATCH_FILES}",
        )

    results = []
    errors = []
    for i, file in enumerate(files):
        try:
            result = await convert_file(
                file, target_format, quality=quality, resolution=resolution, bitrate=bitrate
            )
            results.append({
                "filename": result.output_filename,
                "path": result.output_path,
                "index": i,
            })
        except ValueError as e:
            errors.append({"filename": file.filename, "error": str(e), "index": i})

    return {"results": results, "errors": errors}
