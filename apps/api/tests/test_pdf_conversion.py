import subprocess
import tempfile

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _make_test_pdf(pages: int = 1) -> bytes:
    """Create a minimal PDF using a simple PDF structure."""
    content = b"%PDF-1.4\n"
    object_offsets = []
    objects = []

    # Catalog
    object_offsets.append(len(content))
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")

    # Pages
    page_refs = " ".join(f"{i+3} 0 R" for i in range(pages))
    object_offsets.append(len(content) + sum(len(o) for o in objects))
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{page_refs}] /Count {pages} >>\nendobj\n".encode())

    # Individual pages
    for i in range(pages):
        stream = b"BT /F1 12 Tf 100 700 Td (Test page) Tj ET"
        stream_bytes = f"stream\n".encode() + stream + b"\nendstream\n"
        obj = (
            f"{i+3} 0 obj\n"
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Contents {i+3+pages} 0 R /Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> >>\n"
            f"endobj\n"
        ).encode()
        objects.append(obj)

    # Content streams
    for i in range(pages):
        stream = b"BT /F1 12 Tf 100 700 Td (Test page) Tj ET"
        obj = f"{i+3+pages} 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream\nendobj\n"
        objects.append(obj)

    # Append objects
    for obj in objects:
        object_offsets.append(len(content))
        content += obj

    # Cross-reference table
    xref_offset = len(content)
    content += b"xref\n"
    content += f"0 {len(objects)+1}\n".encode()
    content += b"0000000000 65535 f \n"
    for offset in object_offsets:
        content += f"{offset:010d} 00000 n \n".encode()

    content += b"trailer\n"
    content += f"<< /Size {len(objects)+1} /Root 1 0 R >>\n".encode()
    content += b"startxref\n"
    content += f"{xref_offset}\n".encode()
    content += b"%%EOF\n"

    return content


class TestPdfConversion:
    def test_pdf_to_docx(self):
        pdf_bytes = _make_test_pdf(pages=1)
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.pdf", pdf_bytes, "application/pdf")},
            data={"target_format": "docx"},
        )
        assert resp.status_code == 200
        assert len(resp.content) > 0

    def test_multi_page_pdf_to_docx(self):
        pdf_bytes = _make_test_pdf(pages=3)
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.pdf", pdf_bytes, "application/pdf")},
            data={"target_format": "docx"},
        )
        assert resp.status_code == 200
        assert len(resp.content) > 0

    def test_unsupported_doc_format(self):
        pdf_bytes = _make_test_pdf()
        resp = client.post(
            "/api/convert/",
            files={"file": ("test.pdf", pdf_bytes, "application/pdf")},
            data={"target_format": "xyz"},
        )
        assert resp.status_code == 400
