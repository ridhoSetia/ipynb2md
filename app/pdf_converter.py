"""Convert PDF files into AI-friendly Markdown."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

EXCESS_NEWLINES_RE = re.compile(r"\n{3,}")
MD_IMAGE_LINE_RE = re.compile(r"^\s*!\[[^\]]*\]\((data:image/[^)]+)\)\s*$")


@dataclass
class PdfConvertOptions:
    """Configuration options for AI-optimized PDF conversion."""

    include_metadata_header: bool = True
    include_page_numbers: bool = False
    include_images: bool = True
    compress_images: bool = True
    skip_cover: bool = True
    exclude_header_footer: bool = True
    max_pages: int = 0  # 0 = all pages
    filename: str = ""


@dataclass
class PdfConvertStats:
    """Summary statistics for a converted PDF."""

    total_pages: int = 0
    pages_converted: int = 0
    images_embedded: int = 0
    char_count: int = 0
    line_count: int = 0
    estimated_tokens: int = 0

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


def _normalize_markdown(text: str) -> str:
    """Collapse excessive blank lines and trailing whitespace."""
    cleaned_lines = [line.rstrip() for line in text.splitlines()]
    joined = "\n".join(cleaned_lines).strip()
    return EXCESS_NEWLINES_RE.sub("\n\n", joined)


def _strip_header_footer_images(doc: object, page_indices: list[int]) -> None:
    """Remove images located in header/footer regions or repeated across page margins."""
    if not page_indices or not hasattr(doc, "__getitem__"):
        return

    # Count on how many pages each image xref appears (to catch repeating banners/logos)
    xref_pages: dict[int, int] = {}
    for p_idx in page_indices:
        page = doc[p_idx]  # type: ignore[index]
        if not hasattr(page, "get_images"):
            return
        seen_on_page: set[int] = set()
        for img in page.get_images(full=True):
            xref = img[0]
            if xref not in seen_on_page:
                seen_on_page.add(xref)
                xref_pages[xref] = xref_pages.get(xref, 0) + 1

    multi_page = len(page_indices) >= 2
    for p_idx in page_indices:
        page = doc[p_idx]  # type: ignore[index]
        page_height = float(getattr(getattr(page, "rect", None), "height", 0) or 0)
        if page_height <= 0 or not hasattr(page, "get_image_rects") or not hasattr(page, "add_redact_annot"):
            continue

        redacted = False
        for img in page.get_images(full=True):
            xref = img[0]
            rects = page.get_image_rects(xref)
            if not rects:
                continue

            is_repeated = multi_page and xref_pages.get(xref, 0) >= 2
            in_header_or_footer = all(
                (r.y0 < page_height * 0.15 and r.y1 <= page_height * 0.22)
                or (r.y0 >= page_height * 0.85)
                for r in rects
            )
            repeated_in_margin = is_repeated and all(
                (r.y0 < page_height * 0.18 and r.y1 <= page_height * 0.25)
                or (r.y0 >= page_height * 0.82)
                for r in rects
            )
            if in_header_or_footer or repeated_in_margin:
                for r in rects:
                    try:
                        page.add_redact_annot(r, fill=False)
                        redacted = True
                    except Exception:
                        pass

        if redacted and hasattr(page, "apply_redactions"):
            try:
                # images=2 (PDF_REDACT_IMAGE_REMOVE), graphics=0, text=0
                page.apply_redactions(images=2, graphics=0, text=0)
            except TypeError:
                try:
                    page.apply_redactions(images=2)
                except Exception:
                    pass
            except Exception:
                pass


def _strip_repeated_markdown_images(page_texts: list[str]) -> list[str]:
    """Remove data:image/... Markdown lines that repeat across 2+ pages (headers/footers)."""
    if len(page_texts) < 2:
        return page_texts

    uri_pages: dict[str, int] = {}
    for text in page_texts:
        seen_in_page: set[str] = set()
        for line in text.splitlines():
            match = MD_IMAGE_LINE_RE.match(line)
            if match:
                uri = match.group(1)
                if uri not in seen_in_page:
                    seen_in_page.add(uri)
                    uri_pages[uri] = uri_pages.get(uri, 0) + 1

    repeated_uris = {uri for uri, count in uri_pages.items() if count >= 2}
    if not repeated_uris:
        return page_texts

    cleaned: list[str] = []
    for text in page_texts:
        kept_lines = [
            line
            for line in text.splitlines()
            if not ((m := MD_IMAGE_LINE_RE.match(line)) and m.group(1) in repeated_uris)
        ]
        cleaned.append(_normalize_markdown("\n".join(kept_lines)))
    return cleaned


def convert_pdf_bytes(
    raw_bytes: bytes,
    options: PdfConvertOptions | None = None,
) -> tuple[str, PdfConvertStats]:
    """Parse PDF bytes and convert pages into AI-friendly Markdown."""
    if not raw_bytes or not raw_bytes.lstrip().startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file: missing %PDF- header.")

    try:
        import pymupdf  # type: ignore
        import pymupdf4llm  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "PDF conversion dependencies (pymupdf4llm) are not installed."
        ) from exc

    opts = options or PdfConvertOptions()

    try:
        doc = pymupdf.open(stream=raw_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Failed to open PDF file: {exc}") from exc

    try:
        if getattr(doc, "is_encrypted", False):
            raise ValueError("PDF is password-protected/encrypted and cannot be read.")

        total_pages = len(doc)
        if total_pages == 0:
            raise ValueError("PDF has 0 pages.")

        start_page = 1 if (opts.skip_cover and total_pages > 1) else 0
        end_page = total_pages if opts.max_pages <= 0 else min(total_pages, start_page + opts.max_pages)
        page_indices = list(range(start_page, end_page))
        pages_converted = len(page_indices)

        if opts.exclude_header_footer and opts.include_images:
            _strip_header_footer_images(doc, page_indices)

        sections: list[str] = []
        if opts.include_metadata_header:
            title = opts.filename or "PDF Document"
            meta = getattr(doc, "metadata", None) or {}
            doc_title = (meta.get("title") or "").strip()
            author = (meta.get("author") or "").strip()
            meta_parts = [f"Pages: `{pages_converted}/{total_pages}`"]
            if doc_title:
                meta_parts.append(f"Title: `{doc_title}`")
            if author:
                meta_parts.append(f"Author: `{author}`")
            sections.append(f"# {title}\n\n> **PDF Context** | " + " | ".join(meta_parts))

        to_md_kwargs: dict[str, object] = {
            "pages": page_indices,
            "show_progress": False,
            "embed_images": opts.include_images,
            "header": not opts.exclude_header_footer,
            "footer": not opts.exclude_header_footer,
        }
        if opts.include_images:
            if opts.compress_images:
                to_md_kwargs["image_format"] = "jpg"
                to_md_kwargs["dpi"] = 96
            else:
                to_md_kwargs["image_format"] = "png"

        use_chunks = opts.include_page_numbers or (opts.exclude_header_footer and opts.include_images and pages_converted >= 2)
        if use_chunks:
            chunks = pymupdf4llm.to_markdown(
                doc,
                page_chunks=True,
                **to_md_kwargs,
            )
            page_texts = [
                _normalize_markdown(chunk.get("text", "") if isinstance(chunk, dict) else str(chunk))
                for chunk in chunks
            ]
            if opts.exclude_header_footer and opts.include_images and pages_converted >= 2:
                page_texts = _strip_repeated_markdown_images(page_texts)

            for page_idx, page_md in zip(page_indices, page_texts):
                if not page_md:
                    continue
                if opts.include_page_numbers:
                    sections.append(f"<!-- Page {page_idx + 1} -->\n\n{page_md}")
                else:
                    sections.append(page_md)
        else:
            raw_md = pymupdf4llm.to_markdown(
                doc,
                page_chunks=False,
                **to_md_kwargs,
            )
            normalized = _normalize_markdown(str(raw_md))
            if normalized:
                sections.append(normalized)
    finally:
        doc.close()

    markdown = "\n\n".join(sections).strip() + "\n" if sections else ""
    images_embedded = markdown.count("data:image/") if opts.include_images else 0
    stats = PdfConvertStats(
        total_pages=total_pages,
        pages_converted=pages_converted,
        images_embedded=images_embedded,
        char_count=len(markdown),
        line_count=markdown.count("\n"),
        estimated_tokens=max(1, round(len(markdown) / 4)) if markdown else 0,
    )
    return markdown, stats
