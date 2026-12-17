import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.main import startup
from src.shell import Shell


class StartupTest(unittest.TestCase):
    def test_stop(self):
        with redirect_stdout(io.StringIO()) as output:
            with self.assertRaisesRegex(ValueError, "строка 2"):
                startup(Shell(), Path("scenarios/error.txt"))
        self.assertIn("$ unknown", output.getvalue())
        self.assertNotIn("$ cd /", output.getvalue())

    def test_exit(self):
        shell = Shell()
        with redirect_stdout(io.StringIO()):
            startup(shell, Path("scenarios/start.txt"))
        self.assertFalse(shell.running)
