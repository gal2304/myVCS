# -*- coding: utf-8 -*-
# Pytest config: each test runs in a clean temp dir with correct PYTHONPATH.

import os
import sys
from pathlib import Path
import pytest

@pytest.fixture(autouse=True)
def temp_cwd(tmp_path):
    """
    Run each test in a temp directory and add project root to PYTHONPATH
    so that `from myvcs_lib import ...` works.
    """
    proj_root = Path(__file__).resolve().parents[1]   # project root
    sys.path.insert(0, str(proj_root))
    old = os.getcwd()
    os.chdir(tmp_path)
    try:
        yield tmp_path
    finally:
        os.chdir(old)
        if str(proj_root) in sys.path:
            sys.path.remove(str(proj_root))
