"""Транслятор учебного конфигурационного языка в TOML."""

from .errors import ConfigError, ConfigEvalError, ConfigSyntaxError
from .translator import translate

__all__ = [
    "ConfigError",
    "ConfigEvalError",
    "ConfigSyntaxError",
    "translate",
]
