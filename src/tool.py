"""Точка входа: stdin на учебном языке, YAML в файл."""

import argparse
import sys

from cfgparse import ConfigError, parse
from model import evaluate
from yaml_emit import dump


def build_parser():
    """Создать парсер ключей командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного языка в YAML")
    parser.add_argument("--output", required=True,
                        help="путь к выходному YAML-файлу")
    return parser


def translate(text):
    """Преобразовать текст конфигурации в текст YAML."""
    return dump(evaluate(parse(text)))


def run_stdin(output_path):
    """Прочитать stdin, записать YAML в файл."""
    with open(output_path, "w", encoding="utf-8") as handle:
        handle.write(translate(sys.stdin.read()))
    return 0


def main(argv=None):
    """Разобрать ключи, преобразовать ввод, сообщить об ошибках."""
    args = build_parser().parse_args(argv)
    try:
        return run_stdin(args.output)
    except OSError as err:
        print("ошибка файла: %s" % err, file=sys.stderr)
        return 1
    except ConfigError as err:
        print("ошибка: %s" % err, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
