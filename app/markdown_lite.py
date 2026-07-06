"""Мини-парсер Markdown -> список блоков для отрисовки в CustomTkinter.

Поддерживает: заголовки (#, ##, ###), абзацы, списки (- / *),
блоки кода (```), инлайн `код`. Этого хватает для лекций.
"""
import re


def parse(md: str) -> list[dict]:
    """Возвращает список блоков вида {'type': ..., ...}."""
    blocks: list[dict] = []
    lines = md.replace("\r\n", "\n").split("\n")
    i = 0
    para: list[str] = []
    bullets: list[str] = []

    def flush_para():
        if para:
            blocks.append({"type": "p", "text": " ".join(para).strip()})
            para.clear()

    def flush_bullets():
        if bullets:
            blocks.append({"type": "ul", "items": bullets.copy()})
            bullets.clear()

    while i < len(lines):
        line = lines[i]

        # блок кода ```
        if line.strip().startswith("```"):
            flush_para(); flush_bullets()
            lang = line.strip()[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            blocks.append({"type": "code", "lang": lang, "text": "\n".join(code_lines)})
            i += 1
            continue

        # заголовки
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            flush_para(); flush_bullets()
            blocks.append({"type": f"h{len(m.group(1))}", "text": m.group(2).strip()})
            i += 1
            continue

        # списки
        m = re.match(r"^\s*[-*]\s+(.*)$", line)
        if m:
            flush_para()
            bullets.append(m.group(1).strip())
            i += 1
            continue

        # пустая строка = конец абзаца/списка
        if not line.strip():
            flush_para(); flush_bullets()
            i += 1
            continue

        # обычный текст
        flush_bullets()
        para.append(line.strip())
        i += 1

    flush_para(); flush_bullets()
    return blocks


def split_inline_code(text: str) -> list[tuple[str, bool]]:
    """Разбивает строку на куски (текст, is_code) по инлайн `код`."""
    parts: list[tuple[str, bool]] = []
    for idx, chunk in enumerate(text.split("`")):
        if chunk:
            parts.append((chunk, idx % 2 == 1))
    return parts
