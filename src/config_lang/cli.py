"""Интерфейс командной строки."""

import argparse
import sys

from .errors import ConfigError
from .translator import translate

EXIT_OK = 0
EXIT_ERROR = 1
ENCODING = "utf-8"


def build_arg_parser():
    """Описывает ключи командной строки."""
    parser = argparse.ArgumentParser(
        prog="config_lang",
        description="Перевод учебного конфигурационного языка в TOML.",
    )
    parser.add_argument(
        "-i", "--input", required=True, metavar="FILE",
        help="путь к входному файлу на учебном языке",
    )
    parser.add_argument(
        "-o", "--output", required=True, metavar="FILE",
        help="путь к выходному TOML-файлу",
    )
    return parser


def run(input_path, output_path):
    """Читает вход, транслирует и записывает результат."""
    with open(input_path, encoding=ENCODING) as source_file:
        source = source_file.read()
    result = translate(source)
    with open(output_path, "w", encoding=ENCODING) as target_file:
        target_file.write(result)


def main(argv=None):
    """Точка входа CLI. Возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    try:
        run(args.input, args.output)
    except ConfigError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    except OSError as error:
        print(f"Ошибка файла: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK
