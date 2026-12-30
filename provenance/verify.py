#!/usr/bin/env python3
"""Read-only verifier for research-provenance-snapshot-v1 records.

No network access, installation or submission. The caller supplies a trusted
manifest and either a local Git repository or a directory of exact blob bytes.
"""
import argparse
from hashlib import sha1, sha256
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")


def validate(manifest):
    if not isinstance(manifest, dict) or manifest.get("schema") != "research-provenance-snapshot-v1":
        raise ValueError("unsupported manifest schema")
    repo = manifest.get("repository")
    if not isinstance(repo, dict):
        raise ValueError("missing repository metadata")
    for label in ("commit", "tree"):
        if not isinstance(repo.get(label), str) or not HEX40.fullmatch(repo[label]):
            raise ValueError(f"invalid repository {label}")
    files = manifest.get("files")
    if not isinstance(files, list) or not files:
        raise ValueError("manifest has no files")
    seen = set()
    for entry in files:
        if not isinstance(entry, dict):
            raise ValueError("invalid file record")
        path = entry.get("path")
        if (not isinstance(path, str) or not path or "\\" in path
                or any(ord(c) < 32 for c in path)
                or any(part in ("", ".", "..", ".git") for part in path.split("/"))
                or PurePosixPath(path).is_absolute() or ":" in path):
            raise ValueError("unsafe file path")
        if path in seen:
            raise ValueError(f"duplicate file path: {path}")
        seen.add(path)
        if type(entry.get("bytes")) is not int or entry["bytes"] < 0:
            raise ValueError(f"invalid byte length: {path}")
        for field, pattern in (("git_blob_sha1", HEX40), ("sha256", HEX64)):
            if not isinstance(entry.get(field), str) or not pattern.fullmatch(entry[field]):
                raise ValueError(f"invalid {field}: {path}")
    return repo, files


def git(repo, *args):
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=False)
    if proc.returncode:
        raise ValueError(f"git could not read the requested object (exit {proc.returncode})")
    return proc.stdout


def read_directory(directory, path, expected):
    root = directory.resolve(strict=True)
    current = root
    for part in PurePosixPath(path).parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("symbolic links are not accepted")
    if not current.is_file() or current.resolve().parent != current.parent.resolve():
        raise ValueError("not a regular file")
    if current.stat().st_size != expected:
        raise ValueError("byte length mismatch")
    return current.read_bytes()


def verify(manifest, *, repo=None, directory=None):
    if (repo is None) == (directory is None):
        raise ValueError("choose exactly one verification source")
    meta, files = validate(manifest)
    if repo is not None:
        commit = git(repo, "rev-parse", "--verify", meta["commit"] + "^{commit}").decode("ascii").strip()
        tree = git(repo, "rev-parse", "--verify", meta["commit"] + "^{tree}").decode("ascii").strip()
        if (commit, tree) != (meta["commit"], meta["tree"]):
            raise ValueError("pinned commit or tree does not match")
    results = []
    for entry in files:
        path = entry["path"]
        try:
            if repo is not None:
                data = git(repo, "cat-file", "blob", meta["commit"] + ":" + path)
            else:
                data = read_directory(Path(directory), path, entry["bytes"])
            if len(data) != entry["bytes"]:
                raise ValueError("byte length mismatch")
            blob_hash = sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
            if blob_hash != entry["git_blob_sha1"]:
                raise ValueError("Git blob digest mismatch")
            if sha256(data).hexdigest() != entry["sha256"]:
                raise ValueError("SHA-256 mismatch")
            results.append({"path": path, "status": "match"})
        except (ValueError, OSError) as error:
            results.append({"path": path, "status": "not verified", "reason": str(error)})
    return {
        "source": "pinned local Git objects" if repo is not None else "local exact-byte directory; commit/tree not independently checked",
        "commit": meta["commit"],
        "matched": sum(item["status"] == "match" for item in results),
        "total": len(results),
        "files": results,
        "limit": "Byte matches only. No signature, independent timestamp, ownership, agreement, truth, or reuse permission is established.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--repo", type=Path, help="existing local clone; defaults to current directory")
    source.add_argument("--directory", type=Path, help="directory of exact bytes, not rendered pages")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        result = verify(manifest, repo=(args.repo or Path.cwd()) if args.directory is None else None,
                        directory=args.directory)
    except (ValueError, OSError, UnicodeError) as error:
        print(json.dumps({"status": "invalid or unavailable", "error": str(error)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["matched"] == result["total"] else 1


if __name__ == "__main__":
    sys.exit(main())
