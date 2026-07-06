"""Загрузчик контента из папки /content.

Контент — источник правды. Чтобы добавить тему, просто создаёшь папку с
lecture.md и content.json (см. README). Перекомпиляция/миграции не нужны.

Структура:
content/
  python/
    block1_basics/
      block.json          -> {"title": "...", "language": "python", "order": 1}
      01_variables/
        lecture.md
        content.json      -> {"title": "...", "questions": [...], "practice": [...]}
"""
import json
from dataclasses import dataclass, field
from pathlib import Path

from app import config


@dataclass
class Question:
    type: str            # "mcq" | "output" | "truefalse"
    text: str
    options: list[str] = field(default_factory=list)
    correct: object = None      # индекс (mcq), строка (output), bool (truefalse)
    explanation: str = ""


@dataclass
class Practice:
    prompt: str
    starter_code: str = ""
    expected_output: str = ""
    hint: str = ""


@dataclass
class Topic:
    id: str              # "python/block1_basics/01_variables"
    title: str
    order: int
    lecture_md: str
    questions: list[Question] = field(default_factory=list)
    practice: list[Practice] = field(default_factory=list)


@dataclass
class Block:
    id: str              # "python/block1_basics"
    title: str
    language: str        # "python" | "cpp"
    order: int
    topics: list[Topic] = field(default_factory=list)


def _load_topic(topic_dir: Path, block_rel: str) -> Topic | None:
    content_file = topic_dir / "content.json"
    lecture_file = topic_dir / "lecture.md"
    if not content_file.exists():
        return None

    data = json.loads(content_file.read_text(encoding="utf-8"))
    lecture = lecture_file.read_text(encoding="utf-8") if lecture_file.exists() else ""

    questions = [
        Question(
            type=q.get("type", "mcq"),
            text=q.get("text", ""),
            options=q.get("options", []),
            correct=q.get("correct"),
            explanation=q.get("explanation", ""),
        )
        for q in data.get("questions", [])
    ]
    practice = [
        Practice(
            prompt=p.get("prompt", ""),
            starter_code=p.get("starter_code", ""),
            expected_output=p.get("expected_output", ""),
            hint=p.get("hint", ""),
        )
        for p in data.get("practice", [])
    ]

    topic_id = f"{block_rel}/{topic_dir.name}"
    return Topic(
        id=topic_id,
        title=data.get("title", topic_dir.name),
        order=data.get("order", 0),
        lecture_md=lecture,
        questions=questions,
        practice=practice,
    )


def _load_block(block_dir: Path, lang: str) -> Block | None:
    meta_file = block_dir / "block.json"
    if not meta_file.exists():
        return None
    meta = json.loads(meta_file.read_text(encoding="utf-8"))
    block_rel = f"{lang}/{block_dir.name}"

    topics: list[Topic] = []
    for topic_dir in sorted(p for p in block_dir.iterdir() if p.is_dir()):
        t = _load_topic(topic_dir, block_rel)
        if t:
            topics.append(t)
    topics.sort(key=lambda t: t.order)

    return Block(
        id=block_rel,
        title=meta.get("title", block_dir.name),
        language=meta.get("language", lang),
        order=meta.get("order", 0),
        topics=topics,
    )


def load_all() -> list[Block]:
    """Возвращает все блоки, отсортированные: сначала по языку (python, cpp), затем по order."""
    blocks: list[Block] = []
    root = config.CONTENT_DIR
    if not root.exists():
        return blocks

    for lang_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        lang = lang_dir.name
        for block_dir in sorted(p for p in lang_dir.iterdir() if p.is_dir()):
            b = _load_block(block_dir, lang)
            if b:
                blocks.append(b)

    lang_order = {"python": 0, "cpp": 1}
    blocks.sort(key=lambda b: (lang_order.get(b.language, 99), b.order))
    return blocks
