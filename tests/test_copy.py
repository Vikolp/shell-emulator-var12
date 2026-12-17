import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.main import startup
from src.shell import Shell


class CopyTest(unittest.TestCase):
    def setUp(self):
        self.root = Path("examples/deep")
        self.shell = Shell(self.root)

    def test_isolation(self):
        fs = self.shell.vfs
        before = fs.digest()
        with redirect_stdout(io.StringIO()):
            startup(self.shell, Path("scenarios/copy.txt"))
        self.assertNotEqual(before, fs.digest())
        self.assertEqual(fs.nodes["/backup/copy.txt"], fs.nodes["/readme.txt"])
        key = "/backup/a/b/c/student/docs/report.txt"
        original = "/home/student/docs/report.txt"
        self.assertEqual(fs.nodes[key], fs.nodes[original])
        self.assertEqual(before, Shell(self.root).vfs.digest())
        self.assertFalse((self.root / "backup").exists())

    def test_errors(self):
        before = self.shell.vfs.digest()
        for line in ("cp", "mkdir", "mkdir home", "mkdir no/sub", "cp home x",
                     "cp -r home home/sub", "cp readme.txt /", "cp no x",
                     "cp readme.txt no/sub", "cp -r home readme.txt"):
            with self.subTest(line=line), self.assertRaises(ValueError):
                self.shell.execute(line)
        self.assertEqual(before, self.shell.vfs.digest())

    def test_overwrite(self):
        self.shell.execute("mkdir -p home/student")
        self.shell.execute("cp readme.txt home/student/docs/report.txt")
        nodes = self.shell.vfs.nodes
        self.assertEqual(nodes["/readme.txt"],
                         nodes["/home/student/docs/report.txt"])
