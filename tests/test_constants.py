"""Тесты объявления констант и константных выражений."""

import pytest

from helpers import to_data

DECLARE_CASES = [
    ("const a = 5; begin x := ?{a}; end", {"x": 5}),
    ("const s = 'hi'; begin x := ?{s}; end", {"x": "hi"}),
    ("const f = 1.5; begin x := ?{f}; end", {"x": 1.5}),
    ("const l = array(1, 2); begin x := ?{l}; end", {"x": [1, 2]}),
    (
        "const d = begin k := 1; end; begin x := ?{d}; end",
        {"x": {"k": 1}},
    ),
    ("const a = 1; const b = ?{a 1 +}; begin x := ?{b}; end", {"x": 2}),
    ("const d = begin k := 1; end; ?{d}", {"k": 1}),
    ("const a = 1; begin x := ?{a}; y := ?{a}; end", {"x": 1, "y": 1}),
]


@pytest.mark.parametrize("text, expected", DECLARE_CASES)
def test_constants(text, expected):
    """Константы любых типов объявляются и подставляются."""
    assert to_data(text) == expected


PLUS_CASES = [
    ("?{1 2 +}", 3),
    ("?{1 2 + 3 +}", 6),
    ("?{1 2 3 + +}", 6),
    ("?{1.5 2 +}", 3.5),
    ("?{-1 1 +}", 0),
    ("?{2.5e1 .5 +}", 25.5),
    ("?{a 1 +}", 11),
    ("?{a a +}", 20),
    ("?{a b + 1 +}", 14),
    ("?{7}", 7),
    ("?{a}", 10),
]


@pytest.mark.parametrize("expr, expected", PLUS_CASES)
def test_plus(expr, expected):
    """Сложение в постфиксной форме, в том числе вложенное."""
    text = f"const a = 10; const b = 3; begin x := {expr}; end"
    assert to_data(text) == {"x": expected}


CONCAT_CASES = [
    ("?{'a' 'b' concat}", "ab"),
    ("?{'a' 'b' concat 'c' concat}", "abc"),
    ("?{'a' 'b' 'c' concat concat}", "abc"),
    ("?{s 'x' concat}", "hix"),
    ("?{s s concat}", "hihi"),
    ("?{l m concat}", [1, 2, 3]),
    ("?{l l concat}", [1, 2, 1, 2]),
    ("?{'' 'a' concat}", "a"),
]


@pytest.mark.parametrize("expr, expected", CONCAT_CASES)
def test_concat(expr, expected):
    """concat() склеивает строки и массивы."""
    text = (
        "const s = 'hi'; const l = array(1, 2); const m = array(3); "
        f"begin x := {expr}; end"
    )
    assert to_data(text) == {"x": expected}


def test_expression_inside_array_and_nested_dict():
    """Выражения работают на любом уровне вложенности."""
    text = (
        "const n = 1; begin a := array(?{n 1 +}, begin "
        "b := ?{n 2 +}; end); end"
    )
    assert to_data(text) == {"a": [2, {"b": 3}]}


def test_expression_with_whitespace_and_comments():
    """Внутри выражения допустимы переносы строк и комментарии."""
    text = "begin x := ?{\n 1 *> раз\n 2 #= два =# +\n}; end"
    assert to_data(text) == {"x": 3}


def test_keyword_like_names_are_allowed_as_prefix():
    """Имена, начинающиеся с ключевых слов, остаются обычными именами."""
    text = "const constant = 1; begin beginning := ?{constant}; end"
    assert to_data(text) == {"beginning": 1}
