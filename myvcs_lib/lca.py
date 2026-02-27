# -*- coding: utf-8 -*-
# Find Lowest Common Ancestor (LCA) between two commits by walking first parents.

from __future__ import annotations
from collections import deque
from .commit import parse_commit

def ancestors(root: str) -> set[str]:
    # Collect all ancestors (including root) by walking parent backward.
    seen: set[str] = set()
    q = deque([root])
    while q:
        oid = q.popleft()
        if oid in seen:
            continue
        seen.add(oid)
        meta = parse_commit(oid)
        parent = meta.get('parent')
        if parent:
            q.append(parent)
    return seen

def find_lca(a: str, b: str) -> str | None:
    # Return first common ancestor (if any) between a and b.
    A = ancestors(a)
    q = deque([b])
    seen: set[str] = set()
    while q:
        oid = q.popleft()
        if oid in seen:
            continue
        seen.add(oid)
        if oid in A:
            return oid
        meta = parse_commit(oid)
        parent = meta.get('parent')
        if parent:
            q.append(parent)
    return None
