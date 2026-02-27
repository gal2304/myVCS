# -*- coding: utf-8 -*-

from pathlib import Path
from myvcs_lib.objects import init_repo, HEAD_FILE
from myvcs_lib.index import add_paths
from myvcs_lib.commit import commit, get_HEAD_oid
from myvcs_lib.refs import create_branch, list_branches, checkout_ref

def test_branch_and_checkout(capsys, tmp_path):
    init_repo()

    # first commit
    f = tmp_path / "a.txt"
    f.write_text("hello", encoding="utf-8")
    add_paths([f])
    c1 = commit("first", "You <you@example.com>")
    assert get_HEAD_oid() == c1

    # create branch and check it is listed
    create_branch("feature")
    list_branches()
    out = capsys.readouterr().out
    assert "feature" in out

    # switch to feature branch
    ok = checkout_ref("feature")
    assert ok
    # HEAD should point to branch (not detached)
    assert HEAD_FILE.read_text().strip().endswith("refs/heads/feature")
