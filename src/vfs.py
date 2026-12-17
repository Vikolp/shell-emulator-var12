"""Снимок каталога в памяти. None обозначает каталог, bytes — файл."""
import hashlib
import posixpath

import stat


def check_entry(path):
    """Исключить ссылки, точки соединения Windows и особые файлы."""
    info = path.lstat()
    flags = getattr(info, "st_file_attributes", 0)
    if flags & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Недопустимая ссылка — {path}")
    if stat.S_ISDIR(info.st_mode):
        return True
    if stat.S_ISREG(info.st_mode):
        return False
    raise ValueError(f"Неподдерживаемый тип объекта — {path}")


class VFS:
    """Изолированное дерево с абсолютными путями UNIX."""

    def __init__(self, source=None):
        self.name = "память"
        self.nodes = {"/": None}
        if source is not None:
            try:
                self.load(source)
            except OSError as exc:
                raise ValueError(f"Не удалось загрузить VFS {source}") from exc

    def load(self, source):
        """Считать файлы один раз без записи на диск."""
        if not check_entry(source):
            raise ValueError("Для VFS требуется каталог")
        self.name = source.resolve().name or source.anchor
        pending = [source]
        while pending:
            folder = pending.pop()
            for item in folder.iterdir():
                key = "/" + item.relative_to(source).as_posix()
                if check_entry(item):
                    self.nodes[key] = None
                    pending.append(item)
                else:
                    self.nodes[key] = item.read_bytes()

    def digest(self):
        """Разделить записи типами и длинами для однозначного хеширования."""
        result = hashlib.sha256()
        for path, data in sorted(self.nodes.items()):
            result.update(b"D" if data is None else b"F")
            for part in (path.encode("utf-8", "surrogatepass"), data or b""):
                result.update(len(part).to_bytes(8, "big"))
                result.update(part)
        return result.hexdigest()

    def directory(self, key):
        """Проверить существование и тип каталога."""
        if key not in self.nodes:
            raise ValueError(f"Нет такого пути — {key}")
        if self.nodes[key] is not None:
            raise ValueError(f"Это не каталог — {key}")
        return key

    def resolve(self, cwd, path, create=False):
        """Проверить все компоненты, разрешая новый конечный путь."""
        key = "/" if path.startswith("/") else cwd
        parts = path.split("/")
        for i, part in enumerate(parts):
            self.directory(key)
            if part == "..":
                key = posixpath.dirname(key)
            elif part not in ("", "."):
                key = posixpath.join(key, part)
            if create and i == len(parts) - 1:
                return key
            if key not in self.nodes:
                raise ValueError(f"Нет такого пути — {key}")
        return key

    def listing(self, key):
        """Вывести имя файла или непосредственное содержимое папки."""
        if self.nodes[key] is not None:
            return [posixpath.basename(key)]
        return sorted(
            posixpath.basename(name) + ("/" if data is None else "")
            for name, data in self.nodes.items()
            if name != "/" and posixpath.dirname(name) == key
        )
