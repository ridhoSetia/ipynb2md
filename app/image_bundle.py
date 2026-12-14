"""Extract, compress, and bundle Markdown images into sequential files + ZIP archive."""

from __future__ import annotations

import base64
import io
import re
import zipfile
from dataclasses import dataclass

DATA_URI_IMAGE_RE = re.compile(
    r"!\[([^\]]*)\]\((data:image/([a-zA-Z0-9+.-]+);base64,([A-Za-z0-9+/=\s]+))\)"
)


@dataclass
class ExtractedImage:
    """Represents a single extracted and optionally compressed image file."""

    filename: str
    raw_bytes: bytes


def _compress_raster_bytes(
    raw_bytes: bytes,
    orig_ext: str,
    max_width: int = 1024,
    quality: int = 75,
) -> tuple[bytes, str]:
    """Downscale and re-encode raster image bytes to compact JPEG using PyMuPDF."""
    if orig_ext == "svg":
        return raw_bytes, "svg"

    try:
        import pymupdf  # type: ignore

        pix = pymupdf.Pixmap(raw_bytes)
        if getattr(pix, "alpha", 0):
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        if pix.width > max_width and pix.width > 0:
            scale = max_width / float(pix.width)
            new_h = max(1, int(pix.height * scale))
            pix = pymupdf.Pixmap(pix, max_width, new_h, 0)
        jpeg_bytes = pix.tobytes("jpeg", jpg_quality=quality)
        if len(jpeg_bytes) <= len(raw_bytes) or pix.width <= max_width:
            return jpeg_bytes, "jpg"
    except Exception:
        pass

    return raw_bytes, orig_ext


def _mime_to_ext(mime_sub: str) -> str:
    sub = mime_sub.lower().strip()
    if sub in ("jpeg", "jpg"):
        return "jpg"
    if sub == "svg+xml":
        return "svg"
    if sub in ("png", "webp", "gif"):
        return sub
    return "png"


def extract_and_link_images(
    markdown: str,
    compress_images: bool = True,
    max_width: int = 1024,
    quality: int = 75,
) -> tuple[str, list[ExtractedImage]]:
    """Replace base64 data:image URIs with sequential relative links (images/gambar 1.jpg, ...)."""
    matches = list(DATA_URI_IMAGE_RE.finditer(markdown))
    if not matches:
        return markdown, []

    extracted: list[ExtractedImage] = []
    out_parts: list[str] = []
    last_idx = 0

    for idx, match in enumerate(matches, start=1):
        mime_sub = match.group(3)
        b64_payload = match.group(4).strip()
        try:
            raw_bytes = base64.b64decode(b64_payload)
        except Exception:
            out_parts.append(markdown[last_idx : match.end()])
            last_idx = match.end()
            continue

        orig_ext = _mime_to_ext(mime_sub)
        if compress_images:
            final_bytes, final_ext = _compress_raster_bytes(
                raw_bytes, orig_ext, max_width=max_width, quality=quality
            )
        else:
            final_bytes, final_ext = raw_bytes, orig_ext

        rel_path = f"images/img{idx}.{final_ext}"
        extracted.append(ExtractedImage(filename=rel_path, raw_bytes=final_bytes))

        out_parts.append(markdown[last_idx : match.start()])
        out_parts.append(f"![img{idx}]({rel_path})")
        last_idx = match.end()

    out_parts.append(markdown[last_idx:])
    return "".join(out_parts), extracted


def build_zip_bytes(
    md_filename: str,
    markdown: str,
    images: list[ExtractedImage],
) -> bytes:
    """Package the Markdown file and extracted images folder into an in-memory ZIP."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(md_filename, markdown.encode("utf-8"))
        for img in images:
            zf.writestr(img.filename, img.raw_bytes)
    return buf.getvalue()
