# Folder Context Bundler

**Use it here: [narayan-sajeev.github.io/BundleFiles](https://narayan-sajeev.github.io/BundleFiles/)**

Packs a whole folder (including nested subfolders) into one `.txt` file you can attach to an LLM chat. It respects `.gitignore` rules, extracts text from documents, slides, spreadsheets, and notebooks, and records the folder tree at the top of the bundle.

## Why This Exists

Many LLM interfaces cap how many files you can attach in a single turn. The bundler packs readable project files and their relative paths into one text file while skipping binaries, ignored files, and unreadable items.

## Usage

1. Open the [site](https://narayan-sajeev.github.io/BundleFiles/).
2. Drag a folder onto the page, or click **Choose folder**.
3. Review the folder tree, the skipped files, and the preview.
4. Click **Download** to save the bundle.

Everything runs in your browser. Your files are never uploaded; the page only loads its code and fonts from the web.

### Settings

- **Output file name**: name of the downloaded file (default `llm_bundle.txt`; must end in `.txt` or `.md`, otherwise `.txt` is added).
- **Skip files larger than (MB)**: skip individual raw files above this size (default `10`).
- **Stop when the bundle reaches (MB)**: stop adding files once the output would exceed this size (default `50`).
- **Read text from scanned PDFs and images (OCR)**: on by default, and runs only when needed: on PDF pages with no text layer and on `.png`, `.jpg`, `.webp`, `.bmp`, and `.gif` images. Icons and logos (images under about 300 px) are skipped, as are images where OCR finds no confident text. Uses [Tesseract.js](https://tesseract.projectnaptha.com/); the first use downloads about 10 MB (cached afterward), each page takes a few seconds, and OCR stops after 50 pages per PDF and 100 images per bundle. Text read this way is labeled `[Page 3, read by OCR]` or `[Text read from image by OCR]`. Uncheck it to skip images entirely.
- **Skip lock files, minified code and source maps**: on by default. Skips files like `package-lock.json`, `yarn.lock`, `*.min.js`, and `*.js.map`, which are large and tell an LLM little.
- **Skip files and folders listed in .gitignore**: on by default. Uncheck it to include ignored files; `.git`, `node_modules`, and the other always-skipped folders stay excluded either way.

Changing a setting rebuilds the bundle immediately.

## Browser Support

Chrome, Edge, Firefox, and Safari all support **Choose folder**. Dragging a folder onto the page works in Chrome, Edge, and Firefox.

## How It Works

1. **`.gitignore` matching**: loads `.gitignore` rules from the root and nested subdirectories (including `!` negations, anchored `/` patterns, and directory-only `/` suffixes), filtering matched files and folders from both the directory tree and content extraction. `.git`, `node_modules`, `.venv`, `venv`, `env`, `__pycache__`, `.idea`, `.vscode`, `.hg`, and `.svn` are always skipped.
2. **Directory structure**: writes a visual tree of included folders and files near the top of the bundle, and wraps each file's text in `===== FILE START: <path> =====` and `===== FILE END: <path> =====` markers.
3. **Documents and data files**: pulls the text out of formats that aren't plain text (using [pdf.js](https://mozilla.github.io/pdf.js/), [JSZip](https://stuk.github.io/jszip/), and [SheetJS](https://sheetjs.com/), loaded only when needed):

   | Format | What's included |
   | --- | --- |
   | PDF (`.pdf`) | Text of every page |
   | Word (`.docx`, `.docm`) | Text in document order with headings as `#`, numbered and bulleted lists, tables as `a \| b \| c` rows, text boxes, headers, footers, footnotes, endnotes, and comments |
   | Old Word (`.doc`, `.dot`) | Body text, tables, text boxes, footnotes, endnotes, and comments (no headings or list numbering); `.doc` files that are really RTF or HTML are read as text |
   | RTF (`.rtf`) | Text, tables, text boxes, footnotes, and comments, without the formatting codes |
   | OpenDocument (`.odt`, `.odp`) | Text with headings, lists, tables, text boxes, footnotes, and comments; slides with speaker notes |
   | PowerPoint (`.pptx`, `.pptm`) | Each slide's text in order, including tables and SmartArt, plus speaker notes; hidden slides are labeled |
   | Old PowerPoint (`.ppt`, `.pps`, `.pot`) | Each slide's text in order, plus speaker notes |
   | Email (`.eml`, `.msg`) | Sender, recipients, date, subject, attachment names, and the message body (plain text preferred over HTML); forwarded emails are included |
   | Mailbox exports (`.mbox`) | Every email in the file, numbered, in the same format as above |
   | Saved web pages (`.mht`, `.mhtml`) | Page title, address, and the page's readable text with tables |
   | Spreadsheets (`.xlsx`, `.xlsm`, `.xlsb`, `.xls`, `.ods`) | Every sheet as tab-separated rows, with values shown as formatted (`12.5%`, `$1,200`), dates as `YYYY-MM-DD`, and the formula itself when a cell has no saved result |
   | Jupyter notebooks (`.ipynb`) | Markdown cells, code cells, and text output; image output is omitted and long output is shortened |

4. **Everything else**: decodes text-like files as UTF-8 with a Windows-1252 fallback, replaces inline base64 data (such as `data:image/png;base64,…` images) with a short placeholder like `[embedded image, 4 KB]`, falls back to printable ASCII runs on unknown files when viable, and skips binary or unreadable files. Every skipped file is listed on the page with the reason.

## Limitations

- Browsers don't expose a folder's absolute path, so the bundle header shows only the folder name.
- Empty folders aren't visible when using **Choose folder** (they are with drag-and-drop).
- OCR is English only, works best on clean printed text and screenshots, struggles with handwriting and angled photos, and turns tables into plain lines.
- Password-protected files can't be opened and are skipped.
- Word 6/95 files and Apple formats (`.pages`, `.key`, `.numbers`) are skipped; save them as `.docx`, `.pptx`, `.xlsx`, or PDF to include them.
- Email attachments are listed by name but not opened.
- Charts and images inside documents aren't described, only their text.
- Combining many files into one bundle bypasses file-count limits, not LLM context-window limits, upload size caps, or prompt noise when irrelevant files are included.
