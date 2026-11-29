import json

from exceptions import StorageError
from models.note import note_from_dict


class JsonNoteStorage:
    def __init__(self, path):
        self.path = path

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as file:
                data = json.load(file)
            return [note_from_dict(item) for item in data]
        except FileNotFoundError:
            return []
        except (json.JSONDecodeError, KeyError, TypeError) as error:
            raise StorageError(
                f"Файл {self.path} повреждён: {error}") from error
        except OSError as error:
            raise StorageError(
                f"Не удалось прочитать файл: {error}") from error

    def save(self, notes):
        try:
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump([note.to_dict() for note in notes], file,
                          ensure_ascii=False, indent=2)
        except OSError as error:
            raise StorageError(
                f"Не удалось сохранить файл: {error}") from error