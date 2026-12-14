"""Unit tests for ipynb2md converter and optional FastAPI endpoints."""

from __future__ import annotations

import io
import json
import sys
import types
import unittest
import zipfile
from unittest.mock import patch

from app.converter import ConvertOptions, convert_notebook_bytes, convert_notebook_dict
from app.image_bundle import build_zip_bytes, extract_and_link_images
from app.pdf_converter import (
    PdfConvertOptions,
    _strip_header_footer_images,
    _strip_repeated_markdown_images,
    convert_pdf_bytes,
)

try:
    from fastapi.testclient import TestClient  # type: ignore
    from app.main import app  # type: ignore

    HAS_FASTAPI = True
except Exception:
    HAS_FASTAPI = False


def _sample_notebook() -> dict:
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"language": "python", "display_name": "Python 3"},
        },
        "cells": [
            {
                "cell_type": "markdown",
                "source": ["# Analysis Title\n", "Some intro text."],
            },
            {
                "cell_type": "code",
                "execution_count": 1,
                "source": ["import pandas as pd\n", "print('hello')"],
                "outputs": [
                    {
                        "output_type": "stream",
                        "name": "stdout",
                        "text": ["hello\n"],
                    }
                ],
            },
            {
                "cell_type": "code",
                "execution_count": 2,
                "source": [""],
                "outputs": [],
            },
        ],
    }


class TestConverter(unittest.TestCase):
    def test_basic_conversion_and_stats(self) -> None:
        raw = json.dumps(_sample_notebook()).encode("utf-8")
        md, stats = convert_notebook_bytes(raw, ConvertOptions(filename="demo.ipynb"))

        self.assertIn("# demo.ipynb", md)
        self.assertIn("Language: `python`", md)
        self.assertIn("# Analysis Title", md)
        self.assertIn("```python\nimport pandas as pd\nprint('hello')\n```", md)
        self.assertIn("**Output:**\n```text\nhello\n```", md)

        self.assertEqual(stats.total_cells, 3)
        self.assertEqual(stats.markdown_cells, 1)
        self.assertEqual(stats.code_cells, 1)
        self.assertEqual(stats.skipped_cells, 1)
        self.assertGreater(stats.estimated_tokens, 0)

    def test_strip_base64_images(self) -> None:
        nb = {
            "nbformat": 4,
            "nbformat_minor": 5,
            "metadata": {},
            "cells": [
                {
                    "cell_type": "code",
                    "execution_count": 1,
                    "source": "plt.plot([1, 2, 3])",
                    "outputs": [
                        {
                            "output_type": "display_data",
                            "data": {
                                "image/png": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJ",
                                "text/plain": ["<Figure size 640x480 with 1 Axes>"],
                            },
                        }
                    ],
                }
            ],
        }

        md_stripped, stats = convert_notebook_dict(nb, ConvertOptions(strip_base64_images=True))
        self.assertIn("[Image output omitted: `image/png`]", md_stripped)
        self.assertNotIn("iVBORw0KGgo", md_stripped)
        self.assertNotIn("<Figure size", md_stripped)
        self.assertEqual(stats.images_stripped, 1)

        md_kept, stats_kept = convert_notebook_dict(nb, ConvertOptions(strip_base64_images=False))
        self.assertIn("data:image/png;base64,iVBORw0KGgo", md_kept)
        self.assertEqual(stats_kept.images_stripped, 0)

    def test_truncate_long_output(self) -> None:
        long_lines = [f"row {i}\n" for i in range(100)]
        nb = {
            "nbformat": 4,
            "nbformat_minor": 5,
            "cells": [
                {
                    "cell_type": "code",
                    "source": "for i in range(100): print(i)",
                    "outputs": [{"output_type": "stream", "name": "stdout", "text": long_lines}],
                }
            ],
        }
        md, stats = convert_notebook_dict(nb, ConvertOptions(max_output_lines=20))
        self.assertIn("lines truncated for AI readability", md)
        self.assertEqual(stats.outputs_truncated, 1)

    def test_error_ansi_stripping_and_toggle(self) -> None:
        nb = {
            "nbformat": 4,
            "nbformat_minor": 5,
            "cells": [
                {
                    "cell_type": "code",
                    "source": "1 / 0",
                    "outputs": [
                        {
                            "output_type": "error",
                            "ename": "ZeroDivisionError",
                            "evalue": "division by zero",
                            "traceback": ["\x1b[0;31mZeroDivisionError\x1b[0m: division by zero"],
                        }
                    ],
                }
            ],
        }
        md_with_err, _ = convert_notebook_dict(nb, ConvertOptions(include_errors=True))
        self.assertIn("**Error (ZeroDivisionError):**", md_with_err)
        self.assertIn("ZeroDivisionError: division by zero", md_with_err)
        self.assertNotIn("\x1b[", md_with_err)

        md_no_err, _ = convert_notebook_dict(nb, ConvertOptions(include_errors=False))
        self.assertNotIn("ZeroDivisionError", md_no_err)

    def test_fence_collision_handled(self) -> None:
        nb = {
            "nbformat": 4,
            "nbformat_minor": 5,
            "cells": [
                {
                    "cell_type": "code",
                    "source": "s = '```python\\nprint(1)\\n```'",
                    "outputs": [],
                }
            ],
        }
        md, _ = convert_notebook_dict(nb, ConvertOptions(include_metadata_header=False))
        self.assertTrue(md.startswith("````python\n"))

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            convert_notebook_bytes(b"{not valid json")
        with self.assertRaises(ValueError):
            convert_notebook_bytes(b'{"metadata": {}}')
        with self.assertRaises(ValueError):
            convert_notebook_bytes(b"\xff\xfe")


class TestPdfConverter(unittest.TestCase):
    def test_invalid_pdf_header_raises(self) -> None:
        with self.assertRaises(ValueError):
            convert_pdf_bytes(b"not a pdf")
        with self.assertRaises(ValueError):
            convert_pdf_bytes(b"")

    def test_pdf_conversion_with_mocked_pymupdf(self) -> None:
        class FakeDoc:
            is_encrypted = False
            metadata = {"title": "Homelab Guide", "author": "Ridho"}

            def __len__(self) -> int:
                return 3

            def close(self) -> None:
                pass

        captured_calls: list[dict] = []

        def fake_to_markdown(doc, pages, page_chunks, show_progress, embed_images=False, **kwargs):
            captured_calls.append(
                {
                    "pages": pages,
                    "embed_images": embed_images,
                    "header": kwargs.get("header"),
                    "footer": kwargs.get("footer"),
                }
            )
            if page_chunks:
                return [
                    {
                        "text": f"![](data:image/png;base64,HDR)\n\nPage {p + 1} content\n\n\n\n![](data:image/png;base64,BODY{p})"
                        if embed_images
                        else f"Page {p + 1} content"
                    }
                    for p in pages
                ]
            return "# Heading\n\n\n\nParagraph text."

        fake_pymupdf = types.SimpleNamespace(open=lambda stream, filetype: FakeDoc())
        fake_pymupdf4llm = types.SimpleNamespace(to_markdown=fake_to_markdown)

        with patch.dict(sys.modules, {"pymupdf": fake_pymupdf, "pymupdf4llm": fake_pymupdf4llm}):
            md, stats = convert_pdf_bytes(
                b"%PDF-1.7\n...",
                PdfConvertOptions(
                    filename="guide.pdf",
                    include_page_numbers=True,
                    include_images=True,
                    skip_cover=True,
                    exclude_header_footer=True,
                    max_pages=2,
                ),
            )
            self.assertEqual(captured_calls[0]["pages"], [1, 2])
            self.assertFalse(captured_calls[0]["header"])
            self.assertFalse(captured_calls[0]["footer"])
            self.assertIn("# guide.pdf", md)
            self.assertIn("Pages: `2/3`", md)
            self.assertIn("Title: `Homelab Guide`", md)
            self.assertNotIn("<!-- Page 1 -->", md)
            self.assertIn("<!-- Page 2 -->", md)
            self.assertIn("<!-- Page 3 -->", md)
            self.assertNotIn("data:image/png;base64,HDR", md)
            self.assertIn("data:image/png;base64,BODY1", md)
            self.assertIn("data:image/png;base64,BODY2", md)
            self.assertNotIn("\n\n\n", md)
            self.assertEqual(stats.total_pages, 3)
            self.assertEqual(stats.pages_converted, 2)
            self.assertEqual(stats.images_embedded, 2)

    def test_strip_header_footer_images_keeps_body_images(self) -> None:
        class FakePage:
            def __init__(self) -> None:
                self.rect = types.SimpleNamespace(height=842.0)
                self.redacted_rects: list = []
                self.applied: list[tuple] = []
                self._rects = {
                    10: [types.SimpleNamespace(y0=0.0, y1=110.0)],   # header banner
                    11: [types.SimpleNamespace(y0=780.0, y1=830.0)], # footer logo
                    12: [types.SimpleNamespace(y0=250.0, y1=500.0)], # body diagram
                }

            def get_images(self, full: bool = True) -> list[tuple[int]]:
                return [(10,), (11,), (12,)]

            def get_image_rects(self, xref: int) -> list:
                return self._rects.get(xref, [])

            def add_redact_annot(self, rect, fill: bool = False) -> None:
                self.redacted_rects.append(rect)

            def apply_redactions(self, images: int = 0, graphics: int = 0, text: int = 0) -> None:
                self.applied.append((images, graphics, text))

        pages = [FakePage(), FakePage()]
        _strip_header_footer_images(pages, [0, 1])
        self.assertEqual(len(pages[0].redacted_rects), 2)
        self.assertEqual(pages[0].applied, [(2, 0, 0)])
        self.assertEqual(len(pages[1].redacted_rects), 2)

    def test_strip_repeated_markdown_images(self) -> None:
        p1 = "![](data:image/png;base64,HEADER)\n\n# Page 2\n\n![](data:image/png;base64,BODY1)"
        p2 = "![](data:image/png;base64,HEADER)\n\n# Page 3\n\n![](data:image/png;base64,BODY2)"
        cleaned = _strip_repeated_markdown_images([p1, p2])
        self.assertNotIn("HEADER", cleaned[0])
        self.assertNotIn("HEADER", cleaned[1])
        self.assertIn("BODY1", cleaned[0])
        self.assertIn("BODY2", cleaned[1])


class TestImageBundle(unittest.TestCase):
    def test_extract_and_link_images_sequential_and_zip(self) -> None:
        md = (
            "# Title\n\n"
            "![](data:image/png;base64,aGVsbG8=)\n\n"
            "Some text\n\n"
            "![](data:image/jpeg;base64,d29ybGQ=)"
        )
        updated_md, images = extract_and_link_images(md, compress_images=False)

        self.assertEqual(len(images), 2)
        self.assertEqual(images[0].filename, "images/img1.png")
        self.assertEqual(images[0].raw_bytes, b"hello")
        self.assertEqual(images[1].filename, "images/img2.jpg")
        self.assertEqual(images[1].raw_bytes, b"world")

        self.assertIn("![img1](images/img1.png)", updated_md)
        self.assertIn("![img2](images/img2.jpg)", updated_md)
        self.assertNotIn("data:image/", updated_md)

        zip_bytes = build_zip_bytes("guide.md", updated_md, images)
        with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
            names = zf.namelist()
            self.assertIn("guide.md", names)
            self.assertIn("images/img1.png", names)
            self.assertIn("images/img2.jpg", names)
            self.assertEqual(zf.read("images/img1.png"), b"hello")
            self.assertEqual(zf.read("guide.md").decode("utf-8"), updated_md)


@unittest.skipUnless(HAS_FASTAPI, "fastapi/httpx not installed in current environment")
class TestFastAPIEndpoints(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_and_convert(self) -> None:
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json(), {"status": "ok"})

        payload = json.dumps(_sample_notebook()).encode("utf-8")
        res = self.client.post(
            "/api/convert",
            files={"file": ("sample.ipynb", payload, "application/json")},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["output_filename"], "sample.md")
        self.assertIn("# sample.ipynb", body["markdown"])

        raw_res = self.client.post(
            "/api/convert/raw",
            files={"file": ("sample.ipynb", payload, "application/json")},
        )
        self.assertEqual(raw_res.status_code, 200)
        self.assertIn("# sample.ipynb", raw_res.text)


if __name__ == "__main__":
    unittest.main()
