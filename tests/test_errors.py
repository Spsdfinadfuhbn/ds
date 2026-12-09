"""Тесты сообщений об ошибках."""

import re

import pytest

from config_lang import ConfigError, ConfigEvalError, ConfigSyntaxError
from config_lang import translate

SYNTAX_CASES = [
    ("begin a := 1 end", "ожидалось: ';'"),
    ("begin a = 1; end", "неожиданная лексема '='"),
    ("begin a := 1;", "неожиданный конец файла"),
    ("", "неожиданный конец файла"),
    ("begin a := 'abc; end", "строка не закрыта"),
    ("#= не закрыт\nbegin end", "комментарий не закрыт"),
    ("begin a := array(1 2); end", "неожиданная лексема '2'"),
    ("begin a := array(1,); end", "неожиданная лексема ')'"),
    ("begin a := 1; b; end", "неожиданная лексема ';'"),
    ("begin A := 1; end", "недопустимый символ 'A'"),
    ("begin a := 01x; end", "неожиданная лексема"),
    ("const a 1; begin end", "неожиданная лексема '1'"),
    ("const a = 1 begin end", "неожиданная лексема 'begin'"),
    ("begin a := ?{1 2; end", "неожиданная лексема ';'"),
    ("begin a := ?{array(1)}; end", "неожиданная лексема 'array'"),
    ("begin a := +1; end", "неожиданная лексема '+'"),
    ("begin const := 1; end", "неожиданная лексема 'const'"),
    ("begin end begin end", "неожиданная лексема 'begin'"),
]


@pytest.mark.parametrize("text, fragment", SYNTAX_CASES)
def test_syntax_errors(text, fragment):
    """Синтаксические ошибки выявляются и поясняются."""
    with pytest.raises(ConfigSyntaxError, match=re.escape(fragment)):
        translate(text)


EVAL_CASES = [
    ("begin a := ?{zz}; end", "константа 'zz' не объявлена"),
    ("const a = ?{a}; begin end", "константа 'a' не объявлена"),
    ("const a = 1; const a = 2; begin end", "уже объявлена"),
    ("const concat = 1; begin end", "зарезервировано"),
    ("begin a := 1; a := 2; end", "повторный ключ"),
    ("begin a := ?{1 +}; end", "не хватает операндов"),
    ("begin a := ?{'x' concat}; end", "не хватает операндов"),
    ("begin a := ?{1 2}; end", "на стеке осталось: 2"),
    ("begin a := ?{}; end", "на стеке осталось: 0"),
    ("begin a := ?{1 'x' +}; end", "применима только к числам"),
    ("begin a := ?{1 2 concat}; end", "concat"),
    ("const l = array(); begin a := ?{'x' l concat}; end", "concat"),
    ("5", "должно быть словарём"),
    ("array(1)", "должно быть словарём"),
    ("const a = 1; ?{a}", "должно быть словарём"),
]


@pytest.mark.parametrize("text, fragment", EVAL_CASES)
def test_evaluation_errors(text, fragment):
    """Ошибки констант и выражений выявляются при трансляции."""
    with pytest.raises(ConfigEvalError, match=re.escape(fragment)):
        translate(text)


def test_error_contains_position():
    """В сообщении указаны строка и столбец ошибки."""
    with pytest.raises(ConfigError, match="строка 2, столбец 5"):
        translate("begin\n  a = 1;\nend")


def test_evaluation_error_contains_position():
    """Ошибки вычисления тоже содержат позицию."""
    with pytest.raises(ConfigError, match="строка 2, столбец 10"):
        translate("begin\n  a := ?{zz};\nend")
