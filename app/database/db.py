"""Слой работы с БД. Хранит и отдаёт прогресс по темам."""
import sqlite3
from datetime import datetime
from pathlib import Path

from app import config

_SCHEMA = Path(__file__).with_name("schema.sql")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Создаёт таблицы, если их ещё нет. Вызывать один раз при старте."""
    with _connect() as conn:
        conn.executescript(_SCHEMA.read_text(encoding="utf-8"))


def get_progress(topic_id: str) -> dict:
    """Прогресс по одной теме. Если записи нет — возвращает дефолт."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM progress WHERE topic_id = ?", (topic_id,)
        ).fetchone()
    if row is None:
        return {
            "topic_id": topic_id,
            "status": config.STATUS_NEW,
            "lecture_read": 0,
            "practice_done": 0,
            "test_score": 0,
            "best_score": 0,
            "attempts": 0,
        }
    return dict(row)


def get_all_progress() -> dict[str, dict]:
    """Весь прогресс словарём {topic_id: {...}} — для быстрой отрисовки сайдбара."""
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM progress").fetchall()
    return {r["topic_id"]: dict(r) for r in rows}


def _upsert(topic_id: str, **fields) -> None:
    """Обновляет/создаёт запись прогресса, проставляя только переданные поля."""
    current = get_progress(topic_id)
    current.update(fields)
    current["updated_at"] = datetime.now().isoformat(timespec="seconds")

    # пересчёт статуса
    if current["status"] != config.STATUS_DONE:
        if current["lecture_read"] and current["practice_done"] and current["best_score"] >= 60:
            current["status"] = config.STATUS_DONE
        elif current["lecture_read"] or current["practice_done"] or current["attempts"]:
            current["status"] = config.STATUS_IN_PROGRESS

    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO progress
                (topic_id, status, lecture_read, practice_done, test_score, best_score, attempts, updated_at)
            VALUES (:topic_id, :status, :lecture_read, :practice_done, :test_score, :best_score, :attempts, :updated_at)
            ON CONFLICT(topic_id) DO UPDATE SET
                status=excluded.status,
                lecture_read=excluded.lecture_read,
                practice_done=excluded.practice_done,
                test_score=excluded.test_score,
                best_score=excluded.best_score,
                attempts=excluded.attempts,
                updated_at=excluded.updated_at
            """,
            current,
        )


def mark_lecture_read(topic_id: str) -> None:
    _upsert(topic_id, lecture_read=1)


def mark_practice_done(topic_id: str) -> None:
    _upsert(topic_id, practice_done=1)


def save_test_result(topic_id: str, score: int) -> None:
    """Сохраняет результат теста (%), обновляет best_score и счётчик попыток."""
    cur = get_progress(topic_id)
    _upsert(
        topic_id,
        test_score=score,
        best_score=max(cur["best_score"], score),
        attempts=cur["attempts"] + 1,
    )


def reset_progress() -> None:
    """Полный сброс (для кнопки 'Начать заново')."""
    with _connect() as conn:
        conn.execute("DELETE FROM progress")


# ---------------------------------------------------------------- Настройки/профиль
def get_setting(key: str, default=None):
    with _connect() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def set_setting(key: str, value: str) -> None:
    with _connect() as conn:
        conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, str(value)),
        )


def is_onboarded() -> bool:
    """True, если пользователь уже ввёл имя при первом запуске."""
    return bool(get_setting("name"))
