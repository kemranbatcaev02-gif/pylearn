"""Левый сайдбар: список блоков и тем с индикацией прогресса."""
import customtkinter as ctk

from app import config, db
from app.config import Colors, Fonts

LANG_LABEL = {"python": "🐍 Python", "cpp": "⚙️ C++"}
STATUS_MARK = {
    config.STATUS_DONE: ("✓", Colors.SUCCESS),
    config.STATUS_IN_PROGRESS: ("◐", Colors.WARNING),
    config.STATUS_NEW: ("○", Colors.TEXT_MUTED),
}


class Sidebar(ctk.CTkScrollableFrame):
    def __init__(self, master, blocks, on_select_topic, on_home, **kwargs):
        super().__init__(master, fg_color=Colors.SURFACE, corner_radius=0,
                         width=280, **kwargs)
        self.blocks = blocks
        self.on_select_topic = on_select_topic
        self.on_home = on_home
        self._topic_buttons: dict[str, ctk.CTkButton] = {}
        self._active_topic_id: str | None = None
        self._build()

    def _build(self):
        # Заголовок / лого
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=14, pady=(16, 8))
        ctk.CTkLabel(header, text=f"{config.APP_NAME}", font=Fonts.TITLE,
                     text_color=Colors.ACCENT).pack(side="left")
        ctk.CTkLabel(header, text=f" v{config.APP_VERSION}", font=Fonts.SMALL,
                     text_color=Colors.TEXT_MUTED).pack(side="left", anchor="s", pady=6)

        ctk.CTkButton(
            self, text="🏠  Главная", anchor="w", height=36,
            font=Fonts.BODY, fg_color="transparent", hover_color=Colors.SURFACE_2,
            text_color=Colors.TEXT, command=self.on_home,
        ).pack(fill="x", padx=10, pady=(0, 10))

        current_lang = None
        for block in self.blocks:
            if block.language != current_lang:
                current_lang = block.language
                ctk.CTkLabel(
                    self, text=LANG_LABEL.get(current_lang, current_lang.upper()),
                    font=Fonts.SMALL, text_color=Colors.TEXT_MUTED, anchor="w",
                ).pack(fill="x", padx=16, pady=(12, 2))

            # Заголовок блока
            ctk.CTkLabel(self, text=block.title, font=Fonts.H2, text_color=Colors.TEXT,
                         anchor="w", justify="left", wraplength=250).pack(
                fill="x", padx=14, pady=(8, 2))

            # Темы
            for topic in block.topics:
                self._add_topic_button(topic)

    def _add_topic_button(self, topic):
        prog = db.get_progress(topic.id)
        mark, color = STATUS_MARK.get(prog["status"], STATUS_MARK[config.STATUS_NEW])
        btn = ctk.CTkButton(
            self, text=f"  {mark}  {topic.title}", anchor="w", height=34,
            font=Fonts.SMALL, fg_color="transparent", hover_color=Colors.SURFACE_2,
            text_color=Colors.TEXT, corner_radius=8,
            command=lambda t=topic: self._select(t),
        )
        btn.pack(fill="x", padx=10, pady=1)
        self._topic_buttons[topic.id] = btn

    def _select(self, topic):
        self.set_active(topic.id)
        self.on_select_topic(topic)

    def set_active(self, topic_id: str):
        if self._active_topic_id in self._topic_buttons:
            self._topic_buttons[self._active_topic_id].configure(fg_color="transparent")
        if topic_id in self._topic_buttons:
            self._topic_buttons[topic_id].configure(fg_color=Colors.SURFACE_2)
        self._active_topic_id = topic_id

    def refresh(self):
        """Обновляет галочки статусов (после прохождения теста/практики)."""
        for block in self.blocks:
            for topic in block.topics:
                prog = db.get_progress(topic.id)
                mark, _ = STATUS_MARK.get(prog["status"], STATUS_MARK[config.STATUS_NEW])
                if topic.id in self._topic_buttons:
                    self._topic_buttons[topic.id].configure(text=f"  {mark}  {topic.title}")
