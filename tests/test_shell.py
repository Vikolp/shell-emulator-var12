import unittest

from src.shell import Shell


class ShellTest(unittest.TestCase):
    def test_exit(self):
        shell = Shell()
        self.assertIn("память", shell.prompt)
        shell.execute("  exit  ")
        self.assertFalse(shell.running)

    def test_errors(self):
        shell = Shell()
        for line in ("unknown", "cd a b", "ls a b", "exit 1"):
            with self.assertRaises(ValueError):
                shell.execute(line)
        self.assertTrue(shell.running)
