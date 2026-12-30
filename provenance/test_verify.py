"""Synthetic local tests; neither participants nor study results."""
import copy
from hashlib import sha1, sha256
from pathlib import Path
import subprocess
import tempfile
import unittest

from verify import validate, verify


def record(path, data):
    return {"path": path, "bytes": len(data),
            "git_blob_sha1": sha1(f"blob {len(data)}\0".encode() + data).hexdigest(),
            "sha256": sha256(data).hexdigest()}


class TestVerifier(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = "An objection remains open.\n".encode()
        (self.root / "note.md").write_bytes(self.data)
        self.manifest = {"schema": "research-provenance-snapshot-v1",
                         "repository": {"commit": "a" * 40, "tree": "b" * 40},
                         "files": [record("note.md", self.data)]}

    def by_directory(self):
        return verify(self.manifest, directory=self.root)

    def test_original_bytes(self):
        self.assertEqual(self.by_directory()["matched"], 1)

    def test_same_length_altered_bytes(self):
        (self.root / "note.md").write_bytes(self.data.replace(b"open", b"shut"))
        self.assertEqual(self.by_directory()["matched"], 0)

    def test_missing_file(self):
        (self.root / "note.md").unlink()
        self.assertEqual(self.by_directory()["matched"], 0)

    def test_changed_line_endings(self):
        (self.root / "note.md").write_bytes(self.data.replace(b"\n", b"\r\n"))
        self.assertEqual(self.by_directory()["matched"], 0)

    def test_incorrect_sha256(self):
        self.manifest["files"][0]["sha256"] = "0" * 64
        self.assertEqual(self.by_directory()["matched"], 0)

    def test_symlink_not_allowed(self):
        (self.root / "note.md").rename(self.root / "other.md")
        (self.root / "note.md").symlink_to(self.root / "other.md")
        self.assertEqual(self.by_directory()["matched"], 0)

    def test_unsafe_paths(self):
        for path in ("../note.md", "/note.md", "x/../note.md", ".git/config", "a:b", "a//b", "a\\b"):
            with self.subTest(path=path):
                self.manifest["files"][0]["path"] = path
                with self.assertRaises(ValueError):
                    validate(self.manifest)

    def test_duplicate_path_rejected(self):
        self.manifest["files"].append(copy.deepcopy(self.manifest["files"][0]))
        with self.assertRaises(ValueError):
            validate(self.manifest)

    def test_false_size_rejected(self):
        self.manifest["files"][0]["bytes"] = True
        with self.assertRaises(ValueError):
            validate(self.manifest)

    def test_invalid_commit_rejected(self):
        self.manifest["repository"]["commit"] = "--help"
        with self.assertRaises(ValueError):
            validate(self.manifest)

    def test_git_pinned_bytes_and_tree(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.root), *args], stderr=subprocess.DEVNULL).decode().strip()
        git("init", "-q")
        git("add", "note.md")
        git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "Synthetic fixture")
        self.manifest["repository"].update(commit=git("rev-parse", "HEAD"), tree=git("rev-parse", "HEAD^{tree}"))
        (self.root / "note.md").write_bytes(b"Changed working copy")
        self.assertEqual(verify(self.manifest, repo=self.root)["matched"], 1)
        self.manifest["repository"]["tree"] = "0" * 40
        with self.assertRaises(ValueError):
            verify(self.manifest, repo=self.root)


if __name__ == "__main__":
    unittest.main()
