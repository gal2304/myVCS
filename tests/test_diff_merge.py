# -*- coding: utf-8 -*-

from pathlib import Path
from myvcs_lib.objects import init_repo
from myvcs_lib.index import add_paths
from myvcs_lib.commit import commit
from myvcs_lib.refs import create_branch, checkout_ref
from myvcs_lib.diff import run_diff
from myvcs_lib.merge import run_merge, MARK_START, MARK_END

def test_diff_and_merge_with_conflict(capsys, tmp_path):
    init_repo()

    # base commit on main
    f = tmp_path / "a.txt"
    f.write_text("line1\n", encoding="utf-8")
    add_paths([f])
    commit("base", "You <you@example.com>")

    # feature: change second line
    create_branch("feature")
    checkout_ref("feature")
    f.write_text("line1\nfeature\n", encoding="utf-8")
    add_paths([f])
    commit("feat change", "You <you@example.com>")

    # main: different second line
    checkout_ref("main")
    f.write_text("line1\nmain\n", encoding="utf-8")
    add_paths([f])
    commit("main change", "You <you@example.com>")

    # diff between main and feature
    run_diff("main", "feature")
    out = capsys.readouterr().out
    assert "@@" in out or "feature" in out or "main" in out

    # merge feature into main – expect conflict
    ok = run_merge("feature")
    assert ok is False
    merged_text = f.read_text(encoding="utf-8")
    assert MARK_START in merged_text and MARK_END in merged_text
