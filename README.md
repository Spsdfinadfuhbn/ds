# config_lang — транслятор учебного конфигурационного языка в TOML

Домашняя работа по дисциплине «Конфигурационное управление», вариант 21.

## 1. Общее описание

Инструмент командной строки читает файл на учебном конфигурационном языке,
проверяет синтаксис, вычисляет константы и постфиксные выражения на этапе
трансляции и записывает результат в файл формата **TOML**.

Синтаксический разбор выполняет библиотека **Lark** (алгоритм LALR(1)),
грамматика лежит в `src/config_lang/grammar.lark`.

Конвейер: `текст -> лексер -> парсер -> AST -> вычислитель -> TOML`.

### Синтаксис языка

| Конструкция | Запись |
|---|---|
| Однострочный комментарий | `*> текст до конца строки` |
| Многострочный комментарий | `#= ... =#` |
| Число | `-?(\d+|\d+\.\d*|\.\d+)([eE][-+]?\d+)?` |
| Строка | `'Это строка'` |
| Массив | `array(значение, значение, ...)` |
| Словарь | `begin имя := значение; имя := значение; end` |
| Имя | `[_a-z]+` |
| Константа | `const имя = значение;` |
| Выражение (постфиксное) | `?{имя 1 +}` |

Файл = ноль или более объявлений `const`, затем **одно корневое значение**,
которое должно быть словарём (в TOML корень всегда таблица).

Константы объявляются до использования, повторное объявление — ошибка.
Ключевые слова `const`, `begin`, `end`, `array` нельзя использовать как имена.

### Операции в выражениях `?{...}`

Выражение вычисляется на стеке слева направо. Операнды: числа, строки,
имена констант.

* `+` — сложение двух чисел;
* `concat` — склейка двух строк или двух массивов (функция
  `concat()` в постфиксной записи: `?{'a' 'b' concat}`).

Результат выражения — одно значение, оставшееся на стеке.

## 2. Функции и настройки

Командная строка:

```
python3 -m config_lang -i ВХОД -o ВЫХОД
./run.sh -i ВХОД -o ВЫХОД
```

| Ключ | Назначение |
|---|---|
| `-i`, `--input FILE` | входной файл на учебном языке (обязателен) |
| `-o`, `--output FILE` | выходной TOML-файл (обязателен) |

Код завершения: `0` — успех, `1` — ошибка (сообщение в stderr,
с указанием строки и столбца, если они известны).

Модули (`src/config_lang`):

| Файл | Роль |
|---|---|
| `grammar.lark` | грамматика языка |
| `parser.py` | парсер Lark, преобразование дерева в AST, сообщения об ошибках |
| `ast_nodes.py` | классы узлов AST |
| `evaluator.py` | таблица констант, стековая машина для выражений |
| `translator.py` | функция `translate(text) -> toml_text` |
| `cli.py`, `__main__.py` | командная строка |
| `errors.py` | `ConfigSyntaxError`, `ConfigEvalError` |

## 3. Сборка и тесты

Требуется Python 3.11+ (используется `tomllib` в тестах).

```
make install   # pip install -r requirements.txt
make test      # pytest
make lint      # flake8, длина строки 80
make run       # запуск на examples/game_server.conf
```

Без make: `pip install -r requirements.txt && python3 -m pytest -v`.

## 4. Примеры

### Пример 1. Игровой сервер (`examples/game_server.conf`)

```
*> Пример 1. Игровой сервер.
const base_port = 7000;
const title = 'Arena';
const default_maps = array('dust', 'forest');
const extra_maps = array('harbor');

begin
    name := ?{title ' Server' concat};
    game_port := ?{base_port 1 +};
    query_port := ?{base_port 2 +};
    max_players := 32;
    tick_rate := 64;
    maps := ?{default_maps extra_maps concat};
    rules := begin
        friendly_fire := 0;
        round_time := 1.5e2;
        respawn := begin
            enabled := 1;
            delay := 3.5;
        end;
    end;
end
```

Результат:

```toml
name = "Arena Server"
game_port = 7001
query_port = 7002
max_players = 32
tick_rate = 64
maps = [
    "dust",
    "forest",
    "harbor",
]

[rules]
friendly_fire = 0
round_time = 150.0

[rules.respawn]
enabled = 1
delay = 3.5
```

### Пример 2. Умный дом (`examples/smart_home.conf`)

```
#=
Пример 2. Умный дом: климат и освещение.
Многострочный комментарий.
=#
const comfort = 21.5;
const night_shift = -3.5;
const home = 'Flat 42';

begin
    owner := ?{home ': Ivan' concat};   *> имя владельца
    thermostat := begin
        day := ?{comfort 0.5 +};
        night := ?{comfort night_shift +};
        schedule := array(6, 22, array(7, 23));
    end;
    lights := array(
        begin room := 'kitchen'; power := 40; end,
        begin room := 'hall'; power := 25.5; end
    );
    empty_list := array();
    empty_dict := begin end;
end
```

Результат:

```toml
owner = "Flat 42: Ivan"
lights = [
    { room = "kitchen", power = 40 },
    { room = "hall", power = 25.5 },
]
empty_list = []

[thermostat]
day = 22.0
night = 18.0
schedule = [
    6,
    22,
    [
        7,
        23,
    ],
]

[empty_dict]
```

### Пример ошибки

```
$ ./run.sh -i bad.conf -o out.toml
Ошибка: строка 2, столбец 5: неожиданная лексема '=', ожидалось: ':='
```
