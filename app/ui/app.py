"""Главное окно приложения: онбординг -> сайдбар + главная/экран темы."""
import customtkinter as ctk

from app import config, content_loader, db, profile
from app.config import Colors
from app.ui.sidebar import Sidebar
from app.ui.home_view import HomeView
from app.ui.topic_view import TopicView
from app.ui.onboarding import OnboardingFrame


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode(config.APPEARANCE)
        ctk.set_default_color_theme(config.COLOR_THEME)

        self.title(f"{config.APP_NAME} — тренажёр по программированию")
        self.geometry("1180x760")
        self.minsize(960, 620)
        self.configure(fg_color=Colors.BG)

        db.init_db()
        self.blocks = content_loader.load_all()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Основные экраны создаём сразу, но показываем после онбординга
        self.sidebar = Sidebar(self, self.blocks,
                               on_select_topic=self.open_topic,
                               on_home=self.show_home)
        self.content = ctk.CTkFrame(self, fg_color=Colors.BG, corner_radius=0)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)
        self.home_view = HomeView(self.content, self.blocks, on_open_topic=self.open_topic)
        self.topic_view = TopicView(self.content, on_progress_change=self._on_progress)

        if db.is_onboarded():
            self._show_main()
            self._fade_in()
        else:
            self._show_onboarding()

    # ---------------------------------------------------------------- онбординг
    def _show_onboarding(self):
        self.onboarding = OnboardingFrame(self, root=self, on_done=self._finish_onboarding)
        self.onboarding.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.after(60, self.onboarding.start)

    def _finish_onboarding(self, name: str, age: str):
        profile.save_profile(name, age)
        self.onboarding.destroy()
        self._show_main()
        self.home_view.render()   # перерисовать приветствие с именем
        self._fade_in()

    def _show_main(self):
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self.content.grid(row=0, column=1, sticky="nsew")
        self.show_home()

    def _fade_in(self, i: int = 0, steps: int = 12):
        if not self.winfo_exists():
            return
        try:
            self.attributes("-alpha", i / steps)
        except Exception:
            return
        if i < steps:
            self.after(14, lambda: self._fade_in(i + 1, steps))
        else:
            self.attributes("-alpha", 1.0)

    # ---------------------------------------------------------------- навигация
    def _clear_content(self):
        self.home_view.grid_forget()
        self.topic_view.grid_forget()

    def show_home(self):
        self._clear_content()
        self.home_view.render()
        self.home_view.grid(row=0, column=0, sticky="nsew")

    def open_topic(self, topic):
        self._clear_content()
        self.topic_view.grid(row=0, column=0, sticky="nsew")
        self.topic_view.load_topic(topic)
        self.sidebar.set_active(topic.id)

    def _on_progress(self):
        self.sidebar.refresh()


def main():
    App().mainloop()
