"""Вспомогательные функции для тестов."""

import tomllib

from config_lang import translate


def to_data(source):
    """Транслирует текст и разбирает TOML обратно в словарь Python."""
    return tomllib.loads(translate(source))
