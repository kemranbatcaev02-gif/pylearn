"""Пакет приложения PyLearn.

Ре-экспортируем часто используемые модули, чтобы в UI писать
короткие импорты вида `from app import config, db`.
"""
from app import config
from app.database import db

__all__ = ["config", "db"]
