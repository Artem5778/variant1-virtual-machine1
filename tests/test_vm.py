import unittest

from src.isa import (
    OPCODES,
    FIELD_WIDTHS,
    encode_instruction,
    decode_instruction,
)
from src.assembler import parse_source, assemble


class TestInstructionSet(unittest.TestCase):

    def test_instruction_set(self):
        self.assertEqual(
            OPCODES,
            {
                "PUSH": 76,
                "LOAD": 124,
                "STORE": 20,
                "EQ": 84,
            }
        )

    def test_field_widths(self):
        self.assertEqual(FIELD_WIDTHS["PUSH"], 23)
        self.assertEqual(FIELD_WIDTHS["LOAD"], 14)
        self.assertEqual(FIELD_WIDTHS["STORE"], 14)
        self.assertEqual(FIELD_WIDTHS["EQ"], 24)

    def test_encode_instruction(self):
        result = encode_instruction("PUSH", 954)

        self.assertEqual(
            result,
            bytes.fromhex("4C DD 01 00")
        )

    def test_decode_instruction(self):
        result = decode_instruction(
            bytes.fromhex("4C DD 01 00")
        )

        self.assertEqual(result, ("PUSH", 954))

    def test_all_instructions(self):
        for mnemonic in OPCODES:
            operand = 10
            encoded = encode_instruction(mnemonic, operand)
            decoded = decode_instruction(encoded)

            self.assertEqual(decoded, (mnemonic, operand))

    def test_unknown_instruction(self):
        with self.assertRaises(ValueError):
            encode_instruction("UNKNOWN", 10)

    def test_negative_operand(self):
        with self.assertRaises(ValueError):
            encode_instruction("PUSH", -1)

    def test_operand_overflow(self):
        with self.assertRaises(ValueError):
            encode_instruction("PUSH", 1 << FIELD_WIDTHS["PUSH"])


class TestAssembler(unittest.TestCase):

    def test_parse_source(self):
        source = "PUSH 10\nLOAD 20"

        records = parse_source(source)

        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["mnemonic"], "PUSH")
        self.assertEqual(records[0]["B"], 10)

    def test_parse_comments(self):
        source = "PUSH 10 ; comment"

        records = parse_source(source)

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["B"], 10)

    def test_parse_empty_lines(self):
        source = "\nPUSH 10\n\n"

        records = parse_source(source)

        self.assertEqual(len(records), 1)

    def test_parse_unknown_instruction(self):
        with self.assertRaises(ValueError):
            parse_source("UNKNOWN 10")

    def test_parse_invalid_operand(self):
        with self.assertRaises(ValueError):
            parse_source("PUSH abc")

    def test_parse_missing_operand(self):
        with self.assertRaises(ValueError):
            parse_source("PUSH")

    def test_parse_operand_overflow(self):
        source = f"PUSH {1 << FIELD_WIDTHS['PUSH']}"

        with self.assertRaises(ValueError):
            parse_source(source)

    def test_assemble(self):
        records = parse_source("PUSH 954")

        self.assertEqual(
            assemble(records),
            bytes.fromhex("4C DD 01 00")
        )


if __name__ == "__main__":
    unittest.main()
