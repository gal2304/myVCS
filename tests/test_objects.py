# -*- coding: utf-8 -*-

from myvcs_lib.objects import init_repo, write_object, read_object, VCS_DIR, OBJ_DIR

def test_init_repo_creates_structure():
    assert not VCS_DIR.exists()
    init_repo()
    assert VCS_DIR.exists()
    assert OBJ_DIR.exists()
    # second init does not raise
    init_repo()

def test_write_and_read_blob_roundtrip():
    init_repo()
    data = b"hello blob"
    oid = write_object("blob", data)
    kind, payload = read_object(oid)
    assert kind == "blob"
    assert payload == data
