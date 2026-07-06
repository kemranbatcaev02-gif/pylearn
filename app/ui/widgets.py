"""Переиспользуемые виджеты и рендер лекции."""
import customtkinter as ctk

from app import config
from app import markdown_lite as md
from app.config import Colors, Fonts

STATUS_STYLE = {
    config.STATUS_NEW:         ("Новая",       Colors.TEXT_MUTED),
    config.STATUS_IN_PROGRESS: ("В процессе",  Colors.WARNING),
    config.STATUS_DONE:        ("Пройдено ✓",  Colors.SUCCESS),
    config.STATUS_LOCKED:      ("Закрыто",     Colors.TEXT_MUTED),
}


class StatusBadge(ctk.CTkLabel):
    """Маленький цветной бейдж статуса темы."""
    def __init__(self, master, status: str, **kwargs):
        text, color = STATUS_STYLE.get(status, STATUS_STYLE[config.STATUS_NEW])
        super().__init__(
            master, text=text, font=Fonts.SMALL, text_color=color,
            fg_color=Colors.SURFACE_2, corner_radius=8, padx=10, pady=2, **kwargs
        )


def code_box(master, text: str, height: int | None = None) -> ctk.CTkTextbox:
    """Read-only текстбокс с моноширинным шрифтом под код."""
    lines = max(1, text.count("\n") + 1)
    box = ctk.CTkTextbox(
        master,
        font=Fonts.CODE,
        fg_color="#0d0f16",
        text_color="#d6e2ff",
        border_width=1,
        border_color=Colors.BORDER,
        corner_radius=8,
        wrap="none",
        height=height or min(max(lines * 22 + 16, 40), 320),
        activate_scrollbars=True,
    )
    box.insert("1.0", text)
    box.configure(state="disabled")
    return box


def render_lecture(parent: ctk.CTkScrollableFrame, markdown_text: str) -> None:
    """Рисует лекцию из markdown в переданный scrollable-фрейм."""
    for child in parent.winfo_children():
        child.destroy()

    blocks = md.parse(markdown_text)
    if not blocks:
        ctk.CTkLabel(parent, text="Лекция скоро появится 🙂",
                     font=Fonts.BODY, text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=8)
        return

    for b in blocks:
        t = b["type"]
        if t == "h1":
            ctk.CTkLabel(parent, text=b["text"], font=Fonts.H1, text_color=Colors.TEXT,
                         anchor="w", justify="left").pack(fill="x", anchor="w", pady=(14, 6))
        elif t == "h2":
            ctk.CTkLabel(parent, text=b["text"], font=Fonts.H2, text_color=Colors.ACCENT_2,
                         anchor="w", justify="left").pack(fill="x", anchor="w", pady=(12, 4))
        elif t == "h3":
            ctk.CTkLabel(parent, text=b["text"], font=Fonts.H2, text_color=Colors.TEXT,
                         anchor="w", justify="left").pack(fill="x", anchor="w", pady=(8, 2))
        elif t == "p":
            _paragraph(parent, b["text"])
        elif t == "ul":
            for item in b["items"]:
                row = ctk.CTkFrame(parent, fg_color="transparent")
                row.pack(fill="x", anchor="w", pady=1)
                ctk.CTkLabel(row, text="•", font=Fonts.BODY, text_color=Colors.ACCENT,
                             width=16).pack(side="left", anchor="n")
                _paragraph(row, item, side="left")
        elif t == "code":
            code_box(parent, b["text"]).pack(fill="x", pady=8)


def _paragraph(parent, text: str, side: str | None = None):
    """Абзац с поддержкой инлайн-`кода` (склеиваем куски в один Label — просто и читаемо)."""
    clean = text.replace("`", "")
    lbl = ctk.CTkLabel(
        parent, text=clean, font=Fonts.BODY, text_color=Colors.TEXT,
        anchor="w", justify="left", wraplength=720,
    )
    if side:
        lbl.pack(side=side, fill="x", anchor="w")
    else:
        lbl.pack(fill="x", anchor="w", pady=3)
