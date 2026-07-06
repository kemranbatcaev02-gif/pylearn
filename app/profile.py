"""Профиль пользователя и подстановка его данных в контент.

В заданиях/лекциях можно писать плейсхолдеры:
    <<name>>  -> имя пользователя
    <<age>>   -> возраст
Подстановка делается в момент показа, чтобы контент оставался универсальным.
Плейсхолдеры в стиле <<...>> специально не пересекаются с фигурными скобками
из примеров кода (f-строки {name} в лекциях остаются нетронутыми).
"""
from app import db

DEFAULTS = {"name": "друг", "age": "18"}


def get_profile() -> dict:
    return {
        "name": db.get_setting("name") or DEFAULTS["name"],
        "age": db.get_setting("age") or DEFAULTS["age"],
    }


def save_profile(name: str, age: str) -> None:
    db.set_setting("name", name.strip() or DEFAULTS["name"])
    db.set_setting("age", str(age).strip() or DEFAULTS["age"])


def substitute(text: str, profile: dict | None = None) -> str:
    if not text:
        return text
    p = profile or get_profile()
    return text.replace("<<name>>", p["name"]).replace("<<age>>", str(p["age"]))
