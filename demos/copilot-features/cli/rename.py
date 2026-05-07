#!/usr/bin/env python3
"""
rename.py — Recursively rename all "globex_" occurrences to "chroma_".

Covers:
  - File and directory names
  - File contents (all text-encodable files)

Skips: .git, node_modules, and the script itself.

Usage:
  python rename.py [ROOT_PATH] [--check]

  ROOT_PATH   Directory to process (default: current working directory)
  --check     Dry-run mode — report changes without writing anything
"""

import argparse
import logging
import os
import re
import sys
from pathlib import Path

log = logging.getLogger("rename")

SKIP_DIRS = {".git", "node_modules"}
PATTERN = re.compile(r"globex_")
REPLACEMENT = "chroma_"

# Extensions treated as binary (never read as text)
BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico",
    ".pdf", ".zip", ".tar", ".gz", ".bz2", ".whl",
    ".pyc", ".pyd", ".so", ".dll", ".exe",
    ".db", ".sqlite", ".sqlite3",
}


def _is_binary_path(path: Path) -> bool:
    return path.suffix.lower() in BINARY_EXTENSIONS


def _iter_files(root: Path):
    """Yield all files under root, skipping SKIP_DIRS."""
    for dirpath, dirnames, filenames in os.walk(root, topdown=True):
        # Prune skip dirs in-place so os.walk won't descend into them
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for filename in filenames:
            yield Path(dirpath) / filename


def rename_contents(root: Path, dry_run: bool) -> tuple[int, int]:
    """
    Replace 'globex_' with 'chroma_' inside every text file.

    Returns (files_changed, total_substitutions).
    """
    files_changed = 0
    total_subs = 0
    script_path = Path(__file__).resolve()

    for filepath in _iter_files(root):
        if filepath.resolve() == script_path:
            continue
        if _is_binary_path(filepath):
            continue

        try:
            original = filepath.read_text(encoding="utf-8", errors="strict")
        except (UnicodeDecodeError, PermissionError):
            continue  # skip truly binary or unreadable files

        new_text, count = PATTERN.subn(REPLACEMENT, original)
        if count:
            files_changed += 1
            total_subs += count
            action = "Would update" if dry_run else "Updated"
            log.info("%s (content, %d substitution%s): %s",
                     action, count, "s" if count != 1 else "", filepath)
            if not dry_run:
                filepath.write_text(new_text, encoding="utf-8")

    return files_changed, total_subs


def rename_paths(root: Path, dry_run: bool) -> int:
    """
    Rename files and directories whose names contain 'globex_'.

    Processes deepest paths first so parent renames don't invalidate children.
    Returns count of renamed paths.
    """
    script_path = Path(__file__).resolve()
    candidates = []

    for dirpath, dirnames, filenames in os.walk(root, topdown=True):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        dp = Path(dirpath)
        for name in filenames + dirnames:
            if PATTERN.search(name):
                candidates.append(dp / name)

    # Sort by depth descending — rename leaves before parents
    candidates.sort(key=lambda p: len(p.parts), reverse=True)

    renamed = 0
    for old_path in candidates:
        if old_path.resolve() == script_path:
            continue
        new_name = PATTERN.sub(REPLACEMENT, old_path.name)
        new_path = old_path.parent / new_name
        action = "Would rename" if dry_run else "Renamed"
        log.info("%s: %s  →  %s", action, old_path, new_path)
        renamed += 1
        if not dry_run:
            old_path.rename(new_path)

    return renamed


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Recursively rename 'globex_' → 'chroma_' in file contents and names."
    )
    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Root directory to process (default: current directory)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Dry-run mode: report what would change without writing anything",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show DEBUG-level output",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(message)s",
        stream=sys.stdout,
    )

    root = Path(args.root).resolve()
    if not root.is_dir():
        log.error("'%s' is not a directory.", root)
        return 1

    dry_run = args.check
    mode_label = "DRY RUN" if dry_run else "LIVE"
    log.info("="  * 60)
    log.info("  rename.py  [%s]  root=%s", mode_label, root)
    log.info("="  * 60)

    log.info("--- Step 1: Updating file contents ---")
    files_changed, total_subs = rename_contents(root, dry_run)

    log.info("--- Step 2: Renaming files and directories ---")
    paths_renamed = rename_paths(root, dry_run)

    log.info("=" * 60)
    log.info("  Summary [%s]", mode_label)
    log.info("=" * 60)
    log.info("  Files with content changes : %d  (%d substitution%s)",
             files_changed, total_subs, "s" if total_subs != 1 else "")
    log.info("  Files/dirs renamed         : %d", paths_renamed)
    if dry_run:
        log.info("  Nothing was written. Re-run without --check to apply.")
    return 0


if __name__ == "__main__":
    sys.exit(main())