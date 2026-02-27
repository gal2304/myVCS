# -*- coding: utf-8 -*-
"""
myvcs_lib package – contains all version control system logic.
Main modules:
- objects.py : blob/tree/commit storage (on-disk objects)
- index.py   : staging area management
- tree.py    : building and reading snapshot trees
- commit.py  : creating and reading commits
- refs.py    : branch and HEAD management
- diff.py    : computing diffs between versions
- lca.py     : finding Lowest Common Ancestor for merges
- merge.py   : performing merge and conflict resolution
- ignore.py  : reading .myvcsignore patterns
"""
