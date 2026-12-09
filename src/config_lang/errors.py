"""Исключения транслятора учебного конфигурационного языка."""


class ConfigError(Exception):
    """Базовая ошибка трансляции с необязательной позицией в тексте."""

    def __init__(self, message, line=None, column=None):
        """Запоминает сообщение и позицию ошибки (строка, столбец)."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self):
        """Возвращает сообщение, дополненное позицией, если она известна."""
        if self.line is None:
            return self.message
        return f"строка {self.line}, столбец {self.column}: {self.message}"


class ConfigSyntaxError(ConfigError):
    """Синтаксическая ошибка во входном тексте."""


class ConfigEvalError(ConfigError):
    """Ошибка вычисления констант или выражений."""
