from __future__ import annotations

import argparse
import fnmatch
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


DEFAULT_SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".venv",
    "venv",
    "env",
    "node_modules",
    ".idea",
    ".vscode",
}

DEFAULT_SKIP_EXTENSIONS = {
    ".exe",
    ".dll",
    ".so",
    ".dylib",
    ".bin",
    ".iso",
    ".img",
    ".zip",
    ".tar",
    ".gz",
    ".bz2",
    ".7z",
    ".rar",
    ".mp3",
    ".wav",
    ".flac",
    ".ogg",
    ".mp4",
    ".mov",
    ".avi",
    ".mkv",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".bmp",
    ".ico",
    ".ttf",
    ".otf",
    ".woff",
    ".woff2",
    ".sqlite",
    ".db",
    ".pyc",
    ".class",
    ".o",
}

TEXT_LIKE_EXTENSIONS = {
    ".txt",
    ".md",
    ".markdown",
    ".rst",
    ".csv",
    ".tsv",
    ".json",
    ".jsonl",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".xml",
    ".html",
    ".htm",
    ".css",
    ".scss",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".py",
    ".rb",
    ".go",
    ".rs",
    ".java",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
    ".cs",
    ".php",
    ".sh",
    ".bash",
    ".ps1",
    ".sql",
    ".log",
    ".env",
    ".gitignore",
}


@dataclass(frozen=True)
class GitIgnoreRule:
    base_dir: Path
    pattern: str
    dir_only: bool
    anchored: bool
    negated: bool


def parse_gitignore_file(gitignore_path: Path, base_dir: Path) -> list[GitIgnoreRule]:
    rules: list[GitIgnoreRule] = []
    try:
        lines = gitignore_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return rules

    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        negated = False
        if line.startswith("!"):
            negated = True
            line = line[1:].strip()
            if not line:
                continue

        dir_only = line.endswith("/")
        if dir_only:
            line = line.rstrip("/")
            if not line:
                continue

        anchored = line.startswith("/")
        clean_pattern = line.lstrip("/")
        if not clean_pattern:
            continue

        rules.append(
            GitIgnoreRule(
                base_dir=base_dir,
                pattern=clean_pattern,
                dir_only=dir_only,
                anchored=anchored,
                negated=negated,
            )
        )
    return rules


class GitIgnoreMatcher:
    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir.resolve()
        self._dir_rules: dict[Path, list[GitIgnoreRule]] = {}
        self._load_dir_rules(self.root_dir)

    def _load_dir_rules(self, directory: Path) -> list[GitIgnoreRule]:
        resolved_dir = directory.resolve()
        if resolved_dir in self._dir_rules:
            return self._dir_rules[resolved_dir]

        rules: list[GitIgnoreRule] = []
        if resolved_dir != self.root_dir:
            parent_rules = self._load_dir_rules(resolved_dir.parent)
            rules.extend(parent_rules)

        gi_path = resolved_dir / ".gitignore"
        if gi_path.is_file():
            rules.extend(parse_gitignore_file(gi_path, resolved_dir))

        self._dir_rules[resolved_dir] = rules
        return rules

    def _matches_rule(self, target: Path, is_dir: bool, rule: GitIgnoreRule) -> bool:
        if rule.dir_only and not is_dir:
            return False

        try:
            rel_posix = target.resolve().relative_to(rule.base_dir).as_posix()
        except ValueError:
            return False

        if not rel_posix or rel_posix == ".":
            return False

        parts = rel_posix.split("/")
        name = parts[-1]
        pat = rule.pattern

        if rule.anchored or "/" in pat:
            candidates = [rel_posix]
            if pat.startswith("**/"):
                candidates.append(rel_posix)
                alt_pat = pat[3:]
                if fnmatch.fnmatchcase(rel_posix, alt_pat) or any(
                    fnmatch.fnmatchcase("/".join(parts[i:]), alt_pat)
                    for i in range(len(parts))
                ):
                    return True
            return any(fnmatch.fnmatchcase(c, pat) for c in candidates)

        if fnmatch.fnmatchcase(name, pat) or fnmatch.fnmatchcase(rel_posix, pat):
            return True

        return any(fnmatch.fnmatchcase(part, pat) for part in parts)

    def is_ignored(self, target: Path, is_dir: bool) -> bool:
        parent_dir = target.parent if not is_dir else target.parent
        rules = self._load_dir_rules(parent_dir)
        ignored = False
        for rule in rules:
            if self._matches_rule(target, is_dir, rule):
                ignored = not rule.negated
        return ignored


def extract_pdf(path: Path) -> str | None:
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n\n".join(p.strip() for p in pages if p.strip())
        return text if text else None
    except Exception:
        return None


def extract_docx(path: Path) -> str | None:
    try:
        import docx  # type: ignore

        doc = docx.Document(str(path))
        parts: list[str] = []
        for p in doc.paragraphs:
            if p.text.strip():
                parts.append(p.text)
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)
                if row_text.strip(" |"):
                    parts.append(row_text)
        text = "\n".join(parts).strip()
        return text if text else None
    except Exception:
        return None


def extract_xlsx(path: Path) -> str | None:
    try:
        import openpyxl  # type: ignore

        wb = openpyxl.load_workbook(str(path), data_only=True)
        sheets: list[str] = []
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            lines = [f"[Sheet: {sheet_name}]"]
            for row in ws.iter_rows(values_only=True):
                if any(v is not None for v in row):
                    lines.append("\t".join("" if v is None else str(v) for v in row))
            if len(lines) > 1:
                sheets.append("\n".join(lines))
        text = "\n\n".join(sheets).strip()
        return text if text else None
    except Exception:
        return None


def looks_mostly_text(raw: bytes, threshold: float = 0.85) -> bool:
    if not raw:
        return False
    sample = raw[:16384]
    if b"\x00" in sample:
        return False
    printable = sum(
        1 for b in sample if (32 <= b <= 126) or b in (9, 10, 13) or b >= 128
    )
    return (printable / len(sample)) >= threshold


def extract_plain_or_fallback(path: Path, max_bytes: int) -> str | None:
    try:
        size = path.stat().st_size
        if size == 0 or size > max_bytes:
            return None
        raw = path.read_bytes()
    except OSError:
        return None

    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            text = raw.decode(enc)
            if looks_mostly_text(raw) or path.suffix.lower() in TEXT_LIKE_EXTENSIONS:
                cleaned = text.strip()
                return cleaned if cleaned else None
        except UnicodeDecodeError:
            continue

    runs = re.findall(rb"[ -~\t\r\n]{12,}", raw)
    if runs:
        text = "\n".join(r.decode("ascii", errors="ignore") for r in runs).strip()
        if len(text) >= 40:
            return text
    return None


SPECIAL_EXTRACTORS: dict[str, Callable[[Path], str | None]] = {
    ".pdf": extract_pdf,
    ".docx": extract_docx,
    ".xlsx": extract_xlsx,
}


def extract_file_content(path: Path, max_bytes: int) -> str | None:
    ext = path.suffix.lower()
    if ext in DEFAULT_SKIP_EXTENSIONS:
        return None

    if ext in SPECIAL_EXTRACTORS:
        extracted = SPECIAL_EXTRACTORS[ext](path)
        if extracted:
            return extracted

    return extract_plain_or_fallback(path, max_bytes=max_bytes)


def resolve_output_path(output_arg: str) -> Path:
    script_dir = Path(__file__).resolve().parent
    candidate = Path(output_arg)
    if candidate.is_absolute():
        return candidate.resolve()
    return (script_dir / candidate).resolve()


def build_directory_tree(
    root_dir: Path,
    output_resolved: Path,
    matcher: GitIgnoreMatcher,
) -> str:
    lines: list[str] = [f"{root_dir.name}/"]

    def walk_tree(current: Path, prefix: str) -> None:
        try:
            entries = sorted(
                current.iterdir(),
                key=lambda p: (not p.is_dir(), p.name.lower()),
            )
        except OSError:
            return

        visible_entries: list[Path] = []
        for entry in entries:
            if entry.is_symlink():
                continue
            try:
                resolved = entry.resolve()
            except OSError:
                continue
            if resolved == output_resolved:
                continue
            is_dir = entry.is_dir()
            if is_dir and entry.name in DEFAULT_SKIP_DIRS:
                continue
            if matcher.is_ignored(entry, is_dir=is_dir):
                continue
            visible_entries.append(entry)

        total = len(visible_entries)
        for idx, entry in enumerate(visible_entries):
            is_last = idx == total - 1
            connector = "`-- " if is_last else "|-- "
            extension = "    " if is_last else "|   "
            if entry.is_dir():
                lines.append(f"{prefix}{connector}{entry.name}/")
                walk_tree(entry, prefix + extension)
            else:
                lines.append(f"{prefix}{connector}{entry.name}")

    walk_tree(root_dir, "")
    return "\n".join(lines)


def bundle_folder(
    input_dir: Path,
    output_file: Path,
    max_file_mb: float = 10.0,
    max_total_mb: float = 50.0,
) -> dict[str, int]:
    input_resolved = input_dir.resolve()
    output_resolved = output_file.resolve()
    max_file_bytes = int(max_file_mb * 1024 * 1024)
    max_total_bytes = int(max_total_mb * 1024 * 1024)
    matcher = GitIgnoreMatcher(input_resolved)

    included = 0
    skipped = 0
    total_written_bytes = 0

    output_resolved.parent.mkdir(parents=True, exist_ok=True)
    tree_text = build_directory_tree(input_resolved, output_resolved, matcher)

    with output_resolved.open("w", encoding="utf-8", errors="replace") as out:
        header = (
            f"FOLDER BUNDLE ROOT: {input_resolved}\n"
            f"{'=' * 80}\n\n"
            f"DIRECTORY STRUCTURE\n"
            f"{'-' * 80}\n"
            f"{tree_text}\n"
            f"{'=' * 80}\n\n"
        )
        out.write(header)
        total_written_bytes += len(header.encode("utf-8"))

        for root, dirs, files in os.walk(input_resolved):
            root_path = Path(root)
            kept_dirs: list[str] = []
            for d in sorted(dirs):
                dpath = root_path / d
                if d in DEFAULT_SKIP_DIRS or dpath.is_symlink():
                    continue
                if matcher.is_ignored(dpath, is_dir=True):
                    continue
                kept_dirs.append(d)
            dirs[:] = kept_dirs

            for fname in sorted(files):
                fpath = root_path / fname
                try:
                    fresolved = fpath.resolve()
                except OSError:
                    skipped += 1
                    continue

                if fresolved == output_resolved or fpath.is_symlink():
                    skipped += 1
                    continue

                if matcher.is_ignored(fpath, is_dir=False):
                    skipped += 1
                    continue

                content = extract_file_content(fpath, max_bytes=max_file_bytes)
                if not content:
                    skipped += 1
                    continue

                rel_path = fresolved.relative_to(input_resolved).as_posix()
                block = (
                    f"===== FILE START: {rel_path} =====\n"
                    f"{content}\n"
                    f"===== FILE END: {rel_path} =====\n\n"
                )
                block_bytes = len(block.encode("utf-8"))

                if total_written_bytes + block_bytes > max_total_bytes:
                    out.write(
                        f"[STOPPED: Reached max total bundle size of {max_total_mb} MB]\n"
                    )
                    skipped += 1
                    break

                out.write(block)
                total_written_bytes += block_bytes
                included += 1

    return {
        "included": included,
        "skipped": skipped,
        "output_bytes": total_written_bytes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Combine readable files in a target folder into one file saved next to bundle.py."
    )
    parser.add_argument(
        "target_folder",
        help="Required path to the folder to bundle",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="llm_bundle.txt",
        help="Output filename (saved next to bundle.py unless an absolute path is given; default: llm_bundle.txt)",
    )
    parser.add_argument(
        "--max-file-mb",
        type=float,
        default=10.0,
        help="Skip raw files larger than this size in MB (default: 10)",
    )
    parser.add_argument(
        "--max-total-mb",
        type=float,
        default=50.0,
        help="Stop adding files once output reaches this size in MB (default: 50)",
    )
    args = parser.parse_args()

    folder_path = Path(args.target_folder)
    if not folder_path.exists() or not folder_path.is_dir():
        print(f"Error: '{folder_path}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    output_path = resolve_output_path(args.output)
    stats = bundle_folder(
        input_dir=folder_path,
        output_file=output_path,
        max_file_mb=args.max_file_mb,
        max_total_mb=args.max_total_mb,
    )
    print(
        f"Done. Included: {stats['included']} files | "
        f"Skipped: {stats['skipped']} files | "
        f"Output size: {stats['output_bytes']} bytes -> {output_path}"
    )


if __name__ == "__main__":
    main()