import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.shell import Shell
from src.main import startup


class CommandsTest(unittest.TestCase):
    def setUp(self):
        self.shell = Shell(Path("examples/deep"))

    def test_basic(self):
        with redirect_stdout(io.StringIO()) as output:
            startup(self.shell, Path("scenarios/basic.txt"))
        for part in ("Февраль 2024", "29", "Декабрь 2026", "report.txt"):
            self.assertIn(part, output.getvalue())
        self.assertEqual(self.shell.cwd, "/")

    def test_paths(self):
        self.shell.execute("cd /home/student/./docs/..")
        self.assertEqual(self.shell.cwd, "/home/student")
        self.shell.execute("cd ../../..")
        self.assertEqual(self.shell.cwd, "/")

    def test_invalid(self):
        for line in ("ls missing", "cd readme.txt", "cd missing/..",
                     "cal 13 2026", "cal abc", "date 1", "pwd /"):
            with self.assertRaises(ValueError):
                self.shell.execute(line)
        self.assertEqual(self.shell.cwd, "/")
