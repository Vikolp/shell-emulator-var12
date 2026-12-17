import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.vfs import VFS


class VFSTest(unittest.TestCase):
    def test_snapshot(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            file = root / "текст"
            file.write_bytes(b"abc")
            fs = VFS(root)
            digest = fs.digest()
            self.assertEqual(digest, VFS(root).digest())
            file.write_bytes(b"xyz")
            self.assertEqual(fs.nodes["/текст"], b"abc")
            self.assertNotEqual(digest, VFS(root).digest())

    def test_invalid(self):
        for path in ("README.md", "missing"):
            with self.assertRaises(ValueError):
                VFS(Path(path))

    def test_empty(self):
        self.assertEqual(VFS().nodes, {"/": None})
