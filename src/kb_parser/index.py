"""The knowledge base index: documents, errors, search, statistics, JSON persistence."""

import json
from collections import Counter
from pathlib import Path

from .document import Document
from .errors import CorruptedFileError, ParsingError
from .parsers import parse_file


class KnowledgeBase:
    """Index of documents with search, filters, stats and JSON persistence."""

    def __init__(self):
        self.documents: list[Document] = []
        self.errors: list[dict] = []

    def add_folder(self, folder) -> None:
        """Parse all files in a folder; problematic files are reported and skipped."""
        for path in sorted(Path(folder).rglob("*")):
            if not path.is_file():
                continue
            try:
                self.documents.append(parse_file(path))
            except ParsingError as error:
                self.errors.append({"file": path.name, "reason": error.reason, "detail": str(error)})
                print(f"[SKIPPED] {path.name}: {error.reason} ({error})")

    def list_documents(self) -> list[Document]:
        """All documents, sorted by title."""
        return sorted(self.documents, key=lambda d: d.title.lower())

    def search(self, keyword: str) -> list[Document]:
        """Documents whose title or content contains the keyword (case-insensitive)."""
        keyword = keyword.lower()
        return [d for d in self.documents if keyword in d.title.lower() or keyword in d.content.lower()]

    def filter_by_format(self, fmt: str) -> list[Document]:
        """Documents of the given format, e.g. 'md'."""
        return [d for d in self.documents if d.format == fmt.lstrip(".").lower()]

    def stats(self, top: int = 3) -> dict:
        """Summary of the archive."""
        words = [d.word_count for d in self.documents]
        longest = sorted(self.documents, key=lambda d: d.word_count, reverse=True)[:top]
        return {
            "documents": len(self.documents),
            "by_format": dict(Counter(d.format for d in self.documents)),
            "total_words": sum(words),
            "average_words": round(sum(words) / len(words), 1) if words else 0,
            "longest": [(d.title, d.word_count) for d in longest],
            "skipped": len(self.errors),
            "skipped_by_reason": dict(Counter(e["reason"] for e in self.errors)),
        }

    def report(self) -> str:
        """Final summary: processed vs skipped files."""
        lines = [f"Processed: {len(self.documents)}", f"Skipped:   {len(self.errors)}"]
        lines += [f"  - {e['file']}: {e['reason']}" for e in self.errors]
        return "\n".join(lines)

    def save(self, path) -> None:
        """Save the index as readable JSON."""
        data = {"documents": [d.to_dict() for d in self.documents], "errors": self.errors}
        Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path) -> "KnowledgeBase":
        """Reload an index saved with save(), without parsing again."""
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            kb = cls()
            kb.documents = [Document(**d) for d in data["documents"]]
            kb.errors = data["errors"]
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise CorruptedFileError(f"invalid index file '{path}': {error}") from error
        return kb
