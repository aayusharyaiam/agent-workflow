#!/usr/bin/env python3
"""Shared helpers for the portable skill/rule bundle. Standard library only."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import shutil

SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv'}
SKIP_NAMES = {'.DS_Store'}
SAFE_NAME = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]*$')
SECRET_PATTERNS = (
    ('private-key', re.compile(r'-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----')),
    ('aws-access-key', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('github-token', re.compile(r'\bgh[pousr]_[A-Za-z0-9]{20,}\b')),
    ('github-fine-grained-token', re.compile(r'\bgithub_pat_[A-Za-z0-9_]{20,}\b')),
    ('openai-key', re.compile(r'\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{32,}\b')),
    ('anthropic-key', re.compile(r'\bsk-ant-[A-Za-z0-9_-]{20,}\b')),
    ('slack-token', re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{10,}\b')),
    ('google-api-key', re.compile(r'\bAIza[0-9A-Za-z_-]{35}\b')),
    ('gitlab-token', re.compile(r'\bglpat-[A-Za-z0-9_-]{20,}\b')),
    ('stripe-key', re.compile(r'\bsk_live_[A-Za-z0-9]{20,}\b')),
)


def sensitive(path: Path) -> bool:
    """Match the same credential-like filenames excluded from commit review."""
    name = path.name.lower()
    return (
        (name.startswith('.env') and not name.endswith(('.example', '.sample', '.template')))
        or name in {'credentials.json', 'auth.json', 'id_rsa', 'id_ed25519'}
        or name.endswith(('.pem', '.key', '.p12', '.pfx'))
    )


def secret_content_match(path: Path) -> str | None:
    """Return a credential pattern label when a file contains a high-confidence secret."""
    try:
        text = Path(path).read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return None
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            return label
    return None


def normalize_name(raw: str, fallback: str) -> str:
    raw = raw.strip().strip('"\'').strip()
    if SAFE_NAME.match(raw):
        return raw
    cleaned = re.sub(r'[^A-Za-z0-9_.-]+', '-', raw or fallback).strip('-')
    if not cleaned:
        cleaned = re.sub(r'[^A-Za-z0-9_.-]+', '-', fallback).strip('-') or 'skill'
    return cleaned


def iter_skill_files(root: Path) -> tuple[list[Path], list[tuple[str, str]]]:
    """Return non-sensitive regular files and skipped entries inside a skill tree."""
    files: list[Path] = []
    skipped: list[tuple[str, str]] = []
    root = Path(root)
    if not root.is_dir():
        return files, skipped
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        base = Path(dirpath)
        kept: list[str] = []
        for name in sorted(dirnames):
            path = base / name
            if name in SKIP_DIRS or path.is_symlink():
                skipped.append(('skipped_dir', path.relative_to(root).as_posix()))
                continue
            kept.append(name)
        dirnames[:] = kept
        for name in sorted(filenames):
            path = base / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                skipped.append(('symlink', rel))
                continue
            if name in SKIP_NAMES or name.endswith('.pyc'):
                continue
            if sensitive(path):
                skipped.append(('sensitive', rel))
                continue
            secret_label = secret_content_match(path)
            if secret_label:
                skipped.append((f'secret_content:{secret_label}', rel))
                continue
            files.append(path)
    return files, skipped


def tree_sha256(root: Path) -> str:
    """Deterministic digest over the bundle-eligible files in a skill directory."""
    root = Path(root)
    files, _ = iter_skill_files(root)
    digest = hashlib.sha256()
    for path in files:
        rel = path.relative_to(root).as_posix().encode()
        data = path.read_bytes()
        digest.update(rel)
        digest.update(b'\0')
        digest.update(len(data).to_bytes(8, 'big'))
        digest.update(data)
    return digest.hexdigest()


def copy_skill_files(root: Path, destination: Path) -> tuple[int, int]:
    """Copy only bundle-eligible files, preserving file mode and modification time."""
    files, _ = iter_skill_files(root)
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    total = 0
    for path in files:
        rel = path.relative_to(root)
        target = destination / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        total += target.stat().st_size
    return len(files), total


def file_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
