#!/bin/sh
# Установка зависимости и запуск всех тестов проекта.
set -e
cd "$(dirname "$0")"
python3 -m pip install -q -r requirements.txt
PYTHONPATH=src python3 -m unittest discover -s tests -t . -v
