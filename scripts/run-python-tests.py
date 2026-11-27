"""Run a project's unittest suite, optionally using isolated dependencies prepared locally."""
import argparse
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--project", type=int, choices=(1, 3), required=True)
args = parser.parse_args()
project = {1: "code-smells-project", 3: "task-manager-api"}[args.project]
runtime = root / f".runtime/python-p{args.project}"
if runtime.exists():
    sys.path.insert(0, str(runtime))
sys.path.insert(0, str(root / project))
suite = unittest.defaultTestLoader.discover(str(root / project / "tests"), pattern="test_*.py")
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
