import json

from config import DEFAULT_HEIGHT, DEFAULT_WIDTH
from exceptions import StorageError


class SettingsStorage:
    def __init__(self, path):
        self.path = path

    def load_size(self):
        try:
            with open(self.path, "r", encoding="utf-8") as file:
                data = json.load(file)
            return int(data["width"]), int(data["height"])
        except (OSError, ValueError, KeyError, TypeError):
            return DEFAULT_WIDTH, DEFAULT_HEIGHT

    def save_size(self, width, height):
        try:
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump({"width": width, "height": height}, file)
        except OSError as error:
            raise StorageError(
                f"Не удалось сохранить настройки: {error}") from error