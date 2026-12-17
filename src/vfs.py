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

    def mkdir(self, cwd, path, parents=False):
        """Создать папку, при необходимости вместе с родителями."""
        key = "/" if path.startswith("/") else cwd
        parts = path.rstrip("/").split("/")
        for i, part in enumerate(parts):
            key = self.resolve(key, part, create=True)
            last = i == len(parts) - 1
            if key in self.nodes:
                self.directory(key)
                if last and not parents:
                    raise ValueError(f"Каталог уже существует — {key}")
            elif last or parents:
                self.nodes[key] = None
            else:
                raise ValueError(f"Нет родительского каталога — {key}")

    def copy(self, cwd, src, dst, recursive=False):
        """Сначала проверить все назначения, затем применить изменения."""
        source = self.resolve(cwd, src)
        target = self.resolve(cwd, dst, create=True)
        if source == "/":
            raise ValueError("Копирование корня запрещено")
        if self.nodes[source] is None and not recursive:
            raise ValueError("Для копирования папки нужен cp -r")
        if target in self.nodes and self.nodes[target] is None:
            target = posixpath.join(target, posixpath.basename(source))
        if target == source or target.startswith(source + "/"):
            raise ValueError("Нельзя копировать объект в самого себя")
        self.copy_tree(source, target)

    def copy_tree(self, source, target):
        """Проверить конфликты типов перед обновлением дерева."""
        changes = {}
        for name, data in self.nodes.items():
            if name != source and not name.startswith(source + "/"):
                continue
            key = target + name[len(source):]
            if key in self.nodes:
                if (data is None) != (self.nodes[key] is None):
                    raise ValueError(f"Несовместимые типы объектов — {key}")
            changes[key] = data
        self.nodes.update(changes)
