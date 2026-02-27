# -*- coding: utf-8 -*-
# Commit creation, parsing, and log printing.
# Creates commits from plain text, updates HEAD, and prints history.

from __future__ import annotations
import time
from typing import Iterator
from .objects import write_object, read_object
from .objects import HEAD_FILE, REFS_DIR

def current_ref_path():
    # Return branch path if HEAD is symbolic; else None (detached HEAD).
    head = HEAD_FILE.read_text().strip()
    if head.startswith('ref: '):
        return (HEAD_FILE.parent / head[5:])
    return None

def get_HEAD_oid() -> str | None:
    # Commit OID that HEAD points to (or None if no commits).
    p = current_ref_path()
    if p is None:
        txt = HEAD_FILE.read_text().strip()
        return txt or None
    if not p.exists():
        return None
    txt = p.read_text().strip()
    return txt or None

def update_HEAD(oid: str) -> None:
    # Advance HEAD/branch to new OID.
    p = current_ref_path()
    if p is None:
        HEAD_FILE.write_text(oid + '\n')
    else:
        p.write_text(oid + '\n')

def build_commit_payload(tree_oid: str, message: str, author: str, parent: str | None) -> bytes:
    # Build commit text with headers and message line.
    ts = int(time.time())
    lines: list[str] = [
        f"tree {tree_oid}",
        *( [f"parent {parent}"] if parent else [] ),
        f"author {author} {ts}",
        f"committer {author} {ts}",
        "",
        message,
        "",
    ]
    return ('\n'.join(lines)).encode('utf-8')

def commit(message: str, author: str) -> str:
    # Create commit from index, write it, and advance HEAD.
    from .index import load_index
    from .tree import write_tree_from_index
    idx = load_index()
    tree_oid = write_tree_from_index(idx)
    parent = get_HEAD_oid()
    payload = build_commit_payload(tree_oid, message, author, parent)
    oid = write_object('commit', payload)
    update_HEAD(oid)
    print(f"[commit {oid[:7]}] {message}")
    return oid

def parse_commit(oid: str) -> dict:
    # Parse commit into dict (tree, parent?, message).
    kind, data = read_object(oid)
    if kind != 'commit':
        raise RuntimeError('not a commit object')
    text = data.decode('utf-8')
    lines = text.splitlines()
    d: dict = {}
    for i, line in enumerate(lines):
        if line.startswith('tree '):
            d['tree'] = line.split(' ', 1)[1]
        elif line.startswith('parent '):
            d['parent'] = line.split(' ', 1)[1]
        elif line == '':
            d['message'] = '\n'.join(lines[i+1:]).strip()
            break
    return d

def iter_commits_from(oid: str | None) -> Iterator[str]:
    # Iterate commits backward via parent to root.
    while oid:
        yield oid
        meta = parse_commit(oid)
        oid = meta.get('parent')

def print_log() -> None:
    # Print commit history from current HEAD.
    head = get_HEAD_oid()
    if not head:
        print('No commits yet.')
        return
    for oid in iter_commits_from(head):
        meta = parse_commit(oid)
        parent = meta.get('parent')
        print(f"commit {oid}")
        if parent:
            print(f"Parent: {parent}")
        print(f"\n    {meta.get('message','').replace('\n','\n    ')}\n")
