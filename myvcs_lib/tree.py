# -*- coding: utf-8 -*-
# Tree write/read.
# Simply: tree is JSON map from path to {mode, oid} – snapshot of the index.

from __future__ import annotations
import json
from pathlib import Path
from .objects import write_object, read_object

def write_tree_from_index(idx: dict) -> str:
    # Serialize index to tree object and return its OID.
    payload = json.dumps(idx, sort_keys=True, ensure_ascii=False).encode('utf-8')
    return write_object('tree', payload)

def read_tree(oid: str) -> dict:
    # Load tree object into a Python dict.
    kind, payload = read_object(oid)
    if kind != 'tree':
        raise RuntimeError('not a tree object')
    return json.loads(payload.decode('utf-8'))

def materialize_tree(oid: str, cwd: Path = Path('.')) -> None:
    # Expand tree into working directory (assumes no overwrite of unsaved changes).
    snapshot = read_tree(oid)
    for path_str, entry in snapshot.items():
        p = Path(path_str)
        p.parent.mkdir(parents=True, exist_ok=True)
        kind, data = read_object(entry['oid'])
        if kind != 'blob':
            raise RuntimeError('tree references non-blob object')
        p.write_bytes(data)
