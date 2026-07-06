"""Главный экран: приветствие, общий прогресс, карточки блоков."""
import customtkinter as ctk

from app import config, db, profile
from app.config import Colors, Fonts


class HomeView(ctk.CTkScrollableFrame):
    def __init__(self, master, blocks, on_open_topic, **kwargs):
        super().__init__(master, fg_color=Colors.BG, corner_radius=0, **kwargs)
        self.blocks = blocks
        self.on_open_topic = on_open_topic
        self.render()

    def render(self):
        for c in self.winfo_children():
            c.destroy()

        ctk.CTkLabel(self, text=f"Привет, {profile.get_profile()['name']} 👋", font=Fonts.TITLE,
                     text_color=Colors.TEXT, anchor="w").pack(
            fill="x", padx=32, pady=(28, 2))
        ctk.CTkLabel(self, text="Твой личный тренажёр по программированию. Схема: лекция → практика → тест.",
                     font=Fonts.BODY, text_color=Colors.TEXT_MUTED, anchor="w").pack(
            fill="x", padx=32, pady=(0, 16))

        # Общий прогресс
        total, done = self._counts()
        pct = round(done / total * 100) if total else 0
        prog_card = ctk.CTkFrame(self, fg_color=Colors.SURFACE, corner_radius=16)
        prog_card.pack(fill="x", padx=32, pady=(0, 20))
        ctk.CTkLabel(prog_card, text=f"Общий прогресс: {done} из {total} тем ({pct}%)",
                     font=Fonts.H2, text_color=Colors.TEXT, anchor="w").pack(
            fill="x", padx=20, pady=(16, 8))
        bar = ctk.CTkProgressBar(prog_card, height=14, corner_radius=8,
                                 fg_color=Colors.SURFACE_2, progress_color=Colors.ACCENT_2)
        bar.set(pct / 100)
        bar.pack(fill="x", padx=20, pady=(0, 18))

        # Карточки блоков
        for block in self.blocks:
            self._block_card(block)

    def _block_card(self, block):
        b_total = len(block.topics)
        b_done = sum(1 for t in block.topics
                     if db.get_progress(t.id)["status"] == config.STATUS_DONE)

        card = ctk.CTkFrame(self, fg_color=Colors.SURFACE, corner_radius=14)
        card.pack(fill="x", padx=32, pady=6)

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 6))
        tag = "🐍" if block.language == "python" else "⚙️"
        ctk.CTkLabel(head, text=f"{tag}  {block.title}", font=Fonts.H2,
                     text_color=Colors.TEXT, anchor="w").pack(side="left")
        ctk.CTkLabel(head, text=f"{b_done}/{b_total}", font=Fonts.BODY,
                     text_color=Colors.ACCENT_2).pack(side="right")

        # Кнопки-темы
        wrap = ctk.CTkFrame(card, fg_color="transparent")
        wrap.pack(fill="x", padx=14, pady=(0, 14))
        for topic in block.topics:
            st = db.get_progress(topic.id)["status"]
            mark = "✓" if st == config.STATUS_DONE else ("◐" if st == config.STATUS_IN_PROGRESS else "○")
            color = (Colors.SUCCESS if st == config.STATUS_DONE
                     else Colors.WARNING if st == config.STATUS_IN_PROGRESS
                     else Colors.TEXT_MUTED)
            ctk.CTkButton(
                wrap, text=f"{mark}  {topic.title}", anchor="w", height=34,
                font=Fonts.SMALL, fg_color=Colors.SURFACE_2, hover_color=Colors.BORDER,
                text_color=Colors.TEXT, corner_radius=8,
                command=lambda t=topic: self.on_open_topic(t),
            ).pack(fill="x", pady=2)

    def _counts(self):
        total = sum(len(b.topics) for b in self.blocks)
        done = sum(1 for b in self.blocks for t in b.topics
                   if db.get_progress(t.id)["status"] == config.STATUS_DONE)
        return total, done
