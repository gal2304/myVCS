# -*- coding: utf-8 -*-
# Branch/HEAD management and checkout logic (with overwrite safety).
# Manages branches, HEAD updates, and materializing trees to disk.

from __future__ import annotations
from pathlib import Path
from .objects import VCS_DIR, REFS_DIR, HEAD_FILE
from .commit import get_HEAD_oid, parse_commit
from .tree import materialize_tree

def list_branches() -> None:
    # List branches and mark current one with asterisk.
    current_name = current_branch_name()
    for ref in sorted(REFS_DIR.glob('*')):
        name = ref.name
        mark = '*' if name == current_name else ' '
        print(f"{mark} {name}")

def create_branch(name: str) -> None:
    # Create new branch pointing at current HEAD.
    head = get_HEAD_oid()
    (REFS_DIR / name).write_text((head or '') + '\n')
    print(f"branch '{name}' created at {head[:7] if head else 'empty'}")

def current_branch_name() -> str | None:
    # Current branch name if HEAD is symbolic; else None.
    head = HEAD_FILE.read_text().strip()
    if head.startswith('ref: refs/heads/'):
        return head.split('/')[-1]
    return None

def resolve_ref_to_oid(ref: str) -> str | None:
    # Resolve branch name or given OID to a valid OID.
    path = REFS_DIR / ref
    if path.exists():
        txt = path.read_text().strip()
        return txt or None
    return ref  # assume user provided raw OID

def has_uncommitted_changes() -> bool:
    # Naive check: if any file in working dir differs from index – block checkout.
    from .index import load_index, write_object
    idx = load_index()
    for path_str, entry in idx.items():
        p = Path(path_str)
        if not p.exists():
            return True
        if write_object('blob', p.read_bytes()) != entry['oid']:
            return True
    return False

def checkout_ref(ref: str) -> bool:
    # Switch to target (branch/commit) and materialize its tree to working dir.
    # Returns True on success, False if refused due to uncommitted changes.
    if has_uncommitted_changes():
        print('Refusing to checkout: you have uncommitted changes. Commit or stash first.')
        return False
    target_oid = resolve_ref_to_oid(ref)
    if not target_oid:
        print(f"Unknown ref: {ref}")
        return False
    meta = parse_commit(target_oid)
    tree_oid = meta['tree']
    materialize_tree(tree_oid)
    branch_file = REFS_DIR / ref
    if branch_file.exists():
        HEAD_FILE.write_text(f'ref: refs/heads/{ref}\n')
        print(f"Switched to branch '{ref}'")
    else:
        HEAD_FILE.write_text(target_oid + '\n')
        print(f"Note: switching to detached HEAD at {target_oid[:7]}")
    return True
