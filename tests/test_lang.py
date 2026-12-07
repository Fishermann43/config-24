"""Тесты вычисления констант и постфиксных выражений."""

import unittest

from cfgparse import ConfigError, parse
from model import evaluate


def run(text):
    """Разобрать и вычислить текст, вернуть именованные итоги."""
    return evaluate(parse(text))


class TestValues(unittest.TestCase):
    """Операции и функции постфикса вычисляются."""

    def test_ops(self):
        """Сложение и умножение дают числа."""
        out = run("global A = 10;\n#( A 5 + )\n#( A 2 * )\n")
        self.assertEqual(out, [("result_1", 15), ("result_2", 20)])

    def test_sub_div(self):
        """Вычитание и деление дают числа."""
        out = run("#( 7 4 - )\n#( 7 2 / )\n")
        self.assertEqual(out, [("result_1", 3), ("result_2", 3.5)])

    def test_funcs(self):
        """Функции ord и max вычисляются."""
        out = run('#( @"A" ord )\n#( 3 9 max )\n')
        self.assertEqual(out, [("result_1", 65), ("result_2", 9)])

    def test_single(self):
        """Одиночное имя возвращает значение константы."""
        out = run("global A = 7;\n#( A )\n")
        self.assertEqual(out, [("result_1", 7)])

    def test_forward_ref(self):
        """Ссылка вперёд разрешается двухпроходно."""
        out = run("#( LATER )\nglobal LATER = 100;\n")
        self.assertEqual(out, [("result_1", 100)])

    def test_nested_dict(self):
        """Вложенный словарь вычисляется целиком."""
        out = run("global DATA = { A : { B : 1; }; };\n#( DATA )\n")
        self.assertEqual(out, [("result_1", {"A": {"B": 1}})])


class TestErrors(unittest.TestCase):
    """Ошибки вычисления понятны."""

    def test_unknown_name(self):
        """Неизвестное имя даёт ошибку."""
        with self.assertRaises(ConfigError):
            run("#( GHOST )\n")

    def test_redefine(self):
        """Повторное объявление запрещено."""
        with self.assertRaises(ConfigError):
            run("global A = 1;\nglobal A = 2;\n")

    def test_div_zero(self):
        """Деление на ноль даёт ошибку."""
        with self.assertRaises(ConfigError):
            run("#( 1 0 / )\n")

    def test_short_stack(self):
        """Нехватка значений даёт ошибку."""
        with self.assertRaises(ConfigError):
            run("#( 1 + )\n")

    def test_extra_values(self):
        """Лишние значения дают ошибку."""
        with self.assertRaises(ConfigError):
            run("#( 1 2 )\n")


if __name__ == "__main__":
    unittest.main()
