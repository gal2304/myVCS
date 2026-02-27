# -*- coding: utf-8 -*-
# Shared ignore helpers for use across modules (e.g. index, status).

from __future__ import annotations
from pathlib import Path
from fnmatch import fnmatch  # glob-style pattern matching

def load_ignore_patterns(cwd: Path = Path('.')) -> list[str]:
    """
    Read ignore patterns from .myvcsignore (if present) and return list.
    Example patterns: *.log, build/, dist/**, tmp_*
    """
    ignore_file = cwd / '.myvcsignore'
    if not ignore_file.exists():
        return []
    patterns: list[str] = []
    for line in ignore_file.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        patterns.append(line)
    return patterns

def is_ignored(path: Path, patterns: list[str], root: Path = Path('.')) -> bool:
    """
    Check if path matches any of the patterns.
    Check is relative to root: if path is '/proj/a/b.txt' and root '/proj' → check 'a/b.txt'.
    """
    rel = str(path.relative_to(root))
    return any(fnmatch(rel, pat) for pat in patterns)
