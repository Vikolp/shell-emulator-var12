"""Диалог с пользователем и выполнение команд."""
from .dates import cal, date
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
            "pwd": self.pwd,
            "date": date,
            "cal": cal,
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
        key = self.vfs.resolve(self.cwd, path)
        print("  ".join(self.vfs.listing(key)))

    def cd(self, path="/"):
        key = self.vfs.resolve(self.cwd, path)
        self.cwd = self.vfs.directory(key)

    def pwd(self):
        print(self.cwd)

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
