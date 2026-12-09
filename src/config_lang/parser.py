"""Синтаксический разбор на основе библиотеки Lark (LALR)."""

from pathlib import Path

from lark import Lark, Transformer, v_args
from lark.exceptions import (
    UnexpectedCharacters,
    UnexpectedEOF,
    UnexpectedInput,
    UnexpectedToken,
)

from .ast_nodes import (
    KIND_NAME,
    KIND_NUMBER,
    KIND_PLUS,
    KIND_STRING,
    Array,
    ConstDecl,
    Dict,
    Entry,
    Expr,
    ExprItem,
    Number,
    Program,
    String,
)
from .errors import ConfigSyntaxError

GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")
END_OF_INPUT = "$END"
FLOAT_MARKS = ".eE"

TOKEN_HINTS = {
    "NAME": "имя",
    "NUMBER": "число",
    "STRING": "строка",
    "PLUS": "'+'",
    "_CONST": "'const'",
    "_BEGIN": "'begin'",
    "_END": "'end'",
    "_ARRAY": "'array'",
    "_ASSIGN": "':='",
    "_EQ": "'='",
    "_SEMI": "';'",
    "_COMMA": "','",
    "_LPAR": "'('",
    "_RPAR": "')'",
    "_QBRACE": "'?{'",
    "_RBRACE": "'}'",
    END_OF_INPUT: "конец файла",
}

CHAR_HINTS = {
    "'": " (возможно, строка не закрыта)",
    "#": " (возможно, многострочный комментарий не закрыт)",
}


def parse_number(text):
    """Преобразует текст числа в int или float."""
    if any(mark in text for mark in FLOAT_MARKS):
        return float(text)
    return int(text)


@v_args(meta=True)
class AstBuilder(Transformer):
    """Превращает дерево разбора Lark в AST из ast_nodes."""

    def start(self, meta, children):
        """Собирает программу: все константы и последнее значение."""
        return Program(consts=children[:-1], root=children[-1])

    def const_decl(self, meta, children):
        """Строит объявление константы."""
        name, value = children
        return ConstDecl(str(name), value, meta.line, meta.column)

    def number(self, meta, children):
        """Строит числовой литерал."""
        token = children[0]
        return Number(parse_number(str(token)), token.line, token.column)

    def string(self, meta, children):
        """Строит строковой литерал, отбрасывая кавычки."""
        token = children[0]
        return String(str(token)[1:-1], token.line, token.column)

    def array(self, meta, children):
        """Строит массив."""
        return Array(list(children), meta.line, meta.column)

    def entry(self, meta, children):
        """Строит элемент словаря."""
        name, value = children
        return Entry(str(name), value, name.line, name.column)

    def dict(self, meta, children):
        """Строит словарь."""
        return Dict(list(children), meta.line, meta.column)

    def expr(self, meta, children):
        """Строит постфиксное выражение."""
        return Expr(list(children), meta.line, meta.column)

    def item_number(self, meta, children):
        """Число внутри выражения."""
        token = children[0]
        value = parse_number(str(token))
        return ExprItem(KIND_NUMBER, value, token.line, token.column)

    def item_string(self, meta, children):
        """Строка внутри выражения."""
        token = children[0]
        return ExprItem(KIND_STRING, str(token)[1:-1], token.line,
                        token.column)

    def item_name(self, meta, children):
        """Имя константы или функции внутри выражения."""
        token = children[0]
        return ExprItem(KIND_NAME, str(token), token.line, token.column)

    def item_plus(self, meta, children):
        """Знак сложения внутри выражения."""
        token = children[0]
        return ExprItem(KIND_PLUS, "+", token.line, token.column)


def build_parser():
    """Создаёт LALR-парсер по файлу grammar.lark."""
    return Lark.open(
        str(GRAMMAR_PATH),
        parser="lalr",
        lexer="basic",
        propagate_positions=True,
    )


def describe_expected(expected):
    """Переводит имена терминалов в читаемый список для сообщения."""
    names = sorted({TOKEN_HINTS.get(name, name) for name in expected})
    return ", ".join(names)


def make_syntax_error(error):
    """Преобразует исключение Lark в ConfigSyntaxError с позицией."""
    if isinstance(error, UnexpectedCharacters):
        hint = CHAR_HINTS.get(error.char, "")
        text = f"недопустимый символ {error.char!r}{hint}"
        return ConfigSyntaxError(text, error.line, error.column)
    if isinstance(error, UnexpectedToken):
        return _unexpected_token_error(error)
    if isinstance(error, UnexpectedEOF):
        return ConfigSyntaxError("неожиданный конец файла")
    return ConfigSyntaxError(str(error))


def _unexpected_token_error(error):
    """Формирует сообщение о неожиданной лексеме."""
    token = error.token
    expected = describe_expected(error.accepts or error.expected)
    if token.type == END_OF_INPUT:
        text = f"неожиданный конец файла, ожидалось: {expected}"
        return ConfigSyntaxError(text)
    text = f"неожиданная лексема {str(token)!r}, ожидалось: {expected}"
    return ConfigSyntaxError(text, token.line, token.column)


_PARSER = build_parser()


def parse(source):
    """Разбирает текст на языке и возвращает AST (Program)."""
    try:
        tree = _PARSER.parse(source)
    except UnexpectedInput as error:
        raise make_syntax_error(error) from error
    return AstBuilder().transform(tree)
