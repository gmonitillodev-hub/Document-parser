# Document Parser (`kb-parser`)

Parses a folder of documents (`.txt`, `.md`, `.csv`), converts each one into a common `Document`
structure, builds a searchable index and saves it as JSON. Standard library only, Python >= 3.10.

## Installation

```bash
git clone https://github.com/gmonitillodev-hub/Document-parser.git
cd Document-parser
python -m venv .venv && source .venv/bin/activate   # optional
pip install -e .
```

This installs the `kb` command (also available as `python -m kb_parser`).

## Usage

The repository ships with `sample_archive/`: 19 files, 14 valid and 5 problematic (empty, binary,
unsupported `.pdf`, header-only CSV, malformed CSV), which are skipped and reported.

```bash
kb build sample_archive      # parse the folder, save kb_index.json, print the report
kb list                      # all documents, sorted by title
kb search server             # keyword in title or content
kb filter csv                # documents of one format
kb stats                     # archive statistics
```

Use `--index FILE` (before the command) to choose the JSON index, default `kb_index.json`.
Exit code is `0` on success and `1` on error. Problematic files are reported and skipped.

### Python API

```python
from kb_parser import KnowledgeBase

kb = KnowledgeBase()
kb.add_folder("sample_archive")
for doc in kb.search("password"):
    print(doc.title, doc.date)
```

## Project layout

```
pyproject.toml
requirements.txt
sample_archive/        test files
src/kb_parser/         errors, document, parsers, index, cli
notebook/              demo notebook: clones the repo, installs it, runs the parser
```

## Adding a format

Write a `Parser` subclass implementing `extract()` in `src/kb_parser/parsers.py` and register it in `PARSERS`.