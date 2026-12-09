"""Узлы абстрактного синтаксического дерева (AST)."""

from dataclasses import dataclass
from typing import Any, List

KIND_NUMBER = "number"
KIND_STRING = "string"
KIND_NAME = "name"
KIND_PLUS = "plus"


@dataclass(frozen=True)
class Number:
    """Числовой литерал (int или float)."""

    value: Any
    line: int
    column: int


@dataclass(frozen=True)
class String:
    """Строковой литерал без кавычек."""

    value: str
    line: int
    column: int


@dataclass(frozen=True)
class Array:
    """Массив значений: array(v1, v2, ...)."""

    items: List[Any]
    line: int
    column: int


@dataclass(frozen=True)
class Entry:
    """Элемент словаря: имя := значение;"""

    name: str
    value: Any
    line: int
    column: int


@dataclass(frozen=True)
class Dict:
    """Словарь: begin ... end."""

    entries: List[Entry]
    line: int
    column: int


@dataclass(frozen=True)
class ExprItem:
    """Один элемент постфиксного выражения: операнд или операция."""

    kind: str
    value: Any
    line: int
    column: int


@dataclass(frozen=True)
class Expr:
    """Константное выражение ?{...} в постфиксной форме."""

    items: List[ExprItem]
    line: int
    column: int


@dataclass(frozen=True)
class ConstDecl:
    """Объявление константы: const имя = значение;"""

    name: str
    value: Any
    line: int
    column: int


@dataclass(frozen=True)
class Program:
    """Весь файл: константы и корневое значение."""

    consts: List[ConstDecl]
    root: Any
