# -*- coding: utf-8 -*-
# Unified diff for working/index/commit comparisons using difflib.

from __future__ import annotations
from pathlib import Path
from difflib import unified_diff
from .index import load_index
from .objects import read_object
from .commit import parse_commit
from .tree import read_tree
from .refs import resolve_ref_to_oid

def text_or_binary(data: bytes):
    # Try to decode as UTF-8; if NUL or decode error – treat as binary.
    if b'\0' in data:
        return None, True
    try:
        return data.decode('utf-8'), False
    except UnicodeDecodeError:
        return None, True

def run_diff(ref1: str | None, ref2: str | None) -> None:
    # Print unified diff.
    # - No args: working vs index
    # - One arg: working vs that ref
    # - Two args: ref1 vs ref2
    if ref1 is None and ref2 is None:
        _diff_working_vs_index()
    elif ref1 is not None and ref2 is None:
        _diff_working_vs_ref(ref1)
    else:
        _diff_ref_vs_ref(ref1, ref2)

def _diff_working_vs_index():
    idx = load_index()
    for path_str, entry in idx.items():
        p = Path(path_str)
        left = p.read_bytes() if p.exists() else b''
        right_kind, right = read_object(entry['oid'])
        if right_kind != 'blob':
            continue
        ltext, lbin = text_or_binary(left)
        rtext, rbin = text_or_binary(right)
        if lbin or rbin:
            print(f"Binary file changed: {path_str}")
            continue
        for line in unified_diff(rtext.splitlines(True), ltext.splitlines(True),
                                 fromfile=f"index:{path_str}", tofile=f"work:{path_str}"):
            print(line, end='')

def _read_tree_texts(ref: str) -> dict[str, str]:
    # Build path->text map from commit/branch (skip binary).
    oid = resolve_ref_to_oid(ref)
    meta = parse_commit(oid)
    tree = read_tree(meta['tree'])
    out: dict[str, str] = {}
    for path_str, entry in tree.items():
        kind, data = read_object(entry['oid'])
        if kind != 'blob':
            continue
        text, isbin = text_or_binary(data)
        if not isbin:
            out[path_str] = text
    return out

def _diff_working_vs_ref(ref: str):
    right = _read_tree_texts(ref)
    left = {p: Path(p).read_text('utf-8') if Path(p).exists() else '' for p in right}
    for path in sorted(set(left) | set(right)):
        l = left.get(path, '')
        r = right.get(path, '')
        for line in unified_diff(r.splitlines(True), l.splitlines(True),
                                 fromfile=f"{ref}:{path}", tofile=f"work:{path}"):
            print(line, end='')

def _diff_ref_vs_ref(ref1: str, ref2: str):
    left = _read_tree_texts(ref1)
    right = _read_tree_texts(ref2)
    for path in sorted(set(left) | set(right)):
        l = left.get(path, '')
        r = right.get(path, '')
        for line in unified_diff(l.splitlines(True), r.splitlines(True),
                                 fromfile=f"{ref1}:{path}", tofile=f"{ref2}:{path}"):
            print(line, end='')
