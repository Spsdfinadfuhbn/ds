"""Вычисление констант и постфиксных выражений на этапе трансляции."""

from dataclasses import dataclass
from typing import Any, Callable

from .ast_nodes import (
    KIND_NAME,
    KIND_PLUS,
    Array,
    Dict,
    Expr,
    Number,
    String,
)
from .errors import ConfigEvalError

ARITY_BINARY = 2
SINGLE_RESULT = 1
PLUS_NAME = "+"


def is_number(value):
    """Проверяет, что значение - число (bool числом не считается)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def op_add(left, right):
    """Сложение двух чисел."""
    if not (is_number(left) and is_number(right)):
        raise ValueError("операция '+' применима только к числам")
    return left + right


def op_concat(left, right):
    """Конкатенация двух строк или двух массивов."""
    both_str = isinstance(left, str) and isinstance(right, str)
    both_list = isinstance(left, list) and isinstance(right, list)
    if not (both_str or both_list):
        raise ValueError("concat() применима к двум строкам или массивам")
    return left + right


@dataclass(frozen=True)
class Operation:
    """Операция постфиксной машины: число аргументов и функция."""

    arity: int
    apply: Callable[..., Any]


OPERATIONS = {
    PLUS_NAME: Operation(ARITY_BINARY, op_add),
    "concat": Operation(ARITY_BINARY, op_concat),
}


class Evaluator:
    """Вычисляет AST: хранит константы и считает выражения."""

    def __init__(self):
        """Создаёт пустую таблицу констант и таблицу обработчиков."""
        self.constants = {}
        self._handlers = {
            Number: self._literal,
            String: self._literal,
            Array: self._array,
            Dict: self._dict,
            Expr: self._expr,
        }

    def evaluate(self, program):
        """Объявляет константы по порядку и вычисляет корневое значение."""
        for decl in program.consts:
            self._declare(decl)
        return self._value(program.root)

    def _value(self, node):
        """Вычисляет любой узел-значение через таблицу обработчиков."""
        return self._handlers[type(node)](node)

    def _literal(self, node):
        """Литерал вычисляется сам в себя."""
        return node.value

    def _array(self, node):
        """Вычисляет все элементы массива."""
        return [self._value(item) for item in node.items]

    def _dict(self, node):
        """Вычисляет словарь, запрещая повторяющиеся ключи."""
        result = {}
        for entry in node.entries:
            if entry.name in result:
                text = f"повторный ключ словаря '{entry.name}'"
                raise ConfigEvalError(text, entry.line, entry.column)
            result[entry.name] = self._value(entry.value)
        return result

    def _declare(self, decl):
        """Вычисляет значение и запоминает его как константу."""
        if decl.name in OPERATIONS:
            text = f"имя '{decl.name}' зарезервировано под функцию"
            raise ConfigEvalError(text, decl.line, decl.column)
        if decl.name in self.constants:
            text = f"константа '{decl.name}' уже объявлена"
            raise ConfigEvalError(text, decl.line, decl.column)
        self.constants[decl.name] = self._value(decl.value)

    def _expr(self, node):
        """Выполняет постфиксное выражение на стеке."""
        stack = []
        for item in node.items:
            self._step(item, stack)
        if len(stack) != SINGLE_RESULT:
            text = (
                "выражение должно давать ровно одно значение, "
                f"а на стеке осталось: {len(stack)}"
            )
            raise ConfigEvalError(text, node.line, node.column)
        return stack[0]

    def _step(self, item, stack):
        """Один шаг машины: положить операнд или применить операцию."""
        operation = _operation_of(item)
        if operation is None:
            stack.append(self._operand(item))
        else:
            _apply(operation, item, stack)

    def _operand(self, item):
        """Возвращает значение операнда: литерал или константу."""
        if item.kind != KIND_NAME:
            return item.value
        if item.value not in self.constants:
            text = f"константа '{item.value}' не объявлена"
            raise ConfigEvalError(text, item.line, item.column)
        return self.constants[item.value]


def _operation_of(item):
    """Возвращает операцию для элемента выражения или None."""
    if item.kind == KIND_PLUS:
        return OPERATIONS[PLUS_NAME]
    if item.kind == KIND_NAME:
        return OPERATIONS.get(item.value)
    return None


def _apply(operation, item, stack):
    """Снимает аргументы со стека, применяет операцию, кладёт результат."""
    if len(stack) < operation.arity:
        text = f"для '{item.value}' не хватает операндов на стеке"
        raise ConfigEvalError(text, item.line, item.column)
    args = stack[-operation.arity:]
    del stack[-operation.arity:]
    try:
        result = operation.apply(*args)
    except ValueError as error:
        raise ConfigEvalError(str(error), item.line, item.column) from error
    stack.append(result)
