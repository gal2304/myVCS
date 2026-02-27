# -*- coding: utf-8 -*-

from pathlib import Path
from myvcs_lib.objects import init_repo
from myvcs_lib.index import add_paths, load_index, show_status

def test_add_and_status(capsys, tmp_path):
    init_repo()

    # working files
    a = tmp_path / "a.txt"
    a.write_text("hello", encoding="utf-8")
    add_paths([a])

    idx = load_index()
    basenames = {Path(k).name for k in idx.keys()}
    assert "a.txt" in basenames

    show_status()
    out = capsys.readouterr().out
    assert "Staged files:" in out

def test_ignore_patterns_skip_files(tmp_path, capsys):
    init_repo()

    # set up files and ignore patterns
    (tmp_path / ".myvcsignore").write_text("*.log\nbuild/\n", encoding="utf-8")
    good = tmp_path / "keep.txt"
    bad1 = tmp_path / "debug.log"
    build_dir = tmp_path / "build"
    build_dir.mkdir()
    bad2 = build_dir / "artifact.bin"

    good.write_text("ok", encoding="utf-8")
    bad1.write_text("should be ignored", encoding="utf-8")
    bad2.write_text("ignored dir", encoding="utf-8")

    # add everything in one go (on the directory)
    add_paths([tmp_path])

    idx = load_index()
    basenames = {Path(k).name for k in idx.keys()}
    # only keep.txt is staged
    assert "keep.txt" in basenames
    assert "debug.log" not in basenames
    assert "artifact.bin" not in basenames

    out = capsys.readouterr().out
    # "ignored:" should appear at least once
    assert "ignored:" in out
