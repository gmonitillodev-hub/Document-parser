"""One parser class per file format."""

import csv
import io
import re
from pathlib import Path

from .document import Document
from .errors import CorruptedFileError, EmptyDocumentError, UnsupportedFormatError


def find_date(text: str) -> str | None:
    """Return the first date found (YYYY-MM-DD or DD/MM/YYYY) as YYYY-MM-DD, else None."""
    iso = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text)
    if iso:
        return iso.group(0)
    european = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", text)
    if european:
        day, month, year = european.groups()
        return f"{year}-{int(month):02d}-{int(day):02d}"
    return None


class Parser:
    """Base parser: subclasses only implement extract()."""
    format = ""

    def read_text(self, path: Path) -> str:
        """Read the file as UTF-8 text; unreadable, binary or undecodable files are corrupted."""
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as error:
            raise CorruptedFileError(f"cannot read file: {error}") from error
        if "\x00" in text:
            raise CorruptedFileError("binary data found")
        return text

    def parse(self, path: Path) -> Document:
        """Turn a file into a Document."""
        text = self.read_text(path)
        if not text.strip():
            raise EmptyDocumentError("file is empty")
        title, body = self.extract(text)
        content = " ".join(body.split())
        if not content:
            raise EmptyDocumentError("no content")
        return Document(
            path=str(path),
            format=self.format,
            title=title or path.stem.replace("_", " ").title(),
            date=find_date(text[:1000]),
            word_count=len(content.split()),
            excerpt=content[:150] + ("..." if len(content) > 150 else ""),
            content=content,
        )

    def extract(self, text: str) -> tuple[str, str]:
        """Return (title, body) from raw text."""
        raise NotImplementedError


class TxtParser(Parser):
    """Plain text: title = first non-empty line."""
    format = "txt"

    def extract(self, text):
        first_line = next(line for line in text.splitlines() if line.strip())
        return first_line.strip()[:100], text


class MarkdownParser(Parser):
    """Markdown: title = first heading; markup symbols are removed."""
    format = "md"

    def extract(self, text):
        heading = re.search(r"^#{1,6}\s+(.+)$", text, re.MULTILINE)
        body = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
        body = re.sub(r"[*_`>|]", " ", body)
        return (heading.group(1).strip() if heading else ""), body


class CsvParser(Parser):
    """CSV (comma separated): each row becomes 'column: value' pairs."""
    format = "csv"

    def extract(self, text):
        try:
            rows = [row for row in csv.reader(io.StringIO(text), strict=True) if any(row)]
        except csv.Error as error:
            raise CorruptedFileError(f"malformed CSV: {error}") from error
        if len(rows) < 2:
            raise EmptyDocumentError("CSV has no data rows")
        header, data = rows[0], rows[1:]
        lines = [" ".join(f"{h}: {v}" for h, v in zip(header, row)) for row in data]
        return "", "Columns: " + ", ".join(header) + ". " + " | ".join(lines)


# To support a new format: write the class and add it here.
PARSERS = {".txt": TxtParser(), ".md": MarkdownParser(), ".csv": CsvParser()}


def parse_file(path: Path) -> Document:
    """Pick the right parser from the file extension and parse the file."""
    parser = PARSERS.get(path.suffix.lower())
    if parser is None:
        raise UnsupportedFormatError(f"extension '{path.suffix}' not supported")
    return parser.parse(path)
