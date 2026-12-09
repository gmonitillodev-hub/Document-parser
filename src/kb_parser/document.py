"""Common representation of a parsed document."""

from dataclasses import dataclass, asdict


@dataclass
class Document:
    """A parsed document, independent of its original format."""
    path: str
    format: str
    title: str
    date: str | None
    word_count: int
    excerpt: str
    content: str

    def to_dict(self) -> dict:
        """Return the document as a dictionary (for JSON)."""
        return asdict(self)
