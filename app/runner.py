"""Запуск пользовательского кода из практики в отдельном процессе.

Безопасность на уровне 'учебного песочника': отдельный процесс + таймаут.
Это не полноценная изоляция, но для локальной обучалки достаточно.
"""
import subprocess
import sys
import tempfile
from pathlib import Path


def run_python(code: str, stdin_data: str = "", timeout: int = 6) -> dict:
    """Запускает код, возвращает {'ok', 'stdout', 'stderr', 'timeout'}."""
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(code)
        tmp_path = f.name
    try:
        proc = subprocess.run(
            [sys.executable, tmp_path],
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "ok": proc.returncode == 0,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "timeout": False,
        }
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "stdout": "",
            "stderr": f"⏱ Превышен лимит времени ({timeout} с). Возможно, бесконечный цикл.",
            "timeout": True,
        }
    finally:
        try:
            Path(tmp_path).unlink(missing_ok=True)
        except OSError:
            pass


def check_output(code: str, expected: str, stdin_data: str = "") -> dict:
    """Запускает код и сравнивает stdout с ожидаемым (по строкам, без хвостовых пробелов)."""
    result = run_python(code, stdin_data)
    got = _normalize(result["stdout"])
    want = _normalize(expected)
    result["passed"] = bool(want) and got == want
    result["expected"] = expected
    return result


def _normalize(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip().splitlines())
