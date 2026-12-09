"""Тесты чисел, строк, массивов, словарей и комментариев."""

import pytest

from helpers import to_data

NUMBER_CASES = [
    ("0", 0),
    ("42", 42),
    ("-7", -7),
    ("3.14", 3.14),
    ("-2.5", -2.5),
    ("5.", 5.0),
    (".25", 0.25),
    ("-.5", -0.5),
    ("1e3", 1000.0),
    ("2.5E-2", 0.025),
    ("-1.e+2", -100.0),
    (".5e1", 5.0),
]


@pytest.mark.parametrize("text, expected", NUMBER_CASES)
def test_numbers(text, expected):
    """Все формы записи числа дают верное значение и тип."""
    result = to_data(f"begin x := {text}; end")["x"]
    assert result == expected
    assert type(result) is type(expected)


STRING_CASES = [
    ("''", ""),
    ("'hello'", "hello"),
    ("'с пробелами и кириллицей'", "с пробелами и кириллицей"),
    ("'*> не комментарий'", "*> не комментарий"),
    ("'#= тоже не комментарий =#'", "#= тоже не комментарий =#"),
    ("'две\nстроки'", "две\nстроки"),
    ('\'кавычки "двойные"\'', 'кавычки "двойные"'),
]


@pytest.mark.parametrize("text, expected", STRING_CASES)
def test_strings(text, expected):
    """Строки в апострофах переносятся без изменений."""
    assert to_data(f"begin s := {text}; end") == {"s": expected}


ARRAY_CASES = [
    ("array()", []),
    ("array(1)", [1]),
    ("array(1, 2, 3)", [1, 2, 3]),
    ("array('a', 'b')", ["a", "b"]),
    ("array(1, 'a', 2.5)", [1, "a", 2.5]),
    ("array(array(1, 2), array())", [[1, 2], []]),
    ("array(begin a := 1; end)", [{"a": 1}]),
    ("array(\n  1,\n  2\n)", [1, 2]),
]


@pytest.mark.parametrize("text, expected", ARRAY_CASES)
def test_arrays(text, expected):
    """Массивы: пустые, вложенные, смешанные, с переносами строк."""
    assert to_data(f"begin a := {text}; end") == {"a": expected}


DICT_CASES = [
    ("begin end", {}),
    ("begin a := 1; end", {"a": 1}),
    ("begin a := 1; b := 'x'; end", {"a": 1, "b": "x"}),
    ("begin a := begin b := 2; end; end", {"a": {"b": 2}}),
    ("begin _x_ := 1; y_z := 2; end", {"_x_": 1, "y_z": 2}),
    (
        "begin a := array(begin b := array(1); end); end",
        {"a": [{"b": [1]}]},
    ),
]


@pytest.mark.parametrize("text, expected", DICT_CASES)
def test_dicts(text, expected):
    """Словари: пустые, вложенные, со смешанным содержимым."""
    assert to_data(text) == expected


COMMENT_CASES = [
    "*> комментарий\nbegin a := 1; end",
    "begin a := 1; end *> в конце файла",
    "begin *> внутри\n a := 1; end",
    "#= многострочный\nкомментарий =#\nbegin a := 1; end",
    "begin a := #= между токенами =# 1; end",
    "begin a := 1; end #= в конце =#",
    "*> первый\n*> второй\nbegin a := 1; end",
]


@pytest.mark.parametrize("text", COMMENT_CASES)
def test_comments_are_ignored(text):
    """Однострочные и многострочные комментарии не влияют на результат."""
    assert to_data(text) == {"a": 1}
