"""Offline, read-only inventory of known Cubism model3 resource references."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import stat
import sys

ENTRY_LIMIT = 4 * 1024 * 1024
MAX_REFS = 10000
SCALARS = {"Moc", "Physics", "Pose", "DisplayInfo", "UserData"}
SUPPORTED = SCALARS | {"Textures", "Expressions", "Motions"}


class Invalid(ValueError):
    """A compact reason suitable for a local report."""


def components(value):
    if not isinstance(value, str) or not value or any(ord(c) < 32 for c in value):
        raise Invalid("empty or invalid reference")
    if any(c in value for c in ("\\", ":", "?", "#", "%")) or PureWindowsPath(value).drive:
        raise Invalid("unsupported path syntax or URI")
    parts = value.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise Invalid("reference outside portable path policy")
    return parts


@contextmanager
def open_member(root_fd, name):
    parts = components(name)
    directory = os.dup(root_fd)
    try:
        for part in parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        fd = os.open(parts[-1], flags, dir_fd=directory)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise Invalid("resource is not a regular file")
            yield stream
    finally:
        os.close(directory)


def fingerprint(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def consume(root_fd, name, json_entry=False):
    with open_member(root_fd, name) as f:
        before = os.fstat(f.fileno())
        if before.st_size == 0:
            raise Invalid("empty resource")
        h = hashlib.sha256()
        content = None
        if json_entry:
            if before.st_size > ENTRY_LIMIT:
                raise Invalid("entry exceeds 4 MiB")
            content = f.read(ENTRY_LIMIT + 1)
            h.update(content)
        else:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        if fingerprint(before) != fingerprint(os.fstat(f.fileno())):
            raise Invalid("resource changed during read")
    return {"path": name, "bytes": before.st_size, "sha256": h.hexdigest()}, content


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise Invalid("duplicate JSON key")
        obj[key] = value
    return obj


def references(doc):
    if not isinstance(doc, dict) or doc.get("Version") != 3:
        raise Invalid("expected model3 Version 3")
    refs = doc.get("FileReferences")
    if not isinstance(refs, dict) or not isinstance(refs.get("Moc"), str):
        raise Invalid("missing FileReferences.Moc")
    if set(refs) - SUPPORTED:
        raise Invalid("unhandled FileReferences field; manual review required")
    textures = refs.get("Textures")
    if not isinstance(textures, list) or not textures:
        raise Invalid("expected at least one texture")
    paths = [refs[k] for k in sorted(refs.keys() & SCALARS)] + textures
    expressions = refs.get("Expressions", [])
    motions = refs.get("Motions", {})
    if not isinstance(expressions, list) or not isinstance(motions, dict):
        raise Invalid("invalid expression or motion collection")
    for entry in expressions:
        if not isinstance(entry, dict) or not entry.get("File"):
            raise Invalid("missing expression file")
        paths.append(entry["File"])
    for group in motions.values():
        if not isinstance(group, list):
            raise Invalid("invalid motion group")
        for entry in group:
            if not isinstance(entry, dict) or not entry.get("File"):
                raise Invalid("missing motion file")
            paths.append(entry["File"])
            if "Sound" in entry:
                paths.append(entry["Sound"])
    if len(paths) > MAX_REFS:
        raise Invalid("too many references")
    for p in paths:
        components(p)
    return sorted(set(paths))


def audit(entry):
    if not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
        raise Invalid("secure local file opening unavailable; use a POSIX host")
    if not entry.name.endswith(".model3.json"):
        raise Invalid("expected a .model3.json entry")
    root_fd = os.open(entry.parent.resolve(strict=True), os.O_RDONLY | os.O_DIRECTORY)
    try:
        model, raw = consume(root_fd, entry.name, True)
        paths = references(json.loads(raw, object_pairs_hook=unique_object))
        if entry.name in paths:
            raise Invalid("entry references itself")
        files = [model]
        for p in paths:
            try:
                row, _ = consume(root_fd, p)
            except OSError as e:
                raise Invalid(f"unreadable regular resource: {p} (errno {e.errno})") from e
            files.append(row)
        files.sort(key=lambda row: row["path"])
        canonical = json.dumps(files, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        return {"scope": "referenced-file inventory", "status": "passed", "files": files,
                "inventory_sha256": hashlib.sha256(canonical).hexdigest(),
                "native_save": "unobserved", "sdk_export": "unobserved", "viewer": "unobserved"}
    finally:
        os.close(root_fd)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entry", type=Path, help="model3 entry within the selected export folder")
    args = parser.parse_args(argv)
    try:
        result = audit(args.entry)
    except (Invalid, OSError, UnicodeError, ValueError, RecursionError) as exc:
        reason = str(exc) if isinstance(exc, Invalid) else type(exc).__name__
        result = {"scope": "referenced-file inventory", "status": "failed", "reason": reason}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
