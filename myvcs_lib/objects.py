# -*- coding: utf-8 -*-
# Object storage and repository layout utilities.
# Stores blobs/trees/commits as zlib-compressed objects identified by content (SHA-1).

from __future__ import annotations
import hashlib                    # SHA-1 hashing
import zlib                       # compression
from pathlib import Path          # paths

# Repository paths (relative to current directory)
VCS_DIR = Path('.myvcs')                     # VCS metadata root
OBJ_DIR = VCS_DIR / 'objects'                # objects stored here
REFS_DIR = VCS_DIR / 'refs' / 'heads'        # branch refs stored here
HEAD_FILE = VCS_DIR / 'HEAD'                 # HEAD pointer (branch or OID)
INDEX_FILE = VCS_DIR / 'index'               # index file (JSON)
DEFAULT_BRANCH = 'main'                      # default branch name

def ensure_repo() -> None:
    # Raises if not inside a repository (no .myvcs).
    if not VCS_DIR.exists():
        raise RuntimeError('Not a myvcs repository (no .myvcs directory)')

def init_repo() -> None:
    # Initialize new repo – create directory structure and base files under .myvcs/.
    if VCS_DIR.exists():                      # already initialized – notify and exit
        print('Already initialized.')
        return
    OBJ_DIR.mkdir(parents=True, exist_ok=True)        # create objects/
    REFS_DIR.mkdir(parents=True, exist_ok=True)       # create refs/heads/
    (REFS_DIR / DEFAULT_BRANCH).write_text('')        # empty branch file
    HEAD_FILE.write_text(f'ref: refs/heads/{DEFAULT_BRANCH}\n')  # HEAD → main
    INDEX_FILE.write_text('{}')                        # empty index (JSON)
    print('Initialized empty myvcs repository in .myvcs/')

def sha1_hex(data: bytes) -> str:
    # Return SHA-1 hash in hex for given bytes.
    return hashlib.sha1(data).hexdigest()

def object_path(oid: str) -> Path:
    # Compute object file path from OID: 2-char directory + filename.
    return OBJ_DIR / oid[:2] / oid[2:]

def write_object(kind: str, payload: bytes) -> str:
    # Write object as b"kind <len>\0" + payload, compressed with zlib.
    # Returns OID (SHA-1 of uncompressed store).
    header = f"{kind} {len(payload)}\0".encode()       # build header
    store  = header + payload                          # header + content
    oid    = sha1_hex(store)                           # object id
    p      = object_path(oid)                          # destination path
    p.parent.mkdir(parents=True, exist_ok=True)        # create dirs as needed
    if not p.exists():                                 # avoid overwrite (dedup)
        p.write_bytes(zlib.compress(store))            # compress and write to disk
    return oid

def read_object(oid: str) -> tuple[str, bytes]:
    # Read object by OID and return (kind, payload).
    raw   = object_path(oid).read_bytes()              # read from disk
    store = zlib.decompress(raw)                       # decompress
    nul   = store.index(b'\0')                         # separator between header and payload
    header = store[:nul].decode()                      # text header
    kind, size_str = header.split(' ')                 # parse fields
    payload = store[nul+1:]                            # payload
    if len(payload) != int(size_str):                  # basic integrity check
        raise RuntimeError('corrupt object: size mismatch')
    return kind, payload
