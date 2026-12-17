"""Диалог с пользователем и выполнение команд."""
from .vfs import VFS


class Shell:
    """Состояние одного сеанса."""

    def __init__(self, source=None):
        self.vfs = VFS(source)
        self.cwd = "/"
        self.running = True

    @property
    def prompt(self):
        return f"{self.vfs.name}:{self.cwd}$ "

    def execute(self, line):
        """Разделить ввод по пробелам и проверить число аргументов."""
        words = line.split()
        if not words:
            return
        command, *args = words
        handlers = {
            "exit": self.quit,
            "vfs-info": self.info,
            "ls": self.ls,
            "cd": self.cd,
        }
        if command not in handlers:
            raise ValueError(f"{command} — неизвестная команда")
        handler = handlers[command]
        try:
            handler(*args)
        except TypeError as exc:
            raise ValueError(f"{command} — неверное число аргументов") from exc

    def info(self):
        print("Имя VFS =", self.vfs.name)
        print("SHA-256 =", self.vfs.digest())

    def quit(self):
        self.running = False

    def ls(self, path="."):
        print("ls", path)

    def cd(self, path="/"):
        print("cd", path)

    def interact(self):
        """Продолжать сеанс после ошибок отдельных команд."""
        while self.running:
            try:
                self.execute(input(self.prompt))
            except ValueError as exc:
                print("Ошибка:", exc)
            except (EOFError, KeyboardInterrupt):
                print()
                break
