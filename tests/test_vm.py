import unittest

from src.isa import (
    OPCODES,
    FIELD_WIDTHS,
    encode_instruction,
    decode_instruction,
)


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


if __name__ == "__main__":
    unittest.main()
