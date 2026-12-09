"""Knowledge base parser: extract, normalise and index documents."""

from .document import Document
from .errors import (CorruptedFileError, EmptyDocumentError, ParsingError,
                     UnsupportedFormatError)
from .index import KnowledgeBase
from .parsers import PARSERS, Parser, parse_file

__version__ = "0.1.0"
