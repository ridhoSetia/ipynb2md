"""FastAPI application for converting .ipynb and .pdf files to AI-friendly Markdown."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles

from app.converter import ConvertOptions, convert_notebook_bytes
from app.image_bundle import ExtractedImage, build_zip_bytes, extract_and_link_images
from app.pdf_converter import PdfConvertOptions, convert_pdf_bytes

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB

app = FastAPI(
    title="ipynb2md",
    description="Self-hosted Jupyter Notebook (.ipynb) and PDF (.pdf) to AI-friendly Markdown converter.",
    version="2.0.0",
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def _output_filename(original_name: str | None, ext: str) -> str:
    """Derive a clean output filename (.md or .zip) from the uploaded filename."""
    stem = Path(original_name).stem if original_name else "converted"
    return f"{stem or 'converted'}.{ext}"


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    """Serve the single-page web interface."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health() -> dict[str, str]:
    """Healthcheck endpoint for Docker / homelab monitoring."""
    return {"status": "ok"}


def _is_pdf_upload(filename: str | None, raw: bytes) -> bool:
    """Detect whether an uploaded file is a PDF by extension or magic bytes."""
    if filename and Path(filename).suffix.lower() == ".pdf":
        return True
    return raw.lstrip().startswith(b"%PDF-")


async def _convert_upload(
    file: UploadFile,
    include_outputs: bool,
    include_errors: bool,
    strip_base64_images: bool,
    max_output_lines: int,
    include_metadata_header: bool,
    include_execution_count: bool,
    skip_empty_cells: bool,
    include_page_numbers: bool,
    include_pdf_images: bool,
    compress_images: bool,
    skip_cover: bool,
    exclude_header_footer: bool,
    max_pages: int,
) -> tuple[str, list[ExtractedImage], dict[str, int], str]:
    """Read an uploaded .ipynb or .pdf file, convert to Markdown, and extract images."""
    raw = await file.read()
    if len(raw) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 50 MB limit.")
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    is_pdf = _is_pdf_upload(file.filename, raw)

    try:
        if is_pdf:
            pdf_options = PdfConvertOptions(
                include_metadata_header=include_metadata_header,
                include_page_numbers=include_page_numbers,
                include_images=include_pdf_images,
                compress_images=compress_images,
                skip_cover=skip_cover,
                exclude_header_footer=exclude_header_footer,
                max_pages=max(0, max_pages),
                filename=file.filename or "document.pdf",
            )
            markdown, stats = convert_pdf_bytes(raw, pdf_options)
            stats_dict = stats.to_dict()
            file_type = "pdf"
        else:
            nb_options = ConvertOptions(
                include_outputs=include_outputs,
                include_errors=include_errors,
                strip_base64_images=strip_base64_images,
                max_output_lines=max(0, max_output_lines),
                include_metadata_header=include_metadata_header,
                include_execution_count=include_execution_count,
                skip_empty_cells=skip_empty_cells,
                filename=file.filename or "notebook.ipynb",
            )
            markdown, stats = convert_notebook_bytes(raw, nb_options)
            stats_dict = stats.to_dict()
            file_type = "ipynb"

        markdown, extracted_images = extract_and_link_images(
            markdown,
            compress_images=compress_images,
        )
        stats_dict["images_extracted"] = len(extracted_images)
        stats_dict["char_count"] = len(markdown)
        stats_dict["line_count"] = markdown.count("\n")
        stats_dict["estimated_tokens"] = max(1, round(len(markdown) / 4)) if markdown else 0
        return markdown, extracted_images, stats_dict, file_type
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/convert")
async def convert_endpoint(
    file: UploadFile = File(...),
    include_outputs: bool = Form(True),
    include_errors: bool = Form(True),
    strip_base64_images: bool = Form(True),
    max_output_lines: int = Form(80),
    include_metadata_header: bool = Form(True),
    include_execution_count: bool = Form(False),
    skip_empty_cells: bool = Form(True),
    include_page_numbers: bool = Form(False),
    include_pdf_images: bool = Form(True),
    compress_images: bool = Form(True),
    skip_cover: bool = Form(True),
    exclude_header_footer: bool = Form(True),
    max_pages: int = Form(0),
) -> JSONResponse:
    """Convert an uploaded .ipynb or .pdf file and return Markdown + stats as JSON."""
    markdown, extracted_images, stats_dict, file_type = await _convert_upload(
        file,
        include_outputs,
        include_errors,
        strip_base64_images,
        max_output_lines,
        include_metadata_header,
        include_execution_count,
        skip_empty_cells,
        include_page_numbers,
        include_pdf_images,
        compress_images,
        skip_cover,
        exclude_header_footer,
        max_pages,
    )

    default_name = "document.pdf" if file_type == "pdf" else "notebook.ipynb"
    return JSONResponse(
        content={
            "filename": file.filename or default_name,
            "file_type": file_type,
            "output_filename": _output_filename(file.filename, "md"),
            "zip_filename": _output_filename(file.filename, "zip"),
            "markdown": markdown,
            "images_count": len(extracted_images),
            "stats": stats_dict,
        }
    )


@app.post("/api/convert/raw", response_class=PlainTextResponse)
async def convert_raw_endpoint(
    file: UploadFile = File(...),
    include_outputs: bool = Form(True),
    include_errors: bool = Form(True),
    strip_base64_images: bool = Form(True),
    max_output_lines: int = Form(80),
    include_metadata_header: bool = Form(True),
    include_execution_count: bool = Form(False),
    skip_empty_cells: bool = Form(True),
    include_page_numbers: bool = Form(False),
    include_pdf_images: bool = Form(True),
    compress_images: bool = Form(True),
    skip_cover: bool = Form(True),
    exclude_header_footer: bool = Form(True),
    max_pages: int = Form(0),
) -> PlainTextResponse:
    """Convert an uploaded .ipynb or .pdf file and return raw text/markdown directly."""
    markdown, _, _, _ = await _convert_upload(
        file,
        include_outputs,
        include_errors,
        strip_base64_images,
        max_output_lines,
        include_metadata_header,
        include_execution_count,
        skip_empty_cells,
        include_page_numbers,
        include_pdf_images,
        compress_images,
        skip_cover,
        exclude_header_footer,
        max_pages,
    )

    out_name = _output_filename(file.filename, "md")
    return PlainTextResponse(
        content=markdown,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{out_name}"'},
    )


@app.post("/api/convert/zip")
async def convert_zip_endpoint(
    file: UploadFile = File(...),
    include_outputs: bool = Form(True),
    include_errors: bool = Form(True),
    strip_base64_images: bool = Form(True),
    max_output_lines: int = Form(80),
    include_metadata_header: bool = Form(True),
    include_execution_count: bool = Form(False),
    skip_empty_cells: bool = Form(True),
    include_page_numbers: bool = Form(False),
    include_pdf_images: bool = Form(True),
    compress_images: bool = Form(True),
    skip_cover: bool = Form(True),
    exclude_header_footer: bool = Form(True),
    max_pages: int = Form(0),
) -> Response:
    """Convert an uploaded .ipynb or .pdf file and return a ZIP (.md + images/)."""
    markdown, extracted_images, _, _ = await _convert_upload(
        file,
        include_outputs,
        include_errors,
        strip_base64_images,
        max_output_lines,
        include_metadata_header,
        include_execution_count,
        skip_empty_cells,
        include_page_numbers,
        include_pdf_images,
        compress_images,
        skip_cover,
        exclude_header_footer,
        max_pages,
    )

    md_name = _output_filename(file.filename, "md")
    zip_name = _output_filename(file.filename, "zip")
    zip_bytes = build_zip_bytes(md_name, markdown, extracted_images)
    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{zip_name}"'},
    )
