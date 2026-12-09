"""Command line interface."""

import argparse
import json
import sys

from .document import Document
from .errors import ParsingError
from .index import KnowledgeBase


def build_parser() -> argparse.ArgumentParser:
    """Define the commands and options."""
    parser = argparse.ArgumentParser(prog="kb", description="Knowledge base parser")
    parser.add_argument("--index", default="kb_index.json", help="JSON index file")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build", help="parse a folder and save the index").add_argument("folder")
    commands.add_parser("list", help="list all documents")
    commands.add_parser("search", help="search by keyword").add_argument("keyword")
    commands.add_parser("filter", help="filter by format").add_argument("format")
    commands.add_parser("stats", help="archive statistics")
    return parser


def print_documents(docs: list[Document]) -> None:
    """Print one line per document."""
    for d in docs:
        print(f"[{d.format:3}] {d.title} | {d.date or 'no date'} | {d.word_count} words")
    print(f"-> {len(docs)} document(s)")


def main(argv: list[str] | None = None) -> int:
    """Run one command. Returns 0 on success, 1 on error."""
    args = build_parser().parse_args(argv)
    try:
        if args.command == "build":
            kb = KnowledgeBase()
            kb.add_folder(args.folder)
            kb.save(args.index)
            print(kb.report())
            return 0
        kb = KnowledgeBase.load(args.index)
    except ParsingError as error:
        print(f"Error: {error}")
        return 1
    if args.command == "list":
        print_documents(kb.list_documents())
    elif args.command == "search":
        print_documents(kb.search(args.keyword))
    elif args.command == "filter":
        print_documents(kb.filter_by_format(args.format))
    elif args.command == "stats":
        print(json.dumps(kb.stats(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
