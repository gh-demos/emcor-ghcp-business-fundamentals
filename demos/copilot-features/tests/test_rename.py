"""
Tests for cli/rename.py

Covers:
  - rename_contents: replaces 'globex_' in file text (live)
  - rename_contents: dry-run leaves files unchanged
  - rename_contents: skips files with a binary extension
  - rename_contents: skips files whose bytes are not valid UTF-8
  - rename_contents: returns correct (files_changed, substitution) counts
  - rename_paths: renames files whose names contain 'globex_' (live)
  - rename_paths: renames directories whose names contain 'globex_' (live)
  - rename_paths: dry-run leaves names unchanged
  - rename_paths: skips SKIP_DIRS (.git, node_modules)
  - rename_paths: handles nested directories deepest-first
  - main: non-existent root returns exit code 1
  - main: --check flag triggers dry-run (no writes)
  - main: live run produces correct summary output
"""

import importlib.util
import logging
import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Load cli/rename.py as a module without executing __main__
# ---------------------------------------------------------------------------
_CLI_DIR = Path(__file__).parent.parent / "cli"

spec = importlib.util.spec_from_file_location("rename", _CLI_DIR / "rename.py")
rename_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rename_mod)

rename_contents = rename_mod.rename_contents
rename_paths = rename_mod.rename_paths
main = rename_mod.main
BINARY_EXTENSIONS = rename_mod.BINARY_EXTENSIONS


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# rename_contents
# ---------------------------------------------------------------------------

class TestRenameContents:
    def test_replaces_globex_in_text_file(self, tmp_path):
        f = _write(tmp_path / "globex_module.py", "class globex_Service:\n    pass\n")
        files_changed, subs = rename_contents(tmp_path, dry_run=False)
        assert files_changed == 1
        assert subs == 1  # only the content occurrence; file name is handled by rename_paths
        assert "chroma_Service" in f.read_text()
        assert "globex_" not in f.read_text()

    def test_replaces_multiple_occurrences(self, tmp_path):
        content = "globex_a = 1\nglobex_b = 2\nglobex_c = 3\n"
        f = _write(tmp_path / "config.py", content)
        _, subs = rename_contents(tmp_path, dry_run=False)
        assert subs == 3
        assert f.read_text().count("chroma_") == 3

    def test_dry_run_does_not_write(self, tmp_path):
        original = "import globex_utils\n"
        f = _write(tmp_path / "main.py", original)
        files_changed, subs = rename_contents(tmp_path, dry_run=True)
        assert files_changed == 1
        assert subs == 1
        assert f.read_text() == original  # unchanged on disk

    def test_no_match_returns_zero_counts(self, tmp_path):
        _write(tmp_path / "clean.py", "def hello(): pass\n")
        files_changed, subs = rename_contents(tmp_path, dry_run=False)
        assert files_changed == 0
        assert subs == 0

    def test_skips_binary_extension(self, tmp_path):
        # Write something that looks like text but has a binary extension
        f = tmp_path / "globex_image.png"
        f.write_bytes(b"globex_content")
        files_changed, subs = rename_contents(tmp_path, dry_run=False)
        assert files_changed == 0
        assert f.read_bytes() == b"globex_content"  # untouched

    def test_skips_all_registered_binary_extensions(self, tmp_path):
        for ext in list(BINARY_EXTENSIONS)[:5]:  # spot-check 5 extensions
            (tmp_path / f"file{ext}").write_bytes(b"globex_data")
        files_changed, _ = rename_contents(tmp_path, dry_run=False)
        assert files_changed == 0

    def test_skips_non_utf8_file(self, tmp_path):
        f = tmp_path / "binary_data.bin"
        f.write_bytes(b"\xff\xfe globex_ data \x80\x81")
        files_changed, _ = rename_contents(tmp_path, dry_run=False)
        assert files_changed == 0

    def test_skips_dot_git_directory(self, tmp_path):
        git_file = tmp_path / ".git" / "config"
        _write(git_file, "globex_setting = true\n")
        files_changed, _ = rename_contents(tmp_path, dry_run=False)
        assert files_changed == 0
        assert "globex_" in git_file.read_text()

    def test_skips_node_modules_directory(self, tmp_path):
        nm_file = tmp_path / "node_modules" / "lib" / "index.js"
        _write(nm_file, "const globex_util = require('./globex_util');\n")
        files_changed, _ = rename_contents(tmp_path, dry_run=False)
        assert files_changed == 0

    def test_processes_multiple_file_types(self, tmp_path):
        _write(tmp_path / "a.py", "globex_func()\n")
        _write(tmp_path / "b.yaml", "globex_key: value\n")
        _write(tmp_path / "c.md", "# globex_docs\n")
        files_changed, subs = rename_contents(tmp_path, dry_run=False)
        assert files_changed == 3
        assert subs == 3


# ---------------------------------------------------------------------------
# rename_paths
# ---------------------------------------------------------------------------

class TestRenamePaths:
    def test_renames_file_with_globex_prefix(self, tmp_path):
        old = _write(tmp_path / "globex_service.py", "# placeholder\n")
        rename_paths(tmp_path, dry_run=False)
        assert not old.exists()
        assert (tmp_path / "chroma_service.py").exists()

    def test_renames_directory_with_globex_prefix(self, tmp_path):
        old_dir = tmp_path / "globex_module"
        old_dir.mkdir()
        _write(old_dir / "init.py", "# init\n")
        rename_paths(tmp_path, dry_run=False)
        assert not old_dir.exists()
        assert (tmp_path / "chroma_module").exists()

    def test_dry_run_does_not_rename_file(self, tmp_path):
        old = _write(tmp_path / "globex_utils.py", "# placeholder\n")
        count = rename_paths(tmp_path, dry_run=True)
        assert count == 1
        assert old.exists()
        assert not (tmp_path / "chroma_utils.py").exists()

    def test_dry_run_does_not_rename_directory(self, tmp_path):
        old_dir = tmp_path / "globex_pkg"
        old_dir.mkdir()
        count = rename_paths(tmp_path, dry_run=True)
        assert count == 1
        assert old_dir.exists()

    def test_skips_dot_git_directory(self, tmp_path):
        git_dir = tmp_path / ".git"
        git_dir.mkdir()
        _write(git_dir / "globex_hook.sh", "#!/bin/sh\n")
        count = rename_paths(tmp_path, dry_run=False)
        assert count == 0
        assert (git_dir / "globex_hook.sh").exists()

    def test_skips_node_modules_directory(self, tmp_path):
        nm = tmp_path / "node_modules"
        nm.mkdir()
        _write(nm / "globex_lib.js", "module.exports = {};\n")
        count = rename_paths(tmp_path, dry_run=False)
        assert count == 0

    def test_no_globex_names_returns_zero(self, tmp_path):
        _write(tmp_path / "chroma_service.py", "# already renamed\n")
        count = rename_paths(tmp_path, dry_run=False)
        assert count == 0

    def test_nested_rename_deepest_first(self, tmp_path):
        """Renaming a child before its parent avoids path-not-found errors."""
        parent_dir = tmp_path / "globex_pkg"
        parent_dir.mkdir()
        child = _write(parent_dir / "globex_utils.py", "# util\n")
        count = rename_paths(tmp_path, dry_run=False)
        assert count == 2  # file + directory
        # Both should now have chroma_ names
        new_parent = tmp_path / "chroma_pkg"
        assert new_parent.exists()
        assert (new_parent / "chroma_utils.py").exists()
        assert not child.exists()

    def test_returns_correct_count(self, tmp_path):
        _write(tmp_path / "globex_a.py", "")
        _write(tmp_path / "globex_b.py", "")
        _write(tmp_path / "clean.py", "")
        count = rename_paths(tmp_path, dry_run=False)
        assert count == 2


# ---------------------------------------------------------------------------
# main (CLI integration)
# ---------------------------------------------------------------------------

class TestMain:
    def _run(self, argv: list[str]) -> int:
        old_argv = sys.argv
        sys.argv = argv
        try:
            return main()
        finally:
            sys.argv = old_argv

    def test_nonexistent_root_returns_exit_code_1(self, tmp_path, caplog):
        fake = str(tmp_path / "does_not_exist")
        with caplog.at_level(logging.INFO, logger="rename"):
            rc = self._run(["rename.py", fake])
        assert rc == 1
        assert "not a directory" in caplog.text

    def test_check_flag_does_not_write(self, tmp_path, caplog):
        original = "globex_func = lambda: None\n"
        f = _write(tmp_path / "globex_mod.py", original)
        with caplog.at_level(logging.INFO, logger="rename"):
            rc = self._run(["rename.py", str(tmp_path), "--check"])
        assert rc == 0
        assert f.read_text() == original           # content unchanged
        assert (tmp_path / "globex_mod.py").exists()  # name unchanged
        assert "DRY RUN" in caplog.text
        assert "Would update" in caplog.text
        assert "Would rename" in caplog.text

    def test_live_run_writes_changes_and_logs_summary(self, tmp_path, caplog):
        _write(tmp_path / "globex_svc.py", "globex_func()\n")
        with caplog.at_level(logging.INFO, logger="rename"):
            rc = self._run(["rename.py", str(tmp_path)])
        assert rc == 0
        assert (tmp_path / "chroma_svc.py").exists()
        assert not (tmp_path / "globex_svc.py").exists()
        assert "LIVE" in caplog.text
        assert "Files with content changes" in caplog.text
        assert "Files/dirs renamed" in caplog.text

    def test_summary_shows_zero_when_nothing_to_rename(self, tmp_path, caplog):
        _write(tmp_path / "clean.py", "def hello(): pass\n")
        with caplog.at_level(logging.INFO, logger="rename"):
            rc = self._run(["rename.py", str(tmp_path)])
        assert rc == 0
        assert "Files with content changes : 0" in caplog.text
        assert "Files/dirs renamed         : 0" in caplog.text
