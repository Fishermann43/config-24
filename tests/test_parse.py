"""Тесты грамматики: разбор без вычисления значений."""

import unittest

from cfgparse import ConfigError, parse


class TestParse(unittest.TestCase):
    """Дерево строится для всех конструкций языка."""

    def test_all_constructs(self):
        """Комментарий, словарь, строка и постфикс разбираются."""
        text = ('%{ игра %}\n'
                'global HERO = { NAME : @"Иван"; LVL : 5 };\n'
                '#( LVL 1 + )\n')
        tree = parse(text)
        self.assertEqual(tree.data, "start")

    def test_nested_dicts(self):
        """Вложенные словари разбираются."""
        text = 'global DATA = { A : { B : 1; }; };\n'
        tree = parse(text)
        self.assertEqual(tree.data, "start")

    def test_funcs(self):
        """Функции ord и max разбираются."""
        tree = parse('#( @"A" ord )\n#( 1 2 max )\n')
        self.assertEqual(tree.data, "start")

    def test_comment_only(self):
        """Файл из одних комментариев разбирается."""
        self.assertEqual(parse("%{ один %} %{ два %}").children, [])

    def test_broken_input(self):
        """Строчное имя даёт ошибку с подсказкой."""
        with self.assertRaises(ConfigError) as ctx:
            parse("global speed = 1;\n")
        self.assertIn("подсказка", str(ctx.exception))

    def test_empty_ok(self):
        """Пустой ввод разбирается в пустое дерево."""
        self.assertEqual(parse("").children, [])


if __name__ == "__main__":
    unittest.main()
