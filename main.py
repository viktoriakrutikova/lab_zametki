import tkinter as tk
from tkinter import messagebox

from config import NOTES_FILE, SETTINGS_FILE
from exceptions import NotesError
from services.note_service import NoteService
from storage.json_storage import JsonNoteStorage
from storage.settings_storage import SettingsStorage
from ui.main_window import MainWindow


def main():
    """Создаёт объекты всех слоёв и запускает главный цикл."""
    root = tk.Tk()
    try:
        storage = JsonNoteStorage(NOTES_FILE)
        service = NoteService(storage)
    except NotesError as error:
        messagebox.showerror("Ошибка запуска", str(error))
        root.destroy()
        return
    MainWindow(root, service, SettingsStorage(SETTINGS_FILE))
    root.mainloop()


if __name__ == "__main__":
    main()