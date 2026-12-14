"""Convert Jupyter Notebook (.ipynb) JSON into AI-friendly Markdown."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from typing import Any

ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


@dataclass
class ConvertOptions:
    """Configuration options for AI-optimized notebook conversion."""

    include_outputs: bool = True
    include_errors: bool = True
    strip_base64_images: bool = True
    max_output_lines: int = 80
    include_metadata_header: bool = True
    include_execution_count: bool = False
    skip_empty_cells: bool = True
    filename: str = ""


@dataclass
class ConvertStats:
    """Summary statistics for a converted notebook."""

    total_cells: int = 0
    code_cells: int = 0
    markdown_cells: int = 0
    raw_cells: int = 0
    skipped_cells: int = 0
    images_stripped: int = 0
    outputs_truncated: int = 0
    char_count: int = 0
    line_count: int = 0
    estimated_tokens: int = 0

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


def _join_lines(value: str | list[str] | None) -> str:
    """Normalize nbformat string-or-list-of-strings fields."""
    if value is None:
        return ""
    if isinstance(value, list):
        return "".join(str(item) for item in value)
    return str(value)


def _strip_ansi(text: str) -> str:
    """Remove terminal ANSI color/formatting escape codes."""
    return ANSI_ESCAPE_RE.sub("", text)


def _fence_for(content: str, lang: str = "") -> tuple[str, str]:
    """Return opening and closing markdown code fences that won't collide with content."""
    max_backticks = 2
    for match in re.finditer(r"`{3,}", content):
        max_backticks = max(max_backticks, len(match.group(0)))
    fence = "`" * max(3, max_backticks + 1)
    return f"{fence}{lang}", fence


def _truncate_lines(text: str, max_lines: int) -> tuple[str, bool]:
    """Truncate multi-line output to keep AI context compact."""
    if max_lines <= 0:
        return text, False
    lines = text.splitlines()
    if len(lines) <= max_lines:
        return text, False
    head_count = max(1, max_lines - 10)
    tail_count = min(5, max_lines - head_count)
    omitted = len(lines) - head_count - tail_count
    head = "\n".join(lines[:head_count])
    tail = "\n".join(lines[-tail_count:]) if tail_count > 0 else ""
    marker = f"\n... [{omitted} lines truncated for AI readability] ...\n"
    return f"{head}{marker}{tail}".rstrip("\n"), True


def _detect_language(notebook: dict[str, Any]) -> str:
    """Extract the primary notebook language from metadata."""
    metadata = notebook.get("metadata") or {}
    kernelspec = metadata.get("kernelspec") or {}
    lang_info = metadata.get("language_info") or {}
    lang = kernelspec.get("language") or lang_info.get("name") or "python"
    return str(lang).strip().lower() or "python"


def _format_output(
    output: dict[str, Any],
    options: ConvertOptions,
    stats: ConvertStats,
) -> list[str]:
    """Convert a single cell output object into Markdown blocks."""
    output_type = output.get("output_type", "")
    parts: list[str] = []

    if output_type == "stream":
        text = _strip_ansi(_join_lines(output.get("text"))).rstrip("\n")
        if text:
            text, was_truncated = _truncate_lines(text, options.max_output_lines)
            if was_truncated:
                stats.outputs_truncated += 1
            open_f, close_f = _fence_for(text, "text")
            stream_name = output.get("name", "stdout")
            label = f"Output ({stream_name})" if stream_name != "stdout" else "Output"
            parts.append(f"**{label}:**\n{open_f}\n{text}\n{close_f}")
        return parts

    if output_type == "error":
        if not options.include_errors:
            return parts
        ename = output.get("ename", "Error")
        evalue = output.get("evalue", "")
        traceback_lines = [_strip_ansi(line) for line in (output.get("traceback") or [])]
        tb_text = "\n".join(traceback_lines).strip()
        if not tb_text:
            tb_text = f"{ename}: {evalue}".strip(": ")
        tb_text, was_truncated = _truncate_lines(tb_text, options.max_output_lines)
        if was_truncated:
            stats.outputs_truncated += 1
        open_f, close_f = _fence_for(tb_text, "text")
        parts.append(f"**Error ({ename}):**\n{open_f}\n{tb_text}\n{close_f}")
        return parts

    if output_type in ("execute_result", "display_data"):
        data = output.get("data") or {}
        if not isinstance(data, dict):
            return parts

        # Handle embedded images first
        image_mimes = [
            mime for mime in ("image/png", "image/jpeg", "image/webp", "image/gif", "image/svg+xml")
            if mime in data
        ]
        for mime in image_mimes:
            if options.strip_base64_images:
                stats.images_stripped += 1
                parts.append(f"> *[Image output omitted: `{mime}`]*")
            elif mime == "image/svg+xml":
                import base64

                svg_text = _join_lines(data[mime]).strip()
                svg_b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
                parts.append(f"![Notebook output](data:image/svg+xml;base64,{svg_b64})")
            else:
                b64 = _join_lines(data[mime]).replace("\n", "").strip()
                parts.append(f"![Notebook output](data:{mime};base64,{b64})")

        # Prefer markdown, then plain text
        if "text/markdown" in data:
            md_text = _join_lines(data["text/markdown"]).strip()
            if md_text:
                md_text, was_truncated = _truncate_lines(md_text, options.max_output_lines)
                if was_truncated:
                    stats.outputs_truncated += 1
                parts.append(md_text)
        elif "text/plain" in data:
            plain = _strip_ansi(_join_lines(data["text/plain"])).rstrip("\n")
            # Skip redundant "<Figure size ...>" placeholder when an image was already handled
            is_mpl_placeholder = bool(image_mimes) and plain.startswith("<Figure ")
            if plain and not is_mpl_placeholder:
                plain, was_truncated = _truncate_lines(plain, options.max_output_lines)
                if was_truncated:
                    stats.outputs_truncated += 1
                open_f, close_f = _fence_for(plain, "text")
                parts.append(f"**Output:**\n{open_f}\n{plain}\n{close_f}")
        elif "text/html" in data and not image_mimes:
            parts.append("> *[Rich HTML output omitted for AI readability]*")

        return parts

    return parts


def convert_notebook_dict(
    notebook: dict[str, Any],
    options: ConvertOptions | None = None,
) -> tuple[str, ConvertStats]:
    """Convert a parsed .ipynb dictionary into AI-friendly Markdown and stats."""
    if not isinstance(notebook, dict) or "cells" not in notebook:
        raise ValueError("Invalid .ipynb file: missing top-level 'cells' array.")
    cells = notebook.get("cells")
    if not isinstance(cells, list):
        raise ValueError("Invalid .ipynb file: 'cells' must be a list.")

    opts = options or ConvertOptions()
    stats = ConvertStats(total_cells=len(cells))
    language = _detect_language(notebook)
    sections: list[str] = []

    if opts.include_metadata_header:
        title = opts.filename or "Jupyter Notebook"
        nbformat = notebook.get("nbformat", "?")
        nbformat_minor = notebook.get("nbformat_minor", "?")
        header_lines = [
            f"# {title}",
            "",
            f"> **Notebook Context** | Language: `{language}` | Format: `nbformat {nbformat}.{nbformat_minor}` | Total cells: `{len(cells)}`",
        ]
        sections.append("\n".join(header_lines))

    for idx, cell in enumerate(cells, start=1):
        if not isinstance(cell, dict):
            stats.skipped_cells += 1
            continue

        cell_type = cell.get("cell_type", "")
        source = _join_lines(cell.get("source")).strip("\n")
        outputs = cell.get("outputs") or []

        if opts.skip_empty_cells and not source.strip() and not (opts.include_outputs and outputs):
            stats.skipped_cells += 1
            continue

        if cell_type == "markdown":
            stats.markdown_cells += 1
            if source.strip():
                sections.append(source.rstrip())
        elif cell_type == "raw":
            stats.raw_cells += 1
            open_f, close_f = _fence_for(source, "text")
            sections.append(f"{open_f}\n{source}\n{close_f}")
        elif cell_type == "code":
            stats.code_cells += 1
            cell_parts: list[str] = []
            if opts.include_execution_count:
                exec_count = cell.get("execution_count")
                label = f"[{exec_count}]" if exec_count is not None else f"[Cell {idx}]"
                cell_parts.append(f"<!-- Code {label} -->")

            open_f, close_f = _fence_for(source, language)
            cell_parts.append(f"{open_f}\n{source}\n{close_f}")

            if opts.include_outputs and isinstance(outputs, list):
                for out in outputs:
                    if isinstance(out, dict):
                        cell_parts.extend(_format_output(out, opts, stats))

            sections.append("\n\n".join(cell_parts))
        else:
            stats.skipped_cells += 1

    markdown = "\n\n".join(sections).strip() + "\n" if sections else ""
    stats.char_count = len(markdown)
    stats.line_count = markdown.count("\n")
    stats.estimated_tokens = max(1, round(len(markdown) / 4)) if markdown else 0
    return markdown, stats


def convert_notebook_bytes(
    raw_bytes: bytes,
    options: ConvertOptions | None = None,
) -> tuple[str, ConvertStats]:
    """Decode UTF-8 .ipynb bytes, parse JSON, and convert to Markdown."""
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("File is not valid UTF-8 text.") from exc

    try:
        notebook = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in .ipynb file: {exc.msg}") from exc

    return convert_notebook_dict(notebook, options)
