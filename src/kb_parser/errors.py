"""Exceptions used to distinguish and handle problematic files."""


class ParsingError(Exception):
    """Base class for all problems found while parsing a file."""
    reason = "parsing_error"


class UnsupportedFormatError(ParsingError):
    """No parser exists for the file extension."""
    reason = "unsupported_format"


class CorruptedFileError(ParsingError):
    """The content is binary, badly encoded or malformed."""
    reason = "corrupted_content"


class EmptyDocumentError(ParsingError):
    """The file has no useful content."""
    reason = "empty_file"
