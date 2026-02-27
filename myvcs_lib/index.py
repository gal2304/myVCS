# -*- coding: utf-8 -*-
# Staging index handling and add logic (with .myvcsignore support).
# Index is a path -> {mode, oid} map used to build the tree on commit.

from __future__ import annotations
import json
import os
from pathlib import Path
from .objects import INDEX_FILE, write_object
from .ignore import load_ignore_patterns, is_ignored   # use shared ignore helpers

def load_index() -> dict:
    # Load index from disk (returns empty dict if missing).
    if not INDEX_FILE.exists():
        return {}
    return json.loads(INDEX_FILE.read_text() or '{}')

def save_index(idx: dict) -> None:
    # Save index back to disk as readable JSON.
    INDEX_FILE.write_text(json.dumps(idx, indent=2, ensure_ascii=False))

def add_paths(paths: list[Path]) -> None:
    # Add files/dirs to index: create blobs and update entries.
    idx = load_index()
    patterns = load_ignore_patterns()
    for p in paths:
        if p.is_dir():                                   # recurse
            for root, _, files in os.walk(p):
                for name in files:
                    add_paths([Path(root) / name])
            continue
        if not p.exists():                               # warn on missing path
            print(f"warning: path not found: {p}")
            continue
        if is_ignored(p, patterns):                      # skip ignored files
            print(f"ignored: {p}")
            continue
        data = p.read_bytes()                            # read file content
        oid  = write_object('blob', data)                # write blob and get OID
        mode = oct((p.stat().st_mode) & 0o100777)        # basic mode/permissions
        idx[str(p)] = {"mode": mode, "oid": oid}         # update index
        print(f"add {p} -> {oid[:7]}")                   # user feedback
    save_index(idx)                                      # persist index

def show_status() -> None:
    # Show basic status: staged files and what changed since add.
    idx = load_index()
    if not idx:
        print('No files staged. Use "myvcs add <path>"')
        return
    changed: list[str] = []
    missing: list[str] = []
    for path_str, entry in idx.items():
        p = Path(path_str)
        if not p.exists():
            missing.append(path_str)
            continue
        current_oid = write_object('blob', p.read_bytes())  # current hash
        if current_oid != entry['oid']:
            changed.append(path_str)
    print('Staged files:')
    for p in idx:
        print(f"  {p}")
    if changed:
        print('\nModified since add:')
        for p in changed:
            print(f"  {p}")
    if missing:
        print('\nMissing (deleted):')
        for p in missing:
            print(f"  {p}")
