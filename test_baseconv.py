import unittest
from contextlib import redirect_stdout
from io import StringIO

from baseconv import ConversionError, group, main, parse, table, to_base


class ParseTests(unittest.TestCase):
    def test_decimal_default(self):
        self.assertEqual(parse("255"), 255)

    def test_prefixes(self):
        self.assertEqual(parse("0xff"), 255)
        self.assertEqual(parse("0b1010"), 10)
        self.assertEqual(parse("0o17"), 15)

    def test_explicit_base_and_case(self):
        self.assertEqual(parse("FF", 16), 255)
        self.assertEqual(parse("zz", 36), 1295)

    def test_negative_and_underscores(self):
        self.assertEqual(parse("-0x10"), -16)
        self.assertEqual(parse("1_000_000"), 1_000_000)

    def test_invalid_digit(self):
        with self.assertRaises(ConversionError):
            parse("102", 2)

    def test_prefix_conflict(self):
        with self.assertRaises(ConversionError):
            parse("0xff", 8)

    def test_empty(self):
        with self.assertRaises(ConversionError):
            parse("0x")

    def test_bad_base(self):
        with self.assertRaises(ConversionError):
            parse("1", 37)


class ToBaseTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(to_base(255, 16), "ff")
        self.assertEqual(to_base(255, 2), "11111111")
        self.assertEqual(to_base(0, 7), "0")
        self.assertEqual(to_base(-10, 2), "-1010")

    def test_round_trip_matches_builtin(self):
        for base in range(2, 37):
            for n in (0, 1, 35, 36, 1000, 123456789, -42):
                self.assertEqual(parse(to_base(n, base), base), n)
                self.assertEqual(int(to_base(n, base), base), n)

    def test_bad_base(self):
        with self.assertRaises(ConversionError):
            to_base(5, 1)


class HelperTests(unittest.TestCase):
    def test_group(self):
        self.assertEqual(group("11111111", 4), "1111_1111")
        self.assertEqual(group("101", 4), "101")
        self.assertEqual(group("-1000000", 3, ","), "-1,000,000")

    def test_table(self):
        self.assertEqual(dict(table(42)), {
            "bin": "10_1010", "oct": "52", "dec": "42", "hex": "2a",
        })


class CliTests(unittest.TestCase):
    def run_cli(self, *argv):
        buf = StringIO()
        with redirect_stdout(buf):
            code = main(list(argv))
        return code, buf.getvalue()

    def test_convert(self):
        self.assertEqual(self.run_cli("255", "--to", "16", "--upper"), (0, "FF\n"))

    def test_multiple_values(self):
        self.assertEqual(self.run_cli("0b11", "0x11"), (0, "3\n17\n"))

    def test_error_exit_code(self):
        code, _ = self.run_cli("12", "--from", "2")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
