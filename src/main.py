"""Параметры запуска и исполнение стартового файла."""
import argparse
import sys
from pathlib import Path

from .shell import Shell

HELP = """Запуск: run.bat [--vfs ПАПКА] [--script ФАЙЛ]
  --vfs       исходный каталог виртуальной файловой системы
  --script    текстовый сценарий в кодировке UTF-8
  -h, --help  показать справку"""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, f"Ошибка параметров запуска.\n{HELP}\n")


def options():
    parser = Parser(add_help=False, allow_abbrev=False)
    parser.add_argument("--vfs", type=Path)
    parser.add_argument("--script", type=Path)
    parser.add_argument("-h", "--help", action="store_true")
    return parser.parse_args()


def startup(shell, path):
    """Показать диалог и остановиться при первой ошибке."""
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Не удалось прочитать сценарий {path}") from exc
    for number, line in enumerate(lines, 1):
        print(shell.prompt + line)
        try:
            shell.execute(line)
        except ValueError as exc:
            raise ValueError(f"{path}, строка {number} — {exc}") from exc
        if not shell.running:
            break


def main():
    args = options()
    if args.help:
        print(HELP)
        return
    print("Каталог VFS =", args.vfs or "в памяти")
    print("Сценарий =", args.script or "нет")
    shell = Shell(args.vfs.resolve().name if args.vfs else "память")
    if args.script:
        startup(shell, args.script)
    shell.interact()


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        sys.exit(f"Ошибка: {error}")
