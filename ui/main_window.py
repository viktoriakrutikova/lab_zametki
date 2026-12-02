import tkinter as tk
from tkinter import messagebox
from config import MIN_HEIGHT, MIN_WIDTH
from exceptions import NotesError


class MainWindow:
    def __init__(self, root, service, settings):
        self.root = root
        self.service = service
        self.settings = settings

        self.current_id = None
        self.visible_ids = []

        self.setup_window()
        self.create_menu()
        self.create_widgets()
        self.show_notes()

    def setup_window(self):
        width, height = self.settings.load_size()

        self.root.title("Заметки")
        self.root.geometry(f"{width}x{height}")
        self.root.minsize(MIN_WIDTH, MIN_HEIGHT)

    def create_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(
            label="Новая заметка",
            command=self.new_note
        )
        file_menu.add_command(
            label="Сохранить",
            command=self.save_note
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Выход",
            command=self.root.destroy
        )
        menubar.add_cascade(label="Файл", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(
            label="Удалить заметку",
            command=self.delete_note
        )
        menubar.add_cascade(label="Правка", menu=edit_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(
            label="О программе",
            command=self.show_about
        )
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.root.config(menu=menubar)

    def create_widgets(self):
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill="both", expand=True, padx=5, pady=5)
        main_frame.columnconfigure(0, weight=0)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)

        tk.Label(
            main_frame,
            text="Поиск заметки"
        ).grid(
            row=0, column=0, sticky="w", pady=(0, 3)
        )

        self.search_entry = tk.Entry(main_frame, width=28)
        self.search_entry.grid(
            row=1, column=0, sticky="ew",
            padx=(0, 10), pady=(0, 5)
        )
        self.search_entry.bind(
            "<KeyRelease>", self.on_search
        )

        tk.Label(
            main_frame,
            text="Заголовок:"
        ).grid(
            row=0, column=1, sticky="w", pady=(0, 3)
        )

        self.title_entry = tk.Entry(main_frame)
        self.title_entry.grid(
            row=1, column=1, sticky="ew",
            pady=(0, 5)
        )

        self.date_label = tk.Label(
            main_frame,
            text="",
            fg="gray"
        )
        self.date_label.grid(
            row=2, column=1, sticky="w"
        )

        self.listbox = tk.Listbox(
            main_frame,
            width=28
        )
        self.listbox.grid(
            row=3, column=0, sticky="nsew",
            padx=(0, 10)
        )
        self.listbox.bind(
            "<<ListboxSelect>>", self.on_select
        )

        self.text_area = tk.Text(
            main_frame,
            wrap="word"
        )
        self.text_area.grid(
            row=3, column=1, sticky="nsew"
        )

        buttons = tk.Frame(main_frame)
        buttons.grid(
            row=4, column=1, sticky="e", pady=(5, 0)
        )

        tk.Button(
            buttons,
            text="Новая",
            command=self.new_note
        ).pack(side="left", padx=2)

        tk.Button(
            buttons,
            text="Сохранить",
            command=self.save_note
        ).pack(side="left", padx=2)

        tk.Button(
            buttons,
            text="Удалить",
            command=self.delete_note
        ).pack(side="left", padx=2)

    def show_notes(self):
        try:
            notes = self.service.search(
                self.search_entry.get()
            )
        except NotesError as error:
            messagebox.showerror("Ошибка", str(error))
            return

        self.listbox.delete(0, tk.END)
        self.visible_ids = []

        for note in notes:
            self.listbox.insert(tk.END, note.title)
            self.visible_ids.append(note.note_id)

    def on_search(self, event):
        self.show_notes()

    def on_select(self, event):
        selection = self.listbox.curselection()

        if not selection:
            return

        try:
            note_id = self.visible_ids[selection[0]]
            note = self.service.get(note_id)
        except NotesError as error:
            messagebox.showerror("Ошибка", str(error))
            return

        self.current_id = note.note_id

        self.fill_fields(
            note.title,
            note.text,
            f"Создана: {note.created_at}   "
            f"Изменена: {note.updated_at}"
        )

    def new_note(self):
        self.current_id = None
        self.fill_fields("", "", "")
        self.title_entry.focus_set()

    def save_note(self):
        title = self.title_entry.get()
        text = self.text_area.get(
            "1.0", tk.END
        ).strip()

        try:
            if self.current_id is None:
                note = self.service.add(title, text)
            else:
                note = self.service.update(
                    self.current_id, title, text
                )

        except NotesError as error:
            messagebox.showerror("Ошибка", str(error))
            return

        self.current_id = note.note_id

        self.date_label.config(
            text=f"Создана: {note.created_at}   "
                 f"Изменена: {note.updated_at}"
        )

        self.show_notes()

    def delete_note(self):
        if self.current_id is None:
            messagebox.showinfo(
                "Удаление",
                "Сначала выберите заметку."
            )
            return

        if not messagebox.askyesno(
            "Удаление",
            "Удалить заметку?"
        ):
            return

        try:
            self.service.delete(self.current_id)

        except NotesError as error:
            messagebox.showerror("Ошибка", str(error))
            return

        self.new_note()
        self.show_notes()

    def show_about(self):
        messagebox.showinfo(
            "О программе",
            "Заметки\n"
            "Лабораторная работа, Python + Tkinter"
        )

    def fill_fields(self, title, text, date_text):
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, title)

        self.text_area.delete("1.0", tk.END)
        self.text_area.insert("1.0", text)

        self.date_label.config(text=date_text)
