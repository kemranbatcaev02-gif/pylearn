"""Глобальные настройки приложения: пути, цвета, шрифты."""
from pathlib import Path

# --- Пути ---
BASE_DIR = Path(__file__).resolve().parent.parent      # .../pylearn
CONTENT_DIR = BASE_DIR / "content"
DB_PATH = BASE_DIR / "pylearn.db"

# --- Тема ---
APPEARANCE = "dark"          # "dark" | "light" | "system"
COLOR_THEME = "blue"         # базовая тема CustomTkinter

APP_NAME = "PyLearn"
APP_VERSION = "1.0"

# --- Палитра (используем в кастомных виджетах) ---
class Colors:
    BG          = "#12141c"   # фон окна
    SURFACE     = "#1b1e2b"   # карточки/панели
    SURFACE_2   = "#232739"   # наведение/вложенные панели
    ACCENT      = "#7c5cff"   # основной акцент (фиолетовый)
    ACCENT_HOV  = "#6a4ae0"
    ACCENT_2    = "#22d3ee"   # бирюзовый (прогресс, C++)
    TEXT        = "#e7e9f0"
    TEXT_MUTED  = "#8b90a5"
    SUCCESS     = "#34d399"
    ERROR       = "#f87171"
    WARNING     = "#fbbf24"
    BORDER      = "#2c3145"

# --- Шрифты (кортежи (family, size, style)) ---
class Fonts:
    TITLE   = ("Segoe UI Semibold", 26)
    H1      = ("Segoe UI Semibold", 20)
    H2      = ("Segoe UI Semibold", 16)
    BODY    = ("Segoe UI", 14)
    SMALL   = ("Segoe UI", 12)
    CODE    = ("Consolas", 13)
    CODE_SM = ("Consolas", 12)

# Статусы прохождения темы
STATUS_LOCKED = "locked"
STATUS_NEW = "new"
STATUS_IN_PROGRESS = "in_progress"
STATUS_DONE = "done"
