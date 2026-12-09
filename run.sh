#!/bin/sh
# Запуск: ./run.sh -i вход.conf -o выход.toml
DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHONPATH="$DIR/src" exec python3 -m config_lang "$@"
