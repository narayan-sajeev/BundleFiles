# Folder Context Bundler (`bundle.py`)

A command-line Python script that walks a target folder (including nested subfolders), respects `.gitignore` rules, extracts readable content across multiple file formats, records the folder tree, and writes everything into a single consolidated file for LLM uploads.

## Why This Exists

Many LLM interfaces cap how many files you can attach in a single turn. `bundle.py` packs readable project files and their relative paths into one text file while skipping binaries, ignored files, and unreadable items.

## Requirements

- **Python 3.10+** (standard library only for basic text and fallback extraction)
- **Optional format parsers** for richer extraction from `.pdf`, `.docx`, and `.xlsx` files:

```bash
pip install pypdf python-docx openpyxl
```

If those packages are not installed, the script does not crash on `.pdf`, `.docx`, or `.xlsx`; it safely skips or falls back.

## Usage

You must pass the target folder path on the command line. By default, the output file is saved in the **same directory as `bundle.py`**.

```bash
python /path/to/bundle.py /path/to/target_folder
```

### Options

- `-o`, `--output`: Output filename (default: `llm_bundle.txt`). Relative names resolve inside `bundle.py`'s directory; passing an absolute path writes to that exact path.
- `--max-file-mb`: Skip individual raw files larger than this size in MB (default: `10.0`).
- `--max-total-mb`: Stop appending once the output reaches this size in MB (default: `50.0`).

### Example

```bash
python /path/to/bundle.py ./my_project -o my_project_context.txt --max-total-mb 25
```

## How It Works

1. **`.gitignore` matching**: Loads `.gitignore` rules from the root and nested subdirectories, filtering out matched files and folders from both the directory tree and content extraction.
2. **Directory structure**: Writes a visual tree of included folders and files near the top of the bundle, and wraps each file's text in `===== FILE START: <path> =====` and `===== FILE END: <path> =====` markers.
3. **Multi-format extraction**: Uses dedicated extractors for `.pdf`, `.docx`, and `.xlsx` when available, decodes text-like files across common encodings (`utf-8`, `utf-8-sig`, `cp1252`, `latin-1`), falls back to printable ASCII runs on unknown files when viable, and skips binary or unreadable files.

## Limitations

- Not every proprietary, encrypted, scanned-image PDF, media, or archive format can be parsed cleanly into text; unreadable files are skipped.
- Combining many files into one bundle bypasses file-count limits, not LLM context-window limits, upload size caps, or prompt noise when irrelevant files are included.