"""Приветственный экран онбординга с плавными анимациями.

Пользователь вводит имя и возраст — они сохраняются в профиль и дальше
подставляются в задания и приветствие.
"""
import customtkinter as ctk

from app.config import Colors, Fonts


class OnboardingFrame(ctk.CTkFrame):
    def __init__(self, master, root, on_done, **kwargs):
        super().__init__(master, fg_color=Colors.BG, corner_radius=0, **kwargs)
        self.root = root
        self.on_done = on_done
        self._reveal_queue: list = []

        # Карточка по центру
        self.card = ctk.CTkFrame(self, fg_color=Colors.SURFACE, corner_radius=20,
                                 width=440, border_width=1, border_color=Colors.BORDER)
        self._rely = 0.60
        self.card.place(relx=0.5, rely=self._rely, anchor="center")

        pad = {"padx": 36}

        self.logo = ctk.CTkLabel(self.card, text="PyLearn", font=("Segoe UI Semibold", 40),
                                 text_color=Colors.ACCENT)
        self.hello = ctk.CTkLabel(self.card, text="Добро пожаловать 👋", font=Fonts.H1,
                                  text_color=Colors.TEXT)
        self.hint = ctk.CTkLabel(
            self.card, text="Заполни пару полей — они подставятся\nв твои задания и приветствие.",
            font=Fonts.BODY, text_color=Colors.TEXT_MUTED, justify="center")

        self.name_lbl = ctk.CTkLabel(self.card, text="Как тебя зовут?", font=Fonts.SMALL,
                                     text_color=Colors.TEXT_MUTED, anchor="w")
        self.name_entry = ctk.CTkEntry(self.card, height=42, font=Fonts.BODY,
                                       placeholder_text="Например, Alex",
                                       fg_color="#0d0f16", border_color=Colors.BORDER)

        self.age_lbl = ctk.CTkLabel(self.card, text="Сколько тебе лет?", font=Fonts.SMALL,
                                    text_color=Colors.TEXT_MUTED, anchor="w")
        self.age_entry = ctk.CTkEntry(self.card, height=42, font=Fonts.BODY,
                                      placeholder_text="Например, 18",
                                      fg_color="#0d0f16", border_color=Colors.BORDER)

        self.error = ctk.CTkLabel(self.card, text="", font=Fonts.SMALL, text_color=Colors.ERROR)

        self.start_btn = ctk.CTkButton(
            self.card, text="Начать обучение  →", height=46, font=Fonts.H2,
            fg_color=Colors.ACCENT, hover_color=Colors.ACCENT_HOV, command=self._submit)

        # Порядок каскадного появления (виджет, отступы pack)
        self._reveal_queue = [
            (self.logo,       {"pady": (34, 2), **pad}),
            (self.hello,      {"pady": (0, 6), **pad}),
            (self.hint,       {"pady": (0, 22), **pad}),
            (self.name_lbl,   {"pady": (0, 2), "fill": "x", **pad}),
            (self.name_entry, {"pady": (0, 14), "fill": "x", **pad}),
            (self.age_lbl,    {"pady": (0, 2), "fill": "x", **pad}),
            (self.age_entry,  {"pady": (0, 6), "fill": "x", **pad}),
            (self.error,      {"pady": (0, 4), **pad}),
            (self.start_btn,  {"pady": (8, 30), "fill": "x", **pad}),
        ]
        self.name_entry.bind("<Return>", lambda e: self.age_entry.focus())
        self.age_entry.bind("<Return>", lambda e: self._submit())

    # ---------------------------------------------------------------- анимации
    def start(self):
        """Запускает появление: fade окна + всплытие карточки + каскад полей."""
        try:
            self.root.attributes("-alpha", 0.0)
        except Exception:
            pass
        self._fade_step(0)

    def _fade_step(self, i: int, steps: int = 18):
        if not self.winfo_exists() or not self.card.winfo_exists():
            return  # окно/карточку уже закрыли — прекращаем анимацию
        t = i / steps
        try:
            self.root.attributes("-alpha", t)
        except Exception:
            pass
        # карточка всплывает снизу вверх (0.60 -> 0.50)
        self._rely = 0.60 - 0.10 * self._ease(t)
        self.card.place_configure(rely=self._rely)
        if i < steps:
            self.after(14, lambda: self._fade_step(i + 1, steps))
        else:
            try:
                self.root.attributes("-alpha", 1.0)
            except Exception:
                pass
            self._reveal_next()

    def _reveal_next(self):
        """Показывает виджеты по одному с небольшой задержкой (каскад)."""
        if not self.winfo_exists():
            return
        if not self._reveal_queue:
            self.name_entry.focus()
            return
        widget, opts = self._reveal_queue.pop(0)
        widget.pack(**opts)
        self.after(70, self._reveal_next)

    @staticmethod
    def _ease(t: float) -> float:
        # ease-out: быстрее в начале, мягко в конце
        return 1 - (1 - t) * (1 - t)

    # ---------------------------------------------------------------- логика
    def _submit(self):
        name = self.name_entry.get().strip()
        age = self.age_entry.get().strip()
        if not name:
            self._show_error("Впиши, как к тебе обращаться 🙂")
            return
        if not age.isdigit():
            self._show_error("Возраст — числом, например 18")
            return
        self.on_done(name, age)

    def _show_error(self, text: str):
        self.error.configure(text=text)
