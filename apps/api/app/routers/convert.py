from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse

from app.services.converter import convert_file

router = APIRouter()


@router.post("/")
async def convert(
    file: UploadFile = File(...),
    target_format: str = Form(...),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    try:
        result = await convert_file(file, target_format)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return FileResponse(
        path=result.output_path,
        filename=result.output_filename,
        media_type="application/octet-stream",
    )
