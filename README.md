# Folder Context Bundler

**Use it here: [narayan-sajeev.github.io/BundleFiles](https://narayan-sajeev.github.io/BundleFiles/)**

Packs a whole folder (including nested subfolders) into one text file you can paste or attach in an LLM chat. It respects `.gitignore` rules, extracts text from documents, slides, spreadsheets, emails, notebooks, and scans, and records the folder tree at the top of the bundle.

## Why This Exists

Many LLM interfaces cap how many files you can attach in a single turn. The bundler packs readable project files and their relative paths into one text file while skipping binaries, ignored files, and unreadable items.

## Usage

1. Open the [site](https://narayan-sajeev.github.io/BundleFiles/).
2. Drag a folder onto the page, or click **Choose folder**.
3. Click **Copy** and paste into a chat, or **Download** to attach the file.

That's it for most folders. The page shows a one-line summary (files, size, and estimated tokens) and says whether chat apps can read the bundle at once. Everything else is tucked away until you need it: **Choose which files to include**, **Skipped files**, **Preview the bundle**, and **Settings**.

Everything runs in your browser. Your files are never uploaded; the page only loads its code and fonts from the web.

### Choosing what goes in

Open **Choose which files to include** to see everything in the folder with a checkbox. Untick a file or folder and the bundle rebuilds instantly without it, and it's also left out of the bundle's folder tree. When files are unticked, the label says how many, so nothing is left out without you knowing.

- **Folders** view shows the folder tree, with each folder's total size and token count.
- **Largest** view lists files from biggest to smallest, with each file's share of the bundle, so you can spot what's taking up space.
- **Filter** narrows the list to files whose path contains what you type (several words must all match, so `src .test` finds test files under `src`). **Untick all matches** removes them in one click; **Tick all matches** puts them back. Press Escape to clear the filter.

Files that were skipped (binaries, lock files, unreadable files) appear greyed out with the reason. Your unticked files are remembered per folder in this browser, so bundling the same folder again keeps your choices; **Tick all** resets them.

### Size and tokens

The summary line includes an estimated token count, and the message under it says whether chat apps can read the bundle at once. It's tuned for paid plans, whose limits as of December 2026 are roughly:

| Kind of model | Most it reads at once |
| --- | --- |
| Largest context windows (1M tokens) | about 900K tokens, leaving room to reply |
| Tightest reasoning or thinking modes | about 128K tokens of input |
| Fast modes | about 16K tokens of input |

So a bundle up to about 100K tokens works in any major chat app on a paid plan (in a reasoning or thinking mode if the app has one), and one up to about 900K works as a single file in apps with a million-token window. Free plans read less. Token counts are estimates (about 3.7 characters per token); exact counts vary by model.

### One file or parts

When a bundle is bigger than about 100k tokens, the size message offers to **split it into parts**; once split, it offers to **keep it as one file**. Smaller bundles never mention splitting, since they already fit in one part.

Part sizes are chosen automatically:

- **No part goes over about 100k tokens.** The tightest paid reasoning modes read about 128K tokens of input, and the page's estimate can run about 15% low, so 100K keeps every part under that limit. Apps with million-token windows read any part easily.
- **Parts are as even as possible.** The page works out the fewest parts that stay under that limit, then aims each at an equal share, so a 250k-token bundle becomes three parts of about 85k rather than 100k, 100k, and 50k.
- **Related files stay together.** Files go into parts in bundle order, and a part ends between files. A single file too large for one part is split into numbered sections at line breaks.

Each part opens with a short note saying which part it is and how it connects to the others, and has its own **Copy** and **Download** buttons; the main button becomes **Download all** (your browser may ask permission to download several files). If you untick enough that the bundle fits in one part, it goes back to a single file automatically. Your choice of one file or parts is remembered in this browser.

### Stopping

While files are being read, a **Stop** button appears next to the progress message. Stopping keeps everything read so far and lists the rest as not read; **Read the rest** picks up where it left off.

### Settings

**Settings** sits under the drop zone until a folder is loaded, then moves into the list of options with the results. Settings are remembered in this browser; **Reset to defaults** restores them.

**Output**

- **File name**: blank by default, which names the bundle after the folder (for example `BundleFiles_bundle.txt`), so attachments and downloads are easy to tell apart. Type a name to use your own; it must end in `.txt` or `.md`, otherwise `.txt` is added. Parts are named like `BundleFiles_bundle_part1of3.txt`.
- **Format**: **XML tags** (default) wraps the tree in `<directory_structure>` and each file in `<file path="…">`, which LLMs parse most reliably. **Plain text markers** uses `===== FILE START: <path> =====` and `===== FILE END: <path> =====` lines instead.

**Limits**

- **Skip files larger than (MB)**: skip individual files above this size (default `10`).
- **Stop when the bundle reaches (MB)**: stop adding files once the output would exceed this size (default `50`).

**What to read**

- **Skip files and folders listed in .gitignore**: on by default. Uncheck it to include ignored files; `.git`, `node_modules`, and the other always-skipped folders stay excluded either way.
- **Skip lock files, minified code and source maps**: on by default. Skips files like `package-lock.json`, `yarn.lock`, `*.min.js`, and `*.js.map`, which are large and tell an LLM little.
- **Read text from scanned PDFs and images (OCR)**: on by default, and runs only when needed: on PDF pages with no text layer and on `.png`, `.jpg`, `.webp`, `.bmp`, and `.gif` images. Icons and logos (images under about 300 px) are skipped, as are images where OCR finds no confident text. Uses [Tesseract.js](https://tesseract.projectnaptha.com/); the first use downloads about 10 MB (cached afterward), each page takes a few seconds, and OCR stops after 50 pages per PDF and 100 images per bundle. Text read this way is labeled `[Page 3, read by OCR]` or `[Text read from image by OCR]`. Uncheck it to skip images entirely.

Changing a setting rebuilds the bundle immediately; files already read aren't read again.

## Browser Support

Chrome, Edge, Firefox, and Safari all support **Choose folder**. Dragging a folder onto the page works in Chrome, Edge, and Firefox.

## How It Works

1. **`.gitignore` matching**: loads `.gitignore` rules from the root and nested subdirectories (including `!` negations, anchored `/` patterns, and directory-only `/` suffixes), filtering matched files and folders from both the directory tree and content extraction. `.git`, `node_modules`, `.venv`, `venv`, `env`, `__pycache__`, `.idea`, `.vscode`, `.hg`, and `.svn` are always skipped.
2. **Directory structure**: writes a visual tree of included folders and files near the top of the bundle, then each file's text wrapped in XML tags or plain text markers (see **Format** under [Settings](#settings)).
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

4. **Everything else**: decodes text-like files as UTF-8 with a Windows-1252 fallback, replaces inline base64 data (such as `data:image/png;base64,…` images) with a short placeholder like `[embedded image, 4 KB]`, falls back to printable ASCII runs on unknown files when viable, and skips binary or unreadable files. Every skipped file is listed under **Skipped files** with the reason.

## Limitations

- Browsers don't expose a folder's absolute path, so the bundle header shows only the folder name.
- Empty folders aren't visible when using **Choose folder** (they are with drag-and-drop).
- OCR is English only, works best on clean printed text and screenshots, struggles with handwriting and angled photos, and turns tables into plain lines.
- Password-protected files can't be opened and are skipped.
- Word 6/95 files and Apple formats (`.pages`, `.key`, `.numbers`) are skipped; save them as `.docx`, `.pptx`, `.xlsx`, or PDF to include them.
- Email attachments are listed by name but not opened.
- Charts and images inside documents aren't described, only their text.
- Combining many files into one bundle bypasses file-count limits, not LLM context-window limits or upload size caps; use the token count, unticking, and splitting to stay within them.
