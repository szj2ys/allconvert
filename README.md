# allconvert

Online file format conversion tool. Supports 30+ formats across images, videos, audio, and documents.

## Quick Start

### Backend
```bash
cd apps/api
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd apps/web
npm install
npm run dev
```

Open http://localhost:3000

## Supported Formats

| Category | Formats |
|----------|---------|
| Images | JPG, PNG, WEBP, HEIC, GIF, BMP, TIFF, SVG, ICO, AVIF |
| Video | MP4, MOV, AVI, MKV, WEBM, FLV, WMV |
| Audio | MP3, WAV, AAC, FLAC, OGG, WMA, M4A |
| Documents | PDF, DOCX |
