"""Offline distribution check; temp files only, no sibling checkout required."""
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.kb.check_shared import BUNDLE, SOURCE, compare


class CheckSharedTest(unittest.TestCase):
    def test_standalone_copy_and_drift(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertEqual(len(compare(root)), len(BUNDLE))
            for name in BUNDLE:
                copy = root / "scripts/kb" / name
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(SOURCE / name, copy)
            self.assertEqual(compare(root), [])
            copy.write_text("local edit", encoding="utf-8")
            self.assertEqual(len(compare(root)), 1)
            self.assertEqual(copy.read_text(encoding="utf-8"), "local edit")

    def test_does_not_accept_source_as_consumer(self):
        self.assertEqual(len(compare(SOURCE.parents[1])), len(BUNDLE))
