-- PyLearn: БД хранит прогресс и профиль пользователя.
-- Контент (лекции, вопросы, практика) лежит в файлах в /content.

CREATE TABLE IF NOT EXISTS progress (
    topic_id      TEXT PRIMARY KEY,
    status        TEXT NOT NULL DEFAULT 'new',
    lecture_read  INTEGER NOT NULL DEFAULT 0,
    practice_done INTEGER NOT NULL DEFAULT 0,
    test_score    INTEGER NOT NULL DEFAULT 0,
    best_score    INTEGER NOT NULL DEFAULT 0,
    attempts      INTEGER NOT NULL DEFAULT 0,
    updated_at    TEXT
);

-- Профиль и настройки: простое key-value хранилище.
CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT
);
