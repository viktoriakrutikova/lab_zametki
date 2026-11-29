from datetime import datetime
from config import DATE_FORMAT, MAX_TITLE_LENGTH
from exceptions import NoteNotFoundError, NoteValidationError, StorageError
from models.note import Note


class NoteService:
    def __init__(self, storage):
        self.storage = storage
        self.notes = storage.load()

    def get_all(self):
        return list(reversed(self.notes))

    def get(self, note_id):
        for note in self.notes:
            if note.note_id == note_id:
                return note
        raise NoteNotFoundError("Заметка не найдена.")

    def add(self, title, text):
        title = self._check_title(title)
        note = Note(title, text)
        self.notes.append(note)
        self.storage.save(self.notes)
        return note

    def update(self, note_id, title, text):
        title = self._check_title(title)
        note = self.get(note_id)
        note.title = title
        note.text = text
        note.updated_at = datetime.now().strftime(DATE_FORMAT)
        self.storage.save(self.notes)
        return note

    def delete(self, note_id):
        note = self.get(note_id)
        self.notes.remove(note)
        self.storage.save(self.notes)

    def search(self, query):
        query = query.strip().lower()
        if not query:
            return self.get_all()
        return [note for note in self.get_all()
                if query in note.title.lower() or query in note.text.lower()]

    def export_to_text(self, path):
        try:
            with open(path, "w", encoding="utf-8") as file:
                for note in self.notes:
                    file.write(f"{note.title} ({note.updated_at})\n")
                    file.write(f"{note.text}\n")
                    file.write("-" * 40 + "\n")
        except OSError as error:
            raise StorageError(f"Не удалось экспортировать: {error}") from error

    def _check_title(self, title):
        title = title.strip()
        if not title:
            raise NoteValidationError("Заголовок не может быть пустым.")
        if len(title) > MAX_TITLE_LENGTH:
            raise NoteValidationError(
                f"Заголовок длиннее {MAX_TITLE_LENGTH} символов.")
        return title