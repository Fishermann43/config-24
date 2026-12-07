"""Тесты YAML-вывода и интерфейса командной строки."""

import unittest

from yaml_emit import dump
from tool import translate


class TestYaml(unittest.TestCase):
    """Формат выходного YAML."""

    def test_layout(self):
        """Каждый итог — переменная YAML с именем."""
        text = dump([("result_1", 15), ("result_2", {"A": 1})])
        self.assertEqual(text, "result_1: 15\nresult_2:\n  A: 1\n")

    def test_string(self):
        """Строка со двоеточием выводится в кавычках."""
        self.assertIn('"a: b"', dump([("result_1", "a: b")]))

    def test_float(self):
        """Дробное число выводится как есть."""
        self.assertIn("3.5", dump([("result_1", 3.5)]))


class TestTool(unittest.TestCase):
    """Сквозные прогоны через translate."""

    def test_empty(self):
        """Пустой ввод даёт пустой выход."""
        self.assertEqual(translate(""), "")

    def test_demo(self):
        """Пример из двух областей преобразуется."""
        text = ('global SPEED = 320;\n'
                'global LIMITS = { SOFT : 100; HARD : 200; };\n'
                '#( SPEED )\n#( LIMITS )\n')
        out = translate(text)
        self.assertIn("result_1: 320", out)
        self.assertIn("SOFT: 100", out)


if __name__ == "__main__":
    unittest.main()
