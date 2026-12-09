"""Полный конвейер: текст языка -> AST -> значения -> TOML."""

import tomli_w

from .errors import ConfigEvalError
from .evaluator import Evaluator
from .parser import parse


def translate(source):
    """Переводит текст на учебном языке в текст TOML."""
    program = parse(source)
    data = Evaluator().evaluate(program)
    if not isinstance(data, dict):
        raise ConfigEvalError(
            "корневое значение должно быть словарём (требование TOML)"
        )
    return tomli_w.dumps(data)
