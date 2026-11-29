import uuid
from datetime import datetime
from config import DATE_FORMAT


class Note:
    def __init__(self, title, text, note_id=None, created_at=None,
                 updated_at=None):
        now = datetime.now().strftime(DATE_FORMAT)
        self.note_id = note_id or uuid.uuid4().hex
        self.title = title
        self.text = text
        self.created_at = created_at or now
        self.updated_at = updated_at or now

    def to_dict(self):
        return {
            "note_id": self.note_id,
            "title": self.title,
            "text": self.text,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


def note_from_dict(data):
    return Note(
        title=data["title"],
        text=data["text"],
        note_id=data["note_id"],
        created_at=data["created_at"],
        updated_at=data["updated_at"],
    )