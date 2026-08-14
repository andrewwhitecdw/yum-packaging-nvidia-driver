import subprocess
import sys

import pytest

SCRIPT = "parse-supported-gpus.py"

def test_missing_args_exit_nonzero():
    result = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True)
    assert result.returncode != 0
