"""Тесты интерфейса командной строки и примеров из examples."""

import tomllib
from pathlib import Path

import pytest

from config_lang.cli import EXIT_ERROR, EXIT_OK, main

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def run_cli(tmp_path, source):
    """Записывает вход, запускает CLI и возвращает (код, путь вывода)."""
    source_path = tmp_path / "in.conf"
    target_path = tmp_path / "out.toml"
    source_path.write_text(source, encoding="utf-8")
    code = main(["-i", str(source_path), "-o", str(target_path)])
    return code, target_path


def test_cli_success(tmp_path):
    """Успешная трансляция пишет TOML в файл и возвращает код 0."""
    code, target = run_cli(tmp_path, "begin a := 1; end")
    assert code == EXIT_OK
    assert tomllib.loads(target.read_text(encoding="utf-8")) == {"a": 1}


def test_cli_syntax_error(tmp_path, capsys):
    """При ошибке выводится сообщение в stderr и код 1."""
    code, target = run_cli(tmp_path, "begin a := ; end")
    assert code == EXIT_ERROR
    assert "Ошибка" in capsys.readouterr().err
    assert not target.exists()


def test_cli_missing_input(tmp_path, capsys):
    """Отсутствующий входной файл даёт понятную ошибку."""
    args = ["-i", str(tmp_path / "no.conf"), "-o", str(tmp_path / "o.toml")]
    assert main(args) == EXIT_ERROR
    assert "Ошибка файла" in capsys.readouterr().err


def test_cli_requires_arguments():
    """Без обязательных ключей argparse завершает программу."""
    with pytest.raises(SystemExit):
        main([])


@pytest.mark.parametrize("name", ["game_server", "smart_home"])
def test_examples_translate(tmp_path, name):
    """Оба примера из examples успешно транслируются в корректный TOML."""
    target = tmp_path / "out.toml"
    source = EXAMPLES / f"{name}.conf"
    assert main(["-i", str(source), "-o", str(target)]) == EXIT_OK
    data = tomllib.loads(target.read_text(encoding="utf-8"))
    assert data
