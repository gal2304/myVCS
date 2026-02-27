# 3-way merge (base/ours/theirs) with conflict markers.
# Merges per-file text; binary treated as conflict for manual resolution.

from __future__ import annotations
from pathlib import Path
from .refs import resolve_ref_to_oid
from .commit import get_HEAD_oid, parse_commit
from .tree import read_tree
from .objects import read_object
from .lca import find_lca

MARK_START = '<<<<<<< ours'     # conflict start
MARK_MID   = '======='          # separator
MARK_END   = '>>>>>>> theirs'   # conflict end

def _blob_text(oid: str):
    # Load blob and return (text, is_binary).
    if not oid:
        return "", False
    kind, data = read_object(oid)
    if kind != 'blob':
        return None, True
    if b'\0' in data:
        return None, True
    try:
        return data.decode('utf-8'), False
    except UnicodeDecodeError:
        return None, True

def _three_way(base: str | None, ours: str | None, theirs: str | None):
    # 3-way text merge. Returns (merged text, is_conflict).
    base_text, _   = _blob_text(base)   if base   else ("", False)
    ours_text, ob  = _blob_text(ours)   if ours   else ("", False)
    theirs_text, tb= _blob_text(theirs) if theirs else ("", False)
    if ob or tb:
        return None, True  # binary → manual conflict

    # trivial cases
    if base_text == theirs_text:
        return ours_text, False
    if base_text == ours_text:
        return theirs_text, False
    if ours_text == theirs_text:
        return ours_text, False

    # conflict – return both sides with markers
    merged = f"{MARK_START}\n{ours_text}\n{MARK_MID}\n{theirs_text}\n{MARK_END}\n"
    return merged, True

def run_merge(ref: str) -> bool:
    # Merge 'ref' into current HEAD.
    # Returns True if no conflicts, False if any (user resolves manually).
    head = get_HEAD_oid()
    if not head:
        print('Nothing to merge into (current branch is empty).')
        return False
    target = resolve_ref_to_oid(ref)
    if not target:
        print(f'Unknown ref: {ref}')
        return False

    base = find_lca(head, target)  # find common ancestor
    if not base:
        print('No common ancestor found; treating as full add of the other branch.')

    # load trees
    base_tree = read_tree(parse_commit(base)['tree']) if base else {}
    ours_tree = read_tree(parse_commit(head)['tree'])
    their_tree= read_tree(parse_commit(target)['tree'])

    # union of all paths
    all_paths = set(base_tree) | set(ours_tree) | set(their_tree)

    conflicts: list[str] = []
    for path in sorted(all_paths):
        base_entry  = base_tree.get(path)
        ours_entry  = ours_tree.get(path)
        their_entry = their_tree.get(path)

        base_oid  = base_entry['oid']  if base_entry  else None
        ours_oid  = ours_entry['oid']  if ours_entry  else None
        their_oid = their_entry['oid'] if their_entry else None

        # merge single file
        merged_text, conflicted = _three_way(base_oid, ours_oid, their_oid)
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)

        if merged_text is None:  # binary or error – mark as conflict
            conflicts.append(path)
            ours_text, _ = _blob_text(ours_oid) if ours_oid else ("", False)
            theirs_text,_= _blob_text(their_oid) if their_oid else ("", False)
            merged_text = f"{MARK_START}\n{(ours_text or '')}\n{MARK_MID}\n{(theirs_text or '')}\n{MARK_END}\n"

        p.write_text(merged_text, encoding='utf-8')  # write result to working file
        if conflicted:
            conflicts.append(path)

    if conflicts:
        print('Merge completed with conflicts in:')
        for c in conflicts:
            print(f"  {c}")
        print('Resolve files, then run: myvcs add <paths> && myvcs commit -m \"merge <ref>\"')
        return False

    print('Merge completed without conflicts. Stage and commit to finalize.')
    return True
