# AGENTS.md — allconvert

## Project Overview

Online file format conversion tool site (Convertio clone). Supports image, video, audio, and document format conversions.

## Tech Stack

- **Frontend**: Next.js 15 + TypeScript + Tailwind CSS (apps/web)
- **Backend**: FastAPI + Python 3.10+ (apps/api)
- **Conversion engines**: Pillow (images), FFmpeg (video/audio), pdf2docx (documents)
- **Package managers**: npm (frontend), uv (backend)

## Project Structure

```
allconvert/
├── apps/
│   ├── web/          # Next.js frontend (port 3000)
│   └── api/          # FastAPI backend (port 8000)
├── AGENTS.md
└── README.md
```

## Development Commands

### Frontend (apps/web)
```bash
cd apps/web
npm run dev          # Start dev server on :3000
npm run build        # Production build
npm run lint         # Run ESLint
```

### Backend (apps/api)
```bash
cd apps/api
uv run uvicorn app.main:app --reload --port 8000   # Start dev server
uv run pytest        # Run tests
```

## Conventions

- **Language**: All code in English. Comments in English.
- **Naming**: snake_case for Python, camelCase for TypeScript
- **Testing**: pytest for backend, each conversion module must have tests
- **API routes**: RESTful, prefix `/api/`
- **Error handling**: Return proper HTTP status codes with error details

## Architecture

- Backend exposes a single `/api/convert/` endpoint that accepts file + target format
- Conversion logic lives in `app/services/converter.py`, organized by media type
- Frontend handles file upload, format selection, and download
- Temporary files are cleaned up after conversion
