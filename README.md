# Folder Context Bundler

A single-page web app that walks a folder (including nested subfolders), respects `.gitignore` rules, extracts readable content across multiple file formats, records the folder tree, and lets you download everything as one consolidated `.txt` file for LLM uploads.

## Why This Exists

Many LLM interfaces cap how many files you can attach in a single turn. The bundler packs readable project files and their relative paths into one text file while skipping binaries, ignored files, and unreadable items.

## Usage

1. Open `index.html` in a browser (double-click it, or serve the folder with any static host such as GitHub Pages).
2. Drag a folder onto the page, or click **Choose folder**.
3. Review the folder tree, the skipped files, and the preview.
4. Click **Download** to save the bundle.

Everything runs locally in your browser. Files are never uploaded.

### Settings

- **Output file name**: name of the downloaded file (default `llm_bundle.txt`; must end in `.txt` or `.md`, otherwise `.txt` is added).
- **Skip files larger than (MB)**: skip individual raw files above this size (default `10`).
- **Stop when the bundle reaches (MB)**: stop adding files once the output would exceed this size (default `50`).

Changing a setting rebuilds the bundle immediately.

## Requirements

- A modern browser. Chrome, Edge, Firefox, and Safari all support folder selection; drag-and-drop of folders works in Chrome, Edge, and Firefox.
- An internet connection the first time a PDF, `.docx`, or `.xlsx` file is processed, since the page loads [pdf.js](https://mozilla.github.io/pdf.js/), [JSZip](https://stuk.github.io/jszip/), and [SheetJS](https://sheetjs.com/) from cdnjs on demand. Plain-text bundling works offline.

## How It Works

1. **`.gitignore` matching**: loads `.gitignore` rules from the root and nested subdirectories (including `!` negations, anchored `/` patterns, and directory-only `/` suffixes), filtering matched files and folders from both the directory tree and content extraction. `.git`, `node_modules`, `.venv`, `venv`, `env`, `__pycache__`, `.idea`, `.vscode`, `.hg`, and `.svn` are always skipped.
2. **Directory structure**: writes a visual tree of included folders and files near the top of the bundle, and wraps each file's text in `===== FILE START: <path> =====` and `===== FILE END: <path> =====` markers.
3. **Multi-format extraction**: uses dedicated extractors for `.pdf`, `.docx`, and `.xlsx`, decodes text-like files as UTF-8 with a Windows-1252 fallback, falls back to printable ASCII runs on unknown files when viable, and skips binary or unreadable files.

## Limitations

- Browsers don't expose a folder's absolute path, so the bundle header shows only the folder name.
- Empty folders aren't visible when using **Choose folder** (they are with drag-and-drop).
- Not every proprietary, encrypted, scanned-image PDF, media, or archive format can be parsed cleanly into text; unreadable files are skipped.
- Combining many files into one bundle bypasses file-count limits, not LLM context-window limits, upload size caps, or prompt noise when irrelevant files are included.
